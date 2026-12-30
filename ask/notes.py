"""Reads the domain files and the glossary into small pieces that can be searched."""

import html
import re
from collections.abc import Iterator
from dataclasses import dataclass
from pathlib import Path

ANCHOR = re.compile(r'<a name="t-([^"]+)"></a>')
SECTION = re.compile(r"## (\S+) (.+)")
TITLE = re.compile(r"\*\*(.+)\*\*( \(review\))?")
HEADING = re.compile(r"\*\*[^*]+\*\*")
# A lesson topic is either a heading of its own or the start of a line: "**7. WAF (7.11.2):** text".
NUMBERED = re.compile(r"\*\*(\d{1,2})\. ([^*]+)\*\*|\*\*(\d{1,2})\. ([^*]+):\*\*(.+)")
SECTION_DIVIDER = re.compile(r"\*\*\d\.(?:\d+|AI) [^*]+\*\*")
TERM_ID = re.compile(r"\((\d\.(?:\d+|AI)\.\d+)\)")
TOPIC = re.compile(r"\(topic (\d+)\)")
BATCH = re.compile(r"\(topics ([^)]+)\)")
GLOSSARY_ITEM = re.compile(r"- \*\*(.+?)\*\*(.*)")

Lines = list[tuple[int, str]]


class NotesError(Exception):
    """The notes are missing or not in the shape build.py writes."""


@dataclass(frozen=True)
class Piece:
    key: str  # the same for every piece about one term
    title: str
    heading: str  # the lesson heading the text sits under, if any
    section: str
    text: str
    path: str
    line: int
    shaky: bool = False


@dataclass(frozen=True)
class Term:
    id: str
    title: str
    shaky: bool
    section: str
    path: str
    line: int
    body: Lines


def load(root: Path) -> list[Piece]:
    files = sorted((root / "domains").glob("*.md"))
    if not files:
        raise NotesError(f"no notes found in {root / 'domains'}")
    terms: dict[str, Term] = {}
    for file in files:
        for term in read_terms(file, f"domains/{file.name}"):
            if term.id in terms:
                raise NotesError(
                    f"{term.path}:{term.line}: term {term.id} appears twice"
                )
            terms[term.id] = term
    # A lesson that covers several sections is saved once in each. Repeats would skew the ranking.
    unique: dict[tuple[str, str, str], Piece] = {}
    for term in terms.values():
        for piece in term_pieces(term, terms):
            unique.setdefault((piece.key, piece.heading, piece.text), piece)
    return [*unique.values(), *read_glossary(root / "glossary.md")]


def read_lines(file: Path) -> Lines:
    try:
        text = file.read_text(encoding="utf-8-sig")
    except (OSError, UnicodeDecodeError) as error:
        raise NotesError(f"could not read {file}: {error}") from error
    # Not splitlines(): it also breaks on characters that editors don't count as a new line.
    return list(enumerate(text.split("\n"), 1))


def read_terms(file: Path, path: str) -> Iterator[Term]:
    lines = read_lines(file)
    starts = [i for i, (_, line) in enumerate(lines) if ANCHOR.fullmatch(line.strip())]
    if not starts:
        raise NotesError(f"{path}: no terms found")
    section = ""
    position = 0
    for start, end in zip(starts, [*starts[1:], len(lines)], strict=True):
        for _, line in lines[position:start]:
            if found := SECTION.fullmatch(line.strip()):
                section = f"{found[1]} {found[2]}"
        position = start
        number, line = lines[start]
        anchor = ANCHOR.fullmatch(line.strip())
        title = (
            TITLE.fullmatch(lines[start + 1][1].strip()) if start + 1 < end else None
        )
        if not anchor or not title:
            raise NotesError(f"{path}:{number}: no term title under the anchor")
        body = lines[start + 2 : end]
        after = next((i for i, (_, t) in enumerate(body) if t.startswith("## ")), None)
        yield Term(
            id=anchor[1].replace("-", ".").upper(),
            title=plain(title[1]),
            shaky=bool(title[2]),
            section=section,
            path=path,
            line=number,
            body=body[:after],
        )


