import hashlib
import subprocess
import sys
from collections.abc import Iterator, Sequence
from contextlib import contextmanager
from pathlib import Path
from typing import Any

import httpx
import numpy as np
import pytest

from ask import meaning
from ask.meaning import (
    MODEL,
    QUESTION_PREFIX,
    SHA256,
    SIZE,
    VOCABULARY,
    Meaning,
    MeaningError,
    Model,
    Vectors,
    download,
)
from ask.notes import Piece
from ask.search import Search

REAL = meaning.ROOT / "models"
needs_model = pytest.mark.skipif(
    not (REAL / MODEL).exists(), reason="model not downloaded"
)


def quiet(message: str) -> None: ...


class FakeModel:
    """Gives texts about the same topic the same direction."""

    def __init__(self, *topics: Sequence[str]) -> None:
        self.topics = topics
        self.seen: list[str] = []

    def encode(self, texts: Sequence[str]) -> Vectors:
        self.seen += texts
        vectors = np.zeros((len(texts), SIZE), dtype=np.float32)
        for row, text in zip(vectors, texts, strict=True):
            row[SIZE - 1] = 0.1
            for column, topic in enumerate(self.topics):
                row[column] = any(word in text.lower() for word in topic)
        return vectors


NOTES = [
    Piece("2.6.7", "Data destruction", "", "", "Purge media before reuse.", "a.md", 1),
    Piece(
        "7.7.8", "Honeytokens", "", "", "Fake records that raise an alert.", "a.md", 2
    ),
    Piece("4.3.8", "TPM", "", "", "A chip near the disk controller.", "a.md", 3),
]
DISKS = ("wipe", "purge")


def test_finds_a_note_that_shares_no_words(tmp_path: Path) -> None:
    assert Search(NOTES).find("wipe media?").results[0].piece.key == "2.6.7"
    assert Search(NOTES).find("wipe").results == []
    search = Search(NOTES, Meaning(FakeModel(DISKS), tmp_path / "v.npz"))
    assert search.find("wipe").results[0].piece.key == "2.6.7"


def test_a_note_found_both_ways_comes_first(tmp_path: Path) -> None:
    search = Search(NOTES, Meaning(FakeModel(DISKS), tmp_path / "v.npz"))
    assert search.find("wipe media near a chip").results[0].piece.key == "2.6.7"


class Angled:
    """Puts every question at the same similarity to the first note, and far from the others."""

    def __init__(self, similarity: float) -> None:
        self.similarity = similarity

    def encode(self, texts: Sequence[str]) -> Vectors:
        vectors = np.zeros((len(texts), SIZE), dtype=np.float32)
        for row, text in zip(vectors, texts, strict=True):
            if text.startswith(QUESTION_PREFIX):
                row[0] = self.similarity
                row[1] = (1 - self.similarity**2) ** 0.5
            else:
                row[0 if "Purge" in text else 2] = 1
        return vectors


@pytest.mark.parametrize(
    ("similarity", "question", "covered"),
    [
        (0.75, "zebra", True),  # close enough with no words in common
        (0.68, "zebra", False),
        (0.68, "purge media", True),  # the shared words tip it
        (0.68, "purge zebra", False),  # the word the notes lack is the rarer one
        (0.50, "purge media", False),  # shared words aren't enough alone
    ],
)
def test_says_when_the_notes_do_not_cover_it(
    tmp_path: Path, similarity: float, question: str, covered: bool
) -> None:
    search = Search(NOTES, Meaning(Angled(similarity), tmp_path / "v.npz"))
    found = search.find(question)
    assert found.covered is covered
    assert found.results, "the closest terms are shown either way"


def test_only_words_in_the_closest_notes_count(tmp_path: Path) -> None:
    far = [Piece(f"1.1.{n}", "Other", "", "", "Filler.", "a.md", n) for n in range(20)]
    notes = [*NOTES[:1], *far, Piece("9.9.9", "Zoo", "", "", "zebra", "a.md", 99)]
    search = Search(notes, Meaning(Angled(0.68), tmp_path / "v.npz"))
    assert not search.find("zebra").covered


def test_only_new_and_changed_notes_are_worked_out_again(tmp_path: Path) -> None:
    saved = tmp_path / "v.npz"
    first = Meaning(FakeModel(DISKS), saved).notes(["purge", "other"], quiet)
    model = FakeModel(DISKS)
    again = Meaning(model, saved).notes(["changed", "other", "purge"], quiet)
    assert model.seen == ["changed"]
    assert np.array_equal(again[2], first[0])


def test_the_same_text_twice_is_worked_out_once(tmp_path: Path) -> None:
    model = FakeModel(DISKS)
    vectors = Meaning(model, tmp_path / "v.npz").notes(["purge", "purge"], quiet)
    assert model.seen == ["purge"]
    assert vectors.shape == (2, SIZE)


def test_questions_get_the_prefix_the_model_expects(tmp_path: Path) -> None:
    model = FakeModel()
    Meaning(model, tmp_path / "v.npz").question("waf")
    assert model.seen == [QUESTION_PREFIX + "waf"]


