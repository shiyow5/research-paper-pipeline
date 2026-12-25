---
name: research-paper-pipeline
description: Write, review, verify and revise a research paper end to end. Use for Word or Japanese prose review, experimental design, novelty checks, mock review panels, resuming research projects, drafting or restructuring a paper or any of its sections, checking whether prose sounds AI-generated, running a self-review or peer review, checking claims against evidence, auditing LaTeX formatting and citations against a venue template, preparing a response to reviewers, or when the user asks whether a draft is ready to submit. Covers IEEE and ACM conference and journal formats.
---

# Research paper pipeline

A paper fails for one of four reasons, and they are not equally expensive to fix:

| Failure | Found by | Cost to fix late |
|---|---|---|
| Submission rules broken (format, page count, authorship) | A clerk, in 30 seconds | Total — desk reject, zero |
| A claim the evidence does not support | A careful reviewer | High — may need new experiments |
| An argument the reader cannot follow | Any reviewer | Medium — restructure |
| Sentences that are unclear or wordy | A copy editor | Low — rewrite |

Work in that order. Do not polish sentences in a draft whose argument is broken,
and never let a formatting rule sink a paper that is otherwise finished.

## Routing

| The user wants | Read | Then |
|---|---|---|
| Experimental design or novelty assessment | `references/project.md`, `references/literature.md` | Produce DESIGN.md and NOVELTY.md as applicable |
| Resume a project or verify evidence | `references/project.md` | Refresh the ledger and progress before continuing |
| Multi-agent mock peer review | `references/project.md`, `references/review.md` | Collect six specialist reviews and resolve disagreements |
| Word, plain text or Japanese | `references/project.md` | Run the appropriate checks and state their scope |
| A paper written from their results, start to finish | `references/workflow.md` | Follow its stages in order. Each stage names the reference files it needs; expect to read most of them |
| A full check of a draft | `references/submission.md`, `references/audit.md` | `scripts/check_all.py`, then the four audits |
| To plan a new paper | `references/structure.md` | Outline, then draft section by section |
| To restructure an existing draft | `references/structure.md`, "Restructuring a draft that already exists"; `literature.md` for related work | Run `check_format.py` (with the call's limits) and `check_citations.py`, do the numbers audit, then reverse-outline |
| To find and organize related work | `references/literature.md` | Build the gap statement (pattern in `structure.md`) |
| Clearer sentences | `references/expression.md` | Read against "Wording to question" |
| Prose that does not read as filler | `references/prose-review.md` | Fresh readers quote generic passages; repair with specifics; repeat with new readers |
| Does this paper sound AI-generated? | `references/prose-review.md`, "AI writing impressions" | Review with independent AI readers, revise and repeat with fresh sessions until all score 3 |
| Claims that survive review | `references/evidence.md` | The numbers and results audits in `audit.md` |
| Definitions, notation, proofs | `references/technical.md` | — |
| Template, figures, tables, citations | `references/formatting.md` | Run `scripts/check_format.py` |
| A review of a draft (theirs or someone else's) | `references/review.md` | Follow the review protocol |
| To answer reviewers | `references/response.md` | Check each concern against the paper (scripts included), then build the concern table |
| "Is this ready to submit?" | `references/submission.md`, then `evidence.md` and `formatting.md` | Run the commands in "Running the checks", then report in three parts |

Read only what the task needs. The reference files are independent. The exception is
a readiness check, which draws on three of them.

## The one rule that governs everything else

**Every number and every claim in the paper must be traceable to something you can
open.** A results table traces to a log file. A citation traces to a publisher page.
A comparison traces to a run you can repeat. When you cannot open the source, the
claim is not yet in the paper — it is a note to yourself.

This is what makes the verification steps mechanical rather than a matter of taste,
and it is why `scripts/` exists.

## Working loop

```
  plan ──► draft ──► self-review ──► verify ──► revise ──► submit
            ▲                                     │
            └─────────────────────────────────────┘
```

1. **Plan.** Fix the research question, the claim, and the evidence that supports it
   before writing prose. If you cannot state the claim in one sentence and name the
   evidence for it, the paper is not ready to draft.
2. **Draft.** One idea per paragraph, topic sentence first. Write the sections in the
   order that is easiest to write (Method → Results → Related Work → Introduction →
   Discussion → Conclusion → Abstract → Title), not the order they are read.
3. **Self-review.** Review your own draft as an outsider, using `references/review.md`.
   Read it once for argument, once for evidence, once for sentences — separately.
4. **Verify.** Run the scripts for the rules. Do the audits for the content: numbers
   against the logs, sentences against the tables, citations against their sources. This is the step people skip and reviewers do not.
5. **Revise.** Fix the argument before the sentences.
6. **Submit.** Confirm the submission rules last, as a gate, not as a goal.

The loop describes a paper written from nothing. **With a draft already in hand, start at
Verify**: read the call, run the scripts, and settle what is false or over the limit
before touching structure or sentences.

**When the author asks for advice and not for text** ("tell me how to fix it", "don't
write it for me"), give outlines, diagnoses and questions to answer. Do not hand back
rewritten prose.

## Checking your own work

When reporting on a draft, separate three things that get conflated:

- **A rule violation** — the paper breaks a stated requirement. Must be fixed.
- **An inaccuracy** — the paper asserts something that is false or that its own data
  contradict. Must be fixed, even if nobody would notice.
- **A weakness** — the work is thin somewhere. The author may choose to leave it.

Authors can reasonably ship weaknesses. They cannot reasonably ship inaccuracies.
Say which kind each finding is, and never present a weakness as if it were a rule.

Three cases that are easy to misfile:

- **A broken build product** — a printed "??", a missing or placeholder figure, a
  reference to a table that does not exist — is an inaccuracy: the paper points at
  something that is not there.
- **A strong claim with no experiment behind it** ("generalizes to unseen workloads" with
  no held-out workload) is an inaccuracy when the paper says it measured something it
  does not report, and a weakness when it is only stated too broadly.
- **A convention** (caption position, no vertical rules, `~` before `\cite`) is a rule
  violation only when the call requires the convention, as in "follow IEEE style".
  Otherwise it is a weakness, and usually a cheap one to fix.

Bibliography errors follow the same split: a reference with wrong or missing data (no
year, the wrong venue, one work listed twice) is an inaccuracy; a preprint cited where a
published version exists is a weakness unless the venue's style requires otherwise.

## Scripts

The scripts check the rules and the build, and prepare material for reading. They do not
judge content. All are in `scripts/` and follow `\input`. They need only the Python
standard library, except that reading a PDF needs PyMuPDF (`pip install pymupdf`). The
examples say `python3`; where only `python` exists, use that. They never write into the
paper's directory.

| Script | What it settles | Exit 1 means |
|---|---|---|
| `check_format.py` | template, floats, labels, citation use; with `--pdf`, page limits, paper size, "??", fonts; with `--anonymous`, identity leaks | a FAIL row |
| `check_citations.py` | duplicate keys and works, preprints, missing fields, undefined citations | a duplicate, a missing field or an undefined key |
| `check_quotes.py` | whether each passage a response quotes from the paper is in the PDF | a quoted passage is not in the paper |
| `check_figures.py` | from the compiled PDF: type smaller than 6 pt, image resolution, how far each PNG is scaled down | small type, low resolution or JPEG |
| `check_references.py` | online: whether each reference exists in Crossref, Semantic Scholar, arXiv or OpenAlex, under the cited year | an entry not found or under another year (3: lookups incomplete) |
| `verify_build.sh` | whether the paper builds from only the files you will upload | the build is not clean (3: no TeX installed) |

| Script | What it prepares |
|---|---|
| `render_figures.py` | every figure and table as an image, at print size and enlarged, with the sentences that refer to it |
| `cite_contexts.py` | each citing sentence beside the source's title and, online, its abstract and a link to the source |
| `check_all.py` | runs the checks above into one directory, with a line per check |
| `new_paper.py` | the skeleton of a new IEEE or ACM paper |

```bash
python3 scripts/check_all.py paper.tex --pdf paper.pdf --bib refs.bib --out review/ \
        --max-pages 8 --paper letter [--anonymous] [--online]
bash    scripts/verify_build.sh paper.tex figures IEEEtran.cls refs.bib
```

`check_all.py` exits 1 when a rule check fails. A lookup that an index refused is shown as
INCOMPLETE and does not change the exit status; run it again later. A warning you have
looked into (a preprint with no published version, proceedings without page numbers, a
year that differs between preprint and proceedings) goes into `review/settled.json` as
`{"key": {"preprint": "reason"}}`, with the topics `preprint`, `pages`, `year` and
`not found`, and is then listed as settled instead of being raised on every run.

In `check_format.py`, FAIL means broken or against a published IEEE/ACM convention or a
limit you passed; WARN means common practice. Whether a WARN is a rule violation depends
on the call, as above.

**Whether the content is right is decided by reading, not by a script.** Four audits in
`references/audit.md` cover it, and an agent does all four itself:

0. **Numbers.** Each value traces to the ledger, can arise from the protocol as
   described, and has the same value everywhere.
1. **Results.** Each sentence that compares or quantifies agrees with the table it is
   about.
2. **Figures.** Each figure is legible as printed, complete, and shows what the text says.
3. **Citations.** Each source supports the sentence that cites it.

Wording is read against the checklist at the end of `expression.md`. A readiness report
without the four audit tables is incomplete. What remains beyond them is what only the
authors can know: whether the data themselves are right.

`check_references.py` and `cite_contexts.py --online` send reference titles, and any DOI or
arXiv identifier in the entry, to Crossref, Semantic Scholar and arXiv, and to OpenAlex
when Semantic Scholar does not answer. Nothing else is sent.

## Honesty rules for the agent

- Verify before asserting. If you cannot open the source, say "unverified", not a number.
- When you change the author's text, keep a changelog of what changed and why. The
  author needs to know which words are theirs.
- Report what you did not check as clearly as what you did.
- A passing automated check is evidence about one property, not a verdict on the paper.

## Further reading

Public sources on the same material are listed in `references/sources.md`.
