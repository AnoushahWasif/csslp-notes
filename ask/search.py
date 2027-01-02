"""Searches the notes by words (BM25) and by meaning, using Haystack."""

import math
import os
import re
from collections import Counter
from collections.abc import Callable, Sequence
from dataclasses import dataclass

import snowballstemmer

from ask.meaning import Meaning
from ask.notes import Piece

# Haystack reads this while it's being imported. Nothing about my notes should leave the laptop.
os.environ["HAYSTACK_TELEMETRY_ENABLED"] = "False"

from haystack import Document  # noqa: E402
from haystack.components.joiners import DocumentJoiner  # noqa: E402
from haystack.components.retrievers.in_memory import (  # noqa: E402
    InMemoryBM25Retriever,
    InMemoryEmbeddingRetriever,
)
from haystack.document_stores.in_memory import InMemoryDocumentStore  # noqa: E402

MAX_QUESTION = 500
MERGE = 50  # terms taken from each search
# Picked on the tuning questions in measure/, see docs/ARCHITECTURE.md. Another model needs new numbers.
CLOSEST = 10
WORD_WEIGHT = 0.1
COVERED = 0.72
FILLER = frozenset(
    "a an and any are as at be been being but by can could did do does doing for from had has have "
    "how i if in into is it its just may me might my no not of on one or our should so some such "
    "than that the their them then there these they this those to too use used using vs was we were "
    "what when where which while who why will with would you your".split()
)
STEMMER = snowballstemmer.stemmer("english")


@dataclass(frozen=True)
class Result:
    piece: Piece
    score: float


@dataclass(frozen=True)
class Found:
    results: list[Result]
    covered: bool  # False when the notes don't seem to answer the question


def key_words(text: str) -> str:
    """Only the words worth matching, cut to their stem: "using encrypted disks" is "encrypt disk"."""
    words = [w for w in re.findall(r"\w+", text.lower()) if w not in FILLER]
    return " ".join(STEMMER.stemWords(words))


class Search:
    def __init__(
        self,
        pieces: Sequence[Piece],
        meaning: Meaning | None = None,
        progress: Callable[[str], None] = lambda message: None,
    ) -> None:
        self.pieces = pieces
        self.meaning = meaning
        texts = [f"{piece.title}\n{piece.heading}\n{piece.text}" for piece in pieces]
        vectors = (
            meaning.notes(texts, progress).tolist() if meaning else [None] * len(texts)
        )
        contents = [key_words(text) for text in texts]
        self.notes_with = Counter(w for text in contents for w in set(text.split()))
        store = InMemoryDocumentStore(return_embedding=False)
        store.write_documents(
            [
                Document(id=str(number), content=content, embedding=vector)
                for number, (content, vector) in enumerate(
                    zip(contents, vectors, strict=True)
                )
            ]
        )
        self.by_words = InMemoryBM25Retriever(store)
        self.by_meaning = InMemoryEmbeddingRetriever(store)
        self.joiner = DocumentJoiner(join_mode="reciprocal_rank_fusion")

    def find(self, question: str, top: int = 5) -> Found:
        """The best matching terms, each shown by its best piece."""
        question = question.strip()
        if not question:
            raise ValueError("the question is empty")
        if len(question) > MAX_QUESTION:
            raise ValueError(f"the question is longer than {MAX_QUESTION} characters")
        words = key_words(question)
        if not words or not self.pieces:
            return Found([], covered=False)
        # One term can have many matching pieces, so a limit here could return too few terms.
        limit = len(self.pieces)
        found = [
            self.best_by_term(self.by_words.run(query=words, top_k=limit)["documents"])
        ]
        covered = bool(found[0])
        if self.meaning:
            vector = self.meaning.question(question)
            near = self.by_meaning.run(query_embedding=vector, top_k=limit)["documents"]
            found.append(self.best_by_term(near))
            covered = self.covers(words, near[:CLOSEST])
        # The two kinds of score can't be compared, so the lists are merged by place.
        ranked = self.joiner.run(
            [[Document(id=key) for key in list(terms)[:MERGE]] for terms in found]
        )["documents"]
        shown = {key: piece for terms in found for key, piece in terms.items()}
        results = [Result(shown[term.id], term.score or 0.0) for term in ranked[:top]]
        return Found(results, covered)

    def covers(self, words: str, closest: Sequence[Document]) -> bool:
        """Meaning alone always finds something close, so the question's own words count too."""
        used = {word for note in closest for word in (note.content or "").split()}
        rarity = {
            word: math.log((len(self.pieces) + 1) / (self.notes_with[word] + 0.5))
            for word in words.split()
        }
        shared = sum(rarity[word] for word in rarity if word in used)
        share = shared / sum(rarity.values())
        return (closest[0].score or 0.0) + WORD_WEIGHT * share >= COVERED

    def best_by_term(self, documents: Sequence[Document]) -> dict[str, Piece]:
        best: dict[str, Piece] = {}
        for document in documents:
            piece = self.pieces[int(document.id)]
            best.setdefault(piece.key, piece)
        return best