def test_progress_survives_a_crash(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    class Failing(FakeModel):
        def encode(self, texts: Sequence[str]) -> Vectors:
            if len(self.seen) >= 6:
                raise MeaningError("out of memory")
            return super().encode(texts)

    monkeypatch.setattr(meaning, "SAVE_EVERY", 4)
    texts = [f"note {n}" for n in range(10)]
    saved = tmp_path / "v.npz"
    with pytest.raises(MeaningError):
        Meaning(Failing(), saved).notes(texts, quiet)
    model = FakeModel()
    Meaning(model, saved).notes(texts, quiet)
    assert len(model.seen) == 6


class Trap:
    def __reduce__(self) -> tuple[Any, tuple[str]]:
        return (pytest.fail, ("opening the file ran code",))


def damaged(path: Path, kind: str) -> None:
    keys = np.array([hashlib.sha256(b"x").hexdigest()])
    if kind == "text":
        path.write_text("not vectors")
    elif kind == "empty":
        path.write_bytes(b"")
    elif kind == "cut off":
        np.savez(path, keys=keys, vectors=np.zeros((1, SIZE)))
        path.write_bytes(path.read_bytes()[:900])
    elif kind == "wrong size":
        np.savez(path, keys=keys, vectors=np.zeros((1, 3)))
    elif kind == "not a number":
        np.savez(path, keys=keys, vectors=np.full((1, SIZE), np.nan))
    elif kind == "no keys":
        np.savez(path, vectors=np.zeros((1, SIZE)))
    else:
        np.savez(
            path, keys=np.array([Trap()], dtype=object), vectors=np.zeros((1, SIZE))
        )


@pytest.mark.parametrize(
    "kind",
    ["text", "empty", "cut off", "wrong size", "not a number", "no keys", "code"],
)
def test_a_damaged_file_is_made_again(tmp_path: Path, kind: str) -> None:
    saved = tmp_path / "v.npz"
    damaged(saved, kind)
    model = FakeModel(DISKS)
    Meaning(model, saved).notes(["purge"], quiet)
    assert model.seen == ["purge"]
    assert len(Meaning(model, saved).read()) == 1


def test_no_notes(tmp_path: Path) -> None:
    assert (
        Search([], Meaning(FakeModel(), tmp_path / "v.npz")).find("waf").results == []
    )


@pytest.fixture
def server(monkeypatch: pytest.MonkeyPatch) -> dict[str, bytes]:
    """Stands in for the download site. Files not listed give a 404."""
    files: dict[str, bytes] = {}

    def answer(request: httpx.Request) -> httpx.Response:
        name = str(request.url).removeprefix(meaning.SOURCE + "/")
        return (
            httpx.Response(200, content=files[name])
            if name in files
            else httpx.Response(404)
        )

    @contextmanager
    def stream(method: str, url: str, **options: Any) -> Iterator[httpx.Response]:
        with (
            httpx.Client(transport=httpx.MockTransport(answer)) as client,
            client.stream(method, url) as reply,
        ):
            yield reply

    monkeypatch.setattr(httpx, "stream", stream)
    return files


def test_downloads_and_checks_each_file(
    tmp_path: Path, server: dict[str, bytes], monkeypatch: pytest.MonkeyPatch
) -> None:
    server.update({MODEL: b"model", VOCABULARY: b"words"})
    for name, content in server.items():
        monkeypatch.setitem(SHA256, name, hashlib.sha256(content).hexdigest())
    download(tmp_path)
    assert (tmp_path / MODEL).read_bytes() == b"model"
    server.clear()
    download(tmp_path)  # nothing left to fetch


@pytest.mark.parametrize(
    "files", [{MODEL: b"something else"}, {}], ids=["changed", "missing"]
)
def test_a_bad_download_is_not_kept(
    tmp_path: Path, server: dict[str, bytes], files: dict[str, bytes]
) -> None:
    server.update(files)
    with pytest.raises(MeaningError):
        download(tmp_path)
    assert [f for f in tmp_path.rglob("*") if f.is_file()] == []


def test_a_changed_model_file_is_refused(tmp_path: Path) -> None:
    (tmp_path / VOCABULARY).write_bytes(b"changed")
    with pytest.raises(MeaningError, match="isn't the expected file"):
        Model(tmp_path)


@needs_model
def test_the_real_model(tmp_path: Path) -> None:
    model = Model(REAL)
    search = Search(NOTES, Meaning(model, tmp_path / "v.npz"))
    assert search.find("how do I erase a hard drive?").results[0].piece.key == "2.6.7"
    assert model.encode(["word " * 5000]).shape == (1, SIZE)

    def fail(*args: object) -> None:
        raise RuntimeError("bad allocation")

    model.session = type("Session", (), {"run": fail})()
    with pytest.raises(MeaningError, match="memory"):
        model.encode(["waf"])


@needs_model
def test_meaning_never_touches_the_network(tmp_path: Path) -> None:
    code = """
import os, socket, sys
from pathlib import Path
def refuse(*args, **kwargs):
    os._exit(77)
socket.socket.connect = socket.socket.connect_ex = socket.getaddrinfo = refuse
from ask.meaning import ROOT, Meaning, Model
from ask.notes import Piece
from ask.search import Search
meaning = Meaning(Model(ROOT / "models"), Path(sys.argv[1]))
assert Search([Piece("1", "WAF", "", "", "web", "a.md", 1)], meaning).find("firewall").results
"""
    done = subprocess.run(
        [sys.executable, "-c", code, str(tmp_path / "v.npz")],
        capture_output=True,
        timeout=60,
    )
    assert done.returncode == 0, done.stderr.decode()
