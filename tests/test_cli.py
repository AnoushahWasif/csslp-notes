import os
import subprocess
import sys
from collections.abc import Callable
from pathlib import Path

import pytest

from ask.cli import SNIPPET, main, snippet
from ask.meaning import MeaningError
from ask.search import Found, Result, Search

Write = Callable[..., Path]

NOTE = """## 1.2 Principles

<a name="t-1-2-1"></a>
**Fail secure** (review)

Errors → deny ✅
"""


def test_prints_the_term_and_where_it_is(
    write_notes: Write, capsys: pytest.CaptureFixture[str]
) -> None:
    assert main(["fail", "secure?", "--notes", str(write_notes(NOTE))]) == 0
    assert capsys.readouterr().out == (
        "1. Fail secure (marked shaky)\n"
        "   1.2 Principles\n"
        "   Errors → deny ✅\n"
        "   domains/01-domain.md:3\n\n"
    )


def test_says_when_a_result_is_from_the_glossary(
    write_notes: Write, capsys: pytest.CaptureFixture[str]
) -> None:
    assert main(["radius", "--notes", str(write_notes(NOTE))]) == 0
    out = capsys.readouterr().out
    assert "Glossary, 1.1 Core concepts" in out
    assert "glossary.md:7" in out


def test_without_the_model_it_searches_words_and_says_so(
    write_notes: Write, capsys: pytest.CaptureFixture[str]
) -> None:
    assert main(["errors", "--notes", str(write_notes(NOTE))]) == 0
    printed = capsys.readouterr()
    assert printed.out.startswith("1. Fail secure")
    assert "the model isn't downloaded. Searching by words only." in printed.err
    assert "uv run python -m ask.meaning" in printed.err


def test_when_the_model_fails_it_searches_words(
    write_notes: Write,
    capsys: pytest.CaptureFixture[str],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    class Failing:
        def notes(self, *args: object) -> None:
            raise MeaningError("the model failed")

    monkeypatch.setattr("ask.meaning.load_meaning", Failing)
    assert main(["errors", "--notes", str(write_notes(NOTE))]) == 0
    assert "the model failed. Searching by words only." in capsys.readouterr().err


def test_nothing_found(write_notes: Write, capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["zebra", "--notes", str(write_notes(NOTE))]) == 1
    assert capsys.readouterr().out == "Not in your notes.\n"


def test_a_weak_match_is_shown_with_a_warning(
    write_notes: Write,
    capsys: pytest.CaptureFixture[str],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    def weak(self: Search, question: str, top: int) -> Found:
        return Found([Result(self.pieces[0], 0.1)], covered=False)

    monkeypatch.setattr(Search, "find", weak)
    assert main(["telegram", "--notes", str(write_notes(NOTE))]) == 1
    out = capsys.readouterr().out
    assert out.startswith("Probably not in your notes. The closest terms:\n\n1. ")
    assert "domains/01-domain.md:3" in out


def test_errors_are_one_line(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    assert main(["waf", "--notes", str(tmp_path)]) == 2
    assert capsys.readouterr().err.startswith("ask: no notes found in")


def test_an_empty_question(
    write_notes: Write, capsys: pytest.CaptureFixture[str]
) -> None:
    assert main([" ", "--notes", str(write_notes(NOTE))]) == 2
    assert capsys.readouterr().err.endswith("ask: the question is empty\n")


@pytest.mark.parametrize("top", ["0", "51", "-1", "two", "²"])
def test_refuses_a_bad_top(top: str, capsys: pytest.CaptureFixture[str]) -> None:
    with pytest.raises(SystemExit, match="2"):
        main(["waf", f"--top={top}"])
    assert "from 1 to 50" in capsys.readouterr().err


def test_prints_arrows_on_an_old_windows_terminal(write_notes: Write) -> None:
    root = write_notes(NOTE)
    done = subprocess.run(
        [sys.executable, "-X", "utf8=0", "-m", "ask.cli", "fail", "--notes", str(root)],
        capture_output=True,
        env={**os.environ, "PYTHONIOENCODING": "cp1252"},
        timeout=60,
    )
    assert done.returncode == 0, done.stderr.decode()
    assert "Errors → deny ✅".encode() in done.stdout


def test_cuts_long_text_between_words() -> None:
    assert snippet("short") == "short"
    cut = snippet("word " * 100)
    assert cut.endswith("word...")
    assert len(cut) <= SNIPPET + 3
