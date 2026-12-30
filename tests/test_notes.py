from collections.abc import Callable
from pathlib import Path

import pytest

from ask.notes import NotesError, Piece, load

Write = Callable[..., Path]
REPO = Path(__file__).parents[1]


def term(number: str, title: str, body: str = "Short explanation.") -> str:
    return f'<a name="t-{number}"></a>\n**{title}**\n\n{body}\n\n'


def lesson(body: str) -> str:
    return f"Short explanation.\n\n<details><summary>Lesson (01 Nov 2026)</summary>\n\n{body}\n\n</details>"


def domain(*terms: str) -> str:
    return "# Domain 5: Coding\n\n## 5.1 Secure coding\n\n" + "".join(terms)


def under(pieces: list[Piece], heading: str) -> Piece:
    found = [p for p in pieces if p.heading == heading]
    assert len(found) == 1
    return found[0]


def test_reads_a_term(write_notes: Write) -> None:
    text = domain(
        term("5-1-1", "Fail secure", "Close &lt;all> doors.\n\n> On the exam: `deny`.")
    )
    piece = load(write_notes(text))[0]
    assert piece == Piece(
        key="5.1.1",
        title="Fail secure",
        heading="",
        section="5.1 Secure coding",
        text="Close <all> doors. On the exam: deny.",
        path="domains/01-domain.md",
        line=5,
    )


def test_marks_shaky_terms(write_notes: Write) -> None:
    text = (
        domain(term("5-1-1", "Known"))
        + '<a name="t-5-1-2"></a>\n**CASB** (review)\n\nCloud.\n'
    )
    known, shaky = load(write_notes(text))[:2]
    assert not known.shaky
    assert shaky.shaky
    assert shaky.title == "CASB"


def test_a_term_takes_the_section_above_it(write_notes: Write) -> None:
    text = domain(
        term("5-1-1", "One"), "## 5.AI AI additions\n\n", term("5-ai-1", "Two")
    )
    one, two = load(write_notes(text))[:2]
    assert (one.key, one.section) == ("5.1.1", "5.1 Secure coding")
    assert (two.key, two.section) == ("5.AI.1", "5.AI AI additions")
    assert "additions" not in one.text


def test_reads_the_glossary(write_notes: Write) -> None:
    radius, otp = load(write_notes(domain(term("5-1-1", "One"))))[1:]
    assert radius.title == "RADIUS"
    assert radius.text.startswith(
        "RADIUS (Remote Authentication Dial-In User Service): UDP"
    )
    assert (radius.section, radius.path, radius.line) == (
        "1.1 Core concepts",
        "glossary.md",
        7,
    )
    assert otp.text == "OTP: One-time password."


@pytest.mark.parametrize(
    ("first_line", "heading"),
    [
        ("Batch", "9. Something else (topic 3)"),
        ("Batch", "9. Something else (5.1.3)"),
        ("Batch", "9. Race conditions / TOCTOU"),
        ("Batch 1 (topics 1–3)", "3. Something else"),
        ("Batch 1 (topics 1, 3)", "3. Something else"),
    ],
    ids=["topic number", "term id", "same name", "topic range", "topic list"],
)
def test_a_lesson_topic_goes_to_the_term_it_names(
    write_notes: Write, first_line: str, heading: str
) -> None:
    text = domain(
        term(
            "5-1-1",
            "Holder",
            lesson(f"**{first_line}**\n\n**{heading}**\n\nCheck then use."),
        ),
        term("5-1-2", "Other"),
        term("5-1-3", "Race conditions / TOCTOU"),
    )
    piece = under(load(write_notes(text)), heading.partition(". ")[2])
    assert piece.key == "5.1.3"
    # The line points at the text, not at term 3.
    assert text.split("\n")[piece.line - 1] == f"**{heading}**"


@pytest.mark.parametrize(
    "heading", ["Laws are vague", "Laws (topic 40)", "Laws (9.9.9)"]
)
def test_a_topic_that_names_no_term_stays_with_its_lesson(
    write_notes: Write, heading: str
) -> None:
    text = domain(
        term("5-1-1", "Holder", lesson(f"**Batch**\n\n**2. {heading}**\n\nSome text.")),
        term("5-1-2", "The wrong guess"),
    )
    assert under(load(write_notes(text)), heading).key == "5.1.1"


