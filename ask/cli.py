"""Usage: ask "SLE vs ALE?" """

import argparse
import sys
from pathlib import Path

from ask.notes import NotesError, load

SNIPPET = 240


def count(text: str) -> int:
    if not text.isascii() or not text.isdigit() or not 1 <= int(text) <= 50:
        raise argparse.ArgumentTypeError("must be a number from 1 to 50")
    return int(text)


def parse(args: list[str] | None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="ask", description="Search my CSSLP notes from the terminal."
    )
    parser.add_argument("question", nargs="+")
    parser.add_argument(
        "--top", type=count, default=5, help="how many terms to show (default: 5)"
    )
    parser.add_argument(
        "--notes",
        type=Path,
        default=Path(__file__).parents[1],
        help="folder with domains/ and glossary.md (default: this repo)",
    )
    return parser.parse_args(args)


def snippet(text: str) -> str:
    if len(text) <= SNIPPET:
        return text
    return text[:SNIPPET].rsplit(" ", 1)[0] + "..."


def main(args: list[str] | None = None) -> int:
    options = parse(args)
    # The notes are full of arrows and ticks that a Windows terminal's default encoding can't print.
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    # These take about 2 seconds, so --help skips them.
    from ask.meaning import MeaningError, load_meaning, report
    from ask.search import Search

    question = " ".join(options.question)
    try:
        pieces = load(options.notes)
        try:
            found = Search(pieces, load_meaning(), report).find(question, options.top)
        except MeaningError as error:
            report(f"{error}. Searching by words only.")
            report("To set up search by meaning: uv run python -m ask.meaning")
            found = Search(pieces).find(question, options.top)
    except (NotesError, ValueError) as error:
        report(str(error))
        return 2
    if not found.results:
        print("Not in your notes.")
        return 1
    if not found.covered:
        print("Probably not in your notes. The closest terms:\n")
    for number, result in enumerate(found.results, 1):
        piece = result.piece
        shaky = " (marked shaky)" if piece.shaky else ""
        where = "Glossary, " if piece.path == "glossary.md" else ""
        print(f"{number}. {piece.title}{shaky}")
        print(f"   {where}{piece.section}")
        print(f"   {snippet(piece.text)}")
        print(f"   {piece.path}:{piece.line}\n")
    return 0 if found.covered else 1


if __name__ == "__main__":
    sys.exit(main())
