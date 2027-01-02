"""Scores the search on real questions: uv run python measure/score.py

A third of the questions are set aside. --final scores those instead. Run it only for the
final numbers, otherwise they stop being a fair test.
"""

import argparse
import json
import sys
from dataclasses import dataclass
from pathlib import Path

from ask.meaning import load_meaning, report
from ask.notes import load
from ask.search import Search

ROOT = Path(__file__).parents[1]
TOP = 5


@dataclass(frozen=True)
class Question:
    question: str
    terms: list[
        str
    ]  # any of these is a right answer; none means the notes don't cover it
    final: bool
    url: str
    author: str
    license: str


@dataclass(frozen=True)
class Score:
    covered: int
    first: int
    in_top: int
    not_covered: int
    admitted: int
    misses: list[tuple[str, list[str], list[str]]]


def read_questions(file: Path = ROOT / "measure" / "questions.json") -> list[Question]:
    return [Question(**item) for item in json.loads(file.read_text(encoding="utf-8"))]


def score(search: Search, questions: list[Question]) -> Score:
    covered = first = in_top = not_covered = admitted = 0
    misses = []
    for item in questions:
        found = [r.piece.key for r in search.find(item.question, TOP)]
        if not item.terms:
            not_covered += 1
            admitted += not found
            continue
        covered += 1
        first += bool(found) and found[0] in item.terms
        if set(found) & set(item.terms):
            in_top += 1
        else:
            misses.append((item.question, item.terms, found))
    return Score(covered, first, in_top, not_covered, admitted, misses)


def main() -> None:
    parser = argparse.ArgumentParser(description="Score the search on real questions.")
    parser.add_argument(
        "--final", action="store_true", help="score the set-aside third"
    )
    parser.add_argument(
        "--words", action="store_true", help="leave out search by meaning"
    )
    options = parser.parse_args()
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    questions = [q for q in read_questions() if q.final == options.final]
    meaning = None if options.words else load_meaning()
    result = score(Search(load(ROOT), meaning, report), questions)
    print(f"Right term first:        {result.first} of {result.covered}")
    print(f"Right term in the top {TOP}: {result.in_top} of {result.covered}")
    print(f'Said "not in the notes": {result.admitted} of {result.not_covered}')
    print("\nMissed:")
    for question, terms, found in result.misses:
        print(f"- {question}\n  wanted {', '.join(terms)}; got {', '.join(found)}")


if __name__ == "__main__":
    main()