def test_reads_topics_written_on_one_line(write_notes: Write) -> None:
    body = "**1. Holder (5.1.1):** first.\n\n**5.2 Next section**\n\n**2. WAF (5.1.2):** **outside** the app."
    text = domain(term("5-1-1", "Holder", lesson(body)), term("5-1-2", "WAF"))
    pieces = load(write_notes(text))
    assert under(pieces, "Holder (5.1.1)").text == "first."
    assert under(pieces, "WAF (5.1.2)").text == "outside the app."
    assert under(pieces, "WAF (5.1.2)").key == "5.1.2"


def test_exam_tips_for_the_whole_batch_do_not_join_the_last_topic(
    write_notes: Write,
) -> None:
    body = (
        "**Batch**\n\n**2. WAF**\n\nOutside the app.\n\n**On the exam**\n\nMixed tips."
    )
    text = domain(term("5-1-1", "Holder", lesson(body)), term("5-1-2", "WAF"))
    pieces = load(write_notes(text))
    assert under(pieces, "WAF").text == "Outside the app."
    assert under(pieces, "On the exam").key == "5.1.1"


def test_leaves_out_quick_checks(write_notes: Write) -> None:
    body = (
        "Real text.\n\n**Quick check + your answers**\n\n1. I said WRONG\n\n"
        "**Hook**\n\nKept hook.\n\n**Quick check:** QUESTION\n\n**Answer:** WRONG again\n\nand WRONG"
    )
    pieces = load(write_notes(domain(term("5-1-1", "Holder", lesson(body)))))
    text = " ".join(p.text for p in pieces)
    assert "Kept hook." in text
    assert "WRONG" not in text
    assert "QUESTION" not in text


def test_a_repeated_lesson_counts_once(write_notes: Write) -> None:
    body = lesson("**1. WAF (5.1.2):** outside the app.")
    text = domain(
        term("5-1-1", "One", body), term("5-1-2", "WAF"), term("5-1-3", "Three", body)
    )
    under(load(write_notes(text)), "WAF (5.1.2)")


@pytest.mark.parametrize(
    ("text", "message"),
    [
        ("# Domain 5\n\nNothing here.\n", "no terms found"),
        ('<a name="t-5-1-1"></a>\nNot bold\n', "01-domain.md:1: no term title"),
        ('<a name="t-5-1-1"></a>', "01-domain.md:1: no term title"),
        (term("5-1-1", "One") + term("5-1-1", "Two"), "term 5.1.1 appears twice"),
    ],
    ids=["no terms", "no title", "cut off", "repeated id"],
)
def test_says_what_is_wrong_with_the_notes(
    write_notes: Write, text: str, message: str
) -> None:
    root = write_notes(text)
    with pytest.raises(NotesError, match=message):
        load(root)


def test_missing_notes(tmp_path: Path) -> None:
    with pytest.raises(NotesError, match="no notes found"):
        load(tmp_path)


def test_missing_glossary(write_notes: Write) -> None:
    root = write_notes(domain(term("5-1-1", "One")))
    (root / "glossary.md").unlink()
    with pytest.raises(NotesError, match="could not read"):
        load(root)


def test_a_file_that_is_not_utf8(write_notes: Write) -> None:
    root = write_notes(domain(term("5-1-1", "One")))
    (root / "domains" / "01-domain.md").write_bytes(b"caf\xe9")
    with pytest.raises(NotesError, match="could not read"):
        load(root)


def test_windows_line_endings(write_notes: Write) -> None:
    root = write_notes(domain(term("5-1-1", "One")))
    file = root / "domains" / "01-domain.md"
    before = load(root)
    file.write_bytes(file.read_bytes().replace(b"\r\n", b"\n").replace(b"\n", b"\r\n"))
    assert load(root) == before


def test_reads_every_term_in_the_real_notes() -> None:
    pieces = load(REPO)
    anchors = sum(
        file.read_text(encoding="utf-8").count('<a name="t-')
        for file in (REPO / "domains").glob("*.md")
    )
    assert len({p.key for p in pieces if p.path != "glossary.md"}) == anchors
    assert all(p.text for p in pieces)
    assert under(pieces, "Access control models (topic 27)").key == "5.1.27"


@pytest.mark.parametrize("line", ["**Agent** inside the **app**", "**Deter = scare.**"])
def test_keeps_a_topic_written_in_bold(write_notes: Write, line: str) -> None:
    text = domain(
        term("5-1-1", "Holder", lesson(f"**Batch**\n\n**1. IAST**\n\n{line}"))
    )
    assert under(load(write_notes(text)), "IAST").text == line.replace("**", "")
