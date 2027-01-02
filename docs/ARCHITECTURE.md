# How `ask` works

A command that searches these notes and points to the exact line. Later it will answer in a sentence or two from the notes, and say so when they don't cover something.

It's a study tool for one person: a command line, no database, no login, no web page. It also gives me a real use for [Haystack](https://github.com/deepset-ai/haystack).

## Parts

```mermaid
flowchart LR
  N[domains, glossary] --> L[notes.py: split into pieces]
  L --> S[(Haystack in-memory store)]
  Q[Question] --> B[search.py: word search]
  S --> B
  B --> T[One result per term]
  T --> C[cli.py: top 5 with file and line]
```

Everything is read and indexed again on each run, so results always match the notes. That takes about half a second. The whole command takes about 2 seconds, most of it Python loading Haystack.

## Reading the notes

There are 615 terms, but the lessons don't line up with them one to one:

- One lesson can cover ten terms and sits under the first. Each numbered topic goes to the term it names: by id "(7.3.2)", by "(topic 27)", by the same title, or by the numbers in the batch title. If none of those match, it stays with the term that holds the lesson.
- A lesson that covers several sections is saved under each one. Only one copy is searched, because repeats would skew the ranking.
- Quick checks are skipped. They hold my first answers, and some were wrong.

## How good it is

The test is 60 real questions from [Security Stack Exchange](https://security.stackexchange.com): 45 the notes should answer and 15 they don't cover. The right terms were picked from the list of term titles before any search was run, and haven't been changed since. The questions and links are in `measure/questions.json`.

Word search on the 40 questions used for tuning:

| Search | Right term first | In the top 5 | Says "not in the notes" when they don't cover it |
|---|---:|---:|---:|
| Plain word search | 13 of 30 | 19 of 30 | 0 of 10 |
| Filler words skipped, word forms matched | 12 of 30 | 21 of 30 | 0 of 10 |

The other 20 are set aside for the final numbers and haven't been scored. With sets this small, one question moves a score by 3 points or more, so only a clear gain counts.

What it still misses is a question that uses other words than the notes do, such as "pickle file" for deserialization.

To run it: `uv run python measure/score.py`

## Decisions

| Decision | Why | Cost |
|---|---|---|
| Haystack | I want to learn it on something I use | More to install than a hand-written search |
| Word search first | Needs no model and gives a score to beat | "How do I wipe a disk" doesn't find data destruction |
| No saved index | Nothing to go stale, and no index file to tamper with | About half a second per run |
| File and line, not a web link | Opens the exact spot in the editor | Only useful with the repo on the laptop |

## Threat model (STRIDE)

| Threat | Example | Defence |
|---|---|---|
| Spoofing | Not relevant with one local user | None |
| Tampering | A changed note gives a wrong answer | Every result shows its file and line, and git has the history |
| Repudiation | Not relevant with one user | None |
| Information disclosure | Questions or notes sent to an outside service | Usage reporting is turned off in code; a test runs a search with network calls blocked |
| Denial of service | A huge question | 500 character limit |
| Elevation of privilege | A bad package runs code on my laptop | Locked versions, a week's wait on new releases, and an audit in CI |

## Still to come

1. Search by meaning, kept only if it beats the word search score above.
2. Short answers from a model running on the laptop, with sources checked, and "not in your notes" when there's no good match.
