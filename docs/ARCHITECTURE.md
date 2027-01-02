# How `ask` works

A command that searches these notes and points to the exact line. It says so when the notes don't seem to cover the question. Later it will answer in a sentence or two from them.

It's a study tool for one person: a command line, no database, no login, no web page. It also gives me a real use for [Haystack](https://github.com/deepset-ai/haystack).

## Parts

```mermaid
flowchart LR
  N[domains, glossary] --> L[notes.py: split into pieces]
  L --> V[meaning.py: small local model]
  V <--> F[(Saved vectors)]
  L --> S[(Haystack in-memory store)]
  V --> S
  Q[Question] --> B[Word search]
  Q --> M[Search by meaning]
  S --> B
  S --> M
  B --> J[search.py: one result per term, merged by place]
  M --> J
  J --> K{Do the notes cover it?}
  K -->|yes| C[cli.py: top 5 with file and line]
  K -->|no| X[Probably not in your notes, closest terms]
```

The notes are read again on each run, so results always match them. Turning all of them into vectors takes several minutes, so those are saved and only new or changed notes are worked out again. A question takes 4 to 6 seconds on my laptop, most of it loading the model and Haystack.

If the model is missing or fails, `ask` says so and searches by words only.

## Reading the notes

There are 615 terms, but the lessons don't line up with them one to one:

- One lesson can cover ten terms and sits under the first. Each numbered topic goes to the term it names: by id "(7.3.2)", by "(topic 27)", by the same title, or by the numbers in the batch title. If none of those match, it stays with the term that holds the lesson.
- A lesson that covers several sections is saved under each one. Only one copy is searched, because repeats would skew the ranking.
- Quick checks are skipped. They hold my first answers, and some were wrong.

## "Not in your notes"

Search by meaning always finds a closest note, even for "Is Telegram secure?". So `ask` checks two things:

- how close the best note is in meaning (0 to 1)
- how much of the question's own wording turns up in the 10 closest notes, with rare words counting more (0 to 1)

The first plus a tenth of the second has to reach 0.72. Below that it says "Probably not in your notes" and still lists the closest terms, because it will sometimes be wrong. Word search alone can't judge this, so without the model it only says so when nothing matches at all.

## How good it is

The test is 60 real questions from [Security Stack Exchange](https://security.stackexchange.com): 45 the notes should answer and 15 they don't cover. The right terms were picked from the list of term titles before any search was run, and haven't been changed since. The questions and links are in `measure/questions.json`.

On the 40 questions used for tuning:

| Search | Right term first | In the top 5 | Says "not in the notes" when they don't cover it |
|---|---:|---:|---:|
| Plain word search | 13 of 30 | 19 of 30 | 0 of 10 |
| Filler words skipped, word forms matched | 12 of 30 | 21 of 30 | 0 of 10 |
| Meaning only | 14 of 30 | 27 of 30 | 0 of 10 |
| Words and meaning | 17 of 30 | 28 of 30 | 0 of 10 |
| **The same, with the "not in your notes" check (now)** | **17 of 30** | **28 of 30** | **8 of 10** |

The other 20 are set aside for the final numbers and haven't been scored. With sets this small, one question moves a score by 3 points or more, so only a clear gain counts.

The two misses are "Safely load a pickle file?" (the notes mention pickle under AI model files, not under deserialization) and "Security risks of fetching user-supplied URLs" (SSRF).

The check also wrongly says "not in your notes" for 1 of the 30 the notes do cover: "What are the differences between TPM and HSM?". Its numbers were picked on these same questions, so expect it to do a bit worse on new ones. When I picked the cut-off on 39 questions and tried it on the one left out, for each of the 40, it got 7 of 10 right and 3 of 30 wrong. As a second check I asked "What is ...?" for all 1,025 titles in the notes, and it wrongly rejected 2.

Meaning does most of the work. Words add one question here, which could be chance. I kept them because they need no model and match exact names like "SP 800-88".

To run it: `uv run python measure/score.py`, or with `--words` to leave meaning out. CI runs it too.

## Decisions

| Decision | Why | Cost |
|---|---|---|
| Haystack | I want to learn it on something I use | More to install than a hand-written search |
| Words and meaning together | Best score, and words still work without the model | A 133 MB download and a few minutes of setup |
| bge-small-en-v1.5 | Small enough for a laptop with no graphics card, MIT licence | Bigger models may do better; not tried |
| Lists merged by place, not score | The two kinds of score can't be compared | A very strong match on one side counts no more than a normal one |
| Show the closest terms even when it says no | A wrong "no" costs a glance, not the answer | More to read when the notes really have nothing |
| File and line, not a web link | Opens the exact spot in the editor | Only useful with the repo on the laptop |

## Threat model (STRIDE)

| Threat | Example | Defence |
|---|---|---|
| Spoofing | Not relevant with one local user | None |
| Tampering | A changed note gives a wrong answer | Every result shows its file and line, and git has the history |
| Tampering | The model file is swapped | Fixed version, and its checksum is checked on every run |
| Repudiation | Not relevant with one user | None |
| Information disclosure | Questions or notes sent to an outside service | Usage reporting is turned off in code; the model runs on the laptop; tests run both searches with network calls blocked |
| Denial of service | A huge question | 500 character limit |
| Elevation of privilege | Opening a tampered vector file runs code | Loaded without pickle; a damaged file is thrown away and made again |
| Elevation of privilege | A bad package runs code on my laptop | Locked versions, a week's wait on new releases, and an audit in CI |

## Still to come

1. Short answers from a model running on the laptop, with sources checked.
2. The final score, on the 20 questions set aside.
