import subprocess
import sys

import pytest

from ask.notes import Piece
from ask.search import MAX_QUESTION, Search


def piece(key: str, title: str, text: str, line: int = 1) -> Piece:
    return Piece(key, title, "", "1.1 Core", text, "domains/01.md", line)


NOTES = [
    piece("1.1.1", "SLE, ARO, ALE", "ALE is SLE times ARO, per year."),
    piece("1.1.2", "Data destruction", "NIST SP 800-88: clear, purge, destroy."),
    piece("1.1.3", "WAF", "Filters HTTP outside the app."),
]


def keys(question: str, notes: list[Piece] = NOTES, top: int = 5) -> list[str]:
    return [result.piece.key for result in Search(notes).find(question, top).results]


def test_the_best_term_comes_first() -> None:
    assert keys("SLE vs ALE?")[0] == "1.1.1"
    assert keys("sp 800-88")[0] == "1.1.2"


def test_titles_are_searchable() -> None:
    assert keys("waf") == ["1.1.3"]


def test_word_forms_match() -> None:
    notes = [
        piece("1.1.1", "Crypto", "Encrypting disks."),
        piece("1.1.2", "Other", "Disk."),
    ]
    assert keys("is it encrypted?", notes) == ["1.1.1"]


def test_filler_words_do_not_count() -> None:
    notes = [
        piece("1.1.1", "Consent", "what is the use of the data and why do we use it"),
        piece("1.1.2", "Honeypot", "A trap."),
    ]
    assert keys("what is the use of a honeypot", notes) == ["1.1.2"]


def test_a_term_with_many_matching_pieces_takes_one_place() -> None:
    crowd = [piece("9.9.9", "Firewall", f"firewall firewall {n}", n) for n in range(80)]
    other = piece(
        "1.1.4", "Network", "A longer note that mentions a firewall one time."
    )
    assert keys("firewall", [*crowd, other]) == ["9.9.9", "1.1.4"]


def test_shows_no_more_than_asked_for() -> None:
    notes = [piece(f"1.1.{n}", f"Term {n}", "key") for n in range(9)]
    assert len(keys("key", notes, top=3)) == 3


@pytest.mark.parametrize(
    "question", ["zebra", "what is it", "???", "🙂", "x" * MAX_QUESTION]
)
def test_nothing_matches(question: str) -> None:
    assert keys(question) == []


def test_word_search_alone_says_not_covered_only_when_nothing_matches() -> None:
    assert Search(NOTES).find("waf").covered
    assert not Search(NOTES).find("zebra").covered
    assert not Search(NOTES).find("what is it").covered


def test_no_notes() -> None:
    assert keys("waf", []) == []


@pytest.mark.parametrize("question", ["", "  \n", "x" * (MAX_QUESTION + 1)])
def test_refuses_empty_and_very_long_questions(question: str) -> None:
    with pytest.raises(ValueError, match="the question is"):
        keys(question)


def test_search_never_touches_the_network() -> None:
    # A separate process, so the import is covered too, with usage reporting asked for.
    code = """
import os, socket
os.environ["HAYSTACK_TELEMETRY_ENABLED"] = "True"
def refuse(*args, **kwargs):
    os._exit(77)
socket.socket.connect = socket.socket.connect_ex = socket.getaddrinfo = refuse
from ask.cli import main
code = main(["fail", "secure"])
from haystack.telemetry import _telemetry
assert _telemetry.telemetry is None
raise SystemExit(code)
"""
    done = subprocess.run([sys.executable, "-c", code], capture_output=True, timeout=60)
    assert done.returncode == 0, done.stderr.decode()
