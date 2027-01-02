"""Word search (BM25) over the notes, using Haystack."""

import os
import re
from collections.abc import Sequence
from dataclasses import dataclass

import snowballstemmer

from ask.notes import Piece

# Haystack reads this while it's being imported. Nothing about my notes should leave the laptop.
os.environ["HAYSTACK_TELEMETRY_ENABLED"] = "False"

from haystack import Document  # noqa: E402
from haystack.components.retrievers.in_memory import InMemoryBM25Retriever  # noqa: E402
from haystack.document_stores.in_memory import InMemoryDocumentStore  # noqa: E402

MAX_QUESTION = 500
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


def key_words(text: str) -> str:
    """Only the words worth matching, cut to their stem: "using encrypted disks" is "encrypt disk"."""
    words = [w for w in re.findall(r"\w+", text.lower()) if w not in FILLER]
    return " ".join(STEMMER.stemWords(words))


class Search:
    def __init__(self, pieces: Sequence[Piece]) -> None:
        self.pieces = pieces
        store = InMemoryDocumentStore()
        store.write_documents(
            [
                Document(
                    content=key_words(f"{piece.title} {piece.heading} {piece.text}"),
                    meta={"piece": number},
                )
                for number, piece in enumerate(pieces)
            ]
        )
        self.retriever = InMemoryBM25Retriever(store)

    def find(self, question: str, top: int = 5) -> list[Result]:
        """The best matching terms, each shown by its best piece."""
        question = question.strip()
        if not question:
            raise ValueError("the question is empty")
        if len(question) > MAX_QUESTION:
            raise ValueError(f"the question is longer than {MAX_QUESTION} characters")
        words = key_words(question)
        if not words:
            return []
        # One term can have many matching pieces, so a limit here could return too few terms.
        found = self.retriever.run(query=words, top_k=max(len(self.pieces), 1))
        best: dict[str, Result] = {}
        for document in found["documents"]:
            piece = self.pieces[document.meta["piece"]]
            best.setdefault(piece.key, Result(piece, document.score or 0.0))
        return list(best.values())[:top]