def term_pieces(term: Term, terms: dict[str, Term]) -> Iterator[Piece]:
    opened = next(
        (i for i, (_, t) in enumerate(term.body) if t.startswith("<details>")), None
    )
    yield make_piece(term, "", term.line, term.body[:opened])
    if opened is None:
        return
    lesson = without_quick_checks(term.body[opened + 1 :])
    first = next((text for _, text in lesson if text.strip()), "")
    topics = batch_topics(first)

    owner, heading, start = term, "Lesson", term.line
    part: Lines = []
    split = False
    for number, text in lesson:
        found = NUMBERED.fullmatch(text.strip())
        if found or (split and text.strip() == "**On the exam**"):
            if has_text(part, split):
                yield make_piece(owner, heading, start, part)
            owner, heading, start, part, split = term, "On the exam", number, [], True
            if found:
                topic, title = int(found[1] or found[3]), found[2] or found[4]
                owner = named_term(topic, title, term, topics, terms)
                heading = plain(title)
                if found[5]:
                    part.append((number, found[5]))
        elif not SECTION_DIVIDER.fullmatch(text.strip()):
            if not part and not split:
                start = number
            part.append((number, text))
    if has_text(part, split):
        yield make_piece(owner, heading, start, part)


def batch_topics(title: str) -> set[int]:
    """The term numbers in a batch title, such as "(topics 4–6)" or "(topics 8, 9, 23)"."""
    found = BATCH.search(title)
    topics: set[int] = set()
    for first, last in re.findall(
        r"(\d+)(?:\s*[–-]\s*(\d+))?", found[1] if found else ""
    ):
        topics.update(range(int(first), int(last or first) + 1))
    return topics


def named_term(
    number: int, title: str, holder: Term, topics: set[int], terms: dict[str, Term]
) -> Term:
    """The term a numbered lesson heading is about.

    The number alone can't be trusted: "2. Access control models (topic 27)" is term 27.
    When nothing in the heading names a term, the text stays with the term that holds the lesson.
    """
    section = holder.id.rpartition(".")[0]
    if (found := TERM_ID.search(title)) and found[1] in terms:
        return terms[found[1]]
    if (found := TOPIC.search(title)) and f"{section}.{found[1]}" in terms:
        return terms[f"{section}.{found[1]}"]
    same_name = [
        term
        for term in terms.values()
        if term.id.rpartition(".")[0] == section
        and words(term.title) == words(plain(title))
    ]
    if len(same_name) == 1:
        return same_name[0]
    if number in topics and f"{section}.{number}" in terms:
        return terms[f"{section}.{number}"]
    return holder


def without_quick_checks(lesson: Lines) -> Lines:
    """Drops the quick checks: they hold my first answers, and some of those were wrong."""
    kept: Lines = []
    skipping = False
    for number, line in lesson:
        text = line.strip()
        if text.startswith("</details>"):
            break
        if text.startswith("**Answer:**") or (
            text.startswith("**") and "quick check" in text.lower()
        ):
            skipping = True
        elif HEADING.fullmatch(text):
            skipping = False
        if not skipping:
            kept.append((number, line))
    return kept


def has_text(part: Lines, in_topic: bool) -> bool:
    """Before the first topic there is often just the lesson's own heading."""
    return any(
        t.strip() and (in_topic or not HEADING.fullmatch(t.strip())) for _, t in part
    )


def make_piece(term: Term, heading: str, line: int, part: Lines) -> Piece:
    kept = (t for _, t in part if not t.startswith("Covered in the section lesson"))
    return Piece(
        key=term.id,
        title=term.title,
        heading=heading,
        section=term.section,
        text=plain("\n".join(kept)),
        path=term.path,
        line=line,
        shaky=term.shaky,
    )


def read_glossary(file: Path) -> Iterator[Piece]:
    section = ""
    for number, line in read_lines(file):
        if line.startswith("## "):
            section = line[3:].strip()
        elif found := GLOSSARY_ITEM.fullmatch(line.strip()):
            yield Piece(
                key=f"glossary:{number}",
                title=plain(found[1]),
                heading="",
                section=section,
                text=plain(found[1] + found[2]),
                path=file.name,
                line=number,
            )


def plain(text: str) -> str:
    text = re.sub(r"^> ?", "", text, flags=re.MULTILINE)
    text = html.unescape(text.replace("**", "").replace("`", ""))
    return " ".join(text.split())


def words(text: str) -> list[str]:
    return re.findall(r"\w+", text.lower())
