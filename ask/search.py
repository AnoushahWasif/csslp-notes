"""Word search (BM25) over the notes, using Haystack."""

import os
from collections.abc import Sequence
from dataclasses import dataclass

from ask.notes import Piece

# Haystack reads this while it's being imported. Nothing about my notes should leave the laptop.
os.environ["HAYSTACK_TELEMETRY_ENABLED"] = "False"

from haystack import Document  # noqa: E402
from haystack.components.retrievers.in_memory import InMemoryBM25Retriever  # noqa: E402
from haystack.document_stores.in_memory import InMemoryDocumentStore  # noqa: E402

MAX_QUESTION = 500


@dataclass(frozen=True)
class Result:
    piece: Piece
    score: float


class Search:
    def __init__(self, pieces: Sequence[Piece]) -> None:
        self.pieces = pieces
        store = InMemoryDocumentStore()
        store.write_documents(
            [
                Document(
                    content=f"{piece.title}\n{piece.heading}\n{piece.text}",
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
        # One term can have many matching pieces, so a limit here could return too few terms.
        found = self.retriever.run(query=question, top_k=max(len(self.pieces), 1))
        best: dict[str, Result] = {}
        for document in found["documents"]:
            piece = self.pieces[document.meta["piece"]]
            best.setdefault(piece.key, Result(piece, document.score or 0.0))
        return list(best.values())[:top]
