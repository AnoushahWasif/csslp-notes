from pathlib import Path

from ask.notes import Piece, load
from ask.search import Search
from measure.score import Question, read_questions, score

REPO = Path(__file__).parents[1]


def question(text: str, *terms: str) -> Question:
    return Question(text, list(terms), False, "", "", "")


def test_counts_each_kind_of_result() -> None:
    notes = [
        Piece("1.1.1", "WAF", "", "", "firewall firewall for web apps", "a.md", 1),
        Piece(
            "1.1.2",
            "IDS",
            "",
            "",
            "sits near the firewall and watches traffic",
            "a.md",
            2,
        ),
    ]
    result = score(
        Search(notes),
        [
            question("firewall", "1.1.1"),
            question("firewall", "1.1.2", "9.9.9"),
            question("traffic", "1.1.1"),
            question("zebra", "1.1.1"),
            question("zebra"),
            question("firewall"),
        ],
    )
    assert (result.covered, result.first, result.in_top) == (4, 1, 2)
    assert (result.not_covered, result.admitted) == (2, 1)
    assert result.gave_up == ["zebra"]
    assert result.misses == [
        ("traffic", ["1.1.1"], ["1.1.2"]),
        ("zebra", ["1.1.1"], []),
    ]


def test_the_question_set() -> None:
    questions = read_questions()
    known = {piece.key for piece in load(REPO)}
    assert len({q.url for q in questions}) == len(questions) == 60
    assert all(set(q.terms) <= known for q in questions)
    assert all(q.author and q.license for q in questions)
    for final, covered, not_covered in [(False, 30, 10), (True, 15, 5)]:
        part = [q for q in questions if q.final == final]
        assert sum(bool(q.terms) for q in part) == covered
        assert sum(not q.terms for q in part) == not_covered
