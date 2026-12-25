# research-paper-pipeline

An agent skill for writing, reviewing, verifying and revising a research paper — the
whole path, not one stage of it.

It is written for [Claude Code](https://code.claude.com/docs/en/overview) and any
agent that loads [Agent Skills](https://code.claude.com/docs/en/skills), but the
reference files are plain Markdown and the scripts are plain Python, so both are usable
on their own.

## Why

Most writing advice stops at the sentence. Most paper failures do not happen there:

| Failure | Found by | Cost to fix late |
|---|---|---|
| Submission rules broken | a clerk, in 30 seconds | total — desk reject |
| A claim the evidence does not support | a careful reviewer | high — may need new experiments |
| An argument the reader cannot follow | any reviewer | medium — restructure |
| Unclear or wordy sentences | a copy editor | low |

This skill works in that order, and makes as much of it mechanical as possible.

## Optional review of AI writing impressions

Ask the skill: "Review whether this paper sounds AI-generated. Revise and repeat
until all readers score 3." The host agent needs independent sessions for at least
three AI readers. Each round uses new sessions. A single 2 keeps the review open.
See [the protocol](references/prose-review.md#ai-writing-impressions) and the
result in `review/IMPRESSIONS.md`. This measures reader impressions only.
The Python checks do not launch AI readers.

## Project tools

See [project workflow](references/project.md) for pre-experiment design and
novelty checks, a six-role specialist panel, Japanese prose, Word input and
resuming work from a source-linked ledger.

```bash
python scripts/check_all.py draft.docx --out review/word
python scripts/research_state.py main.tex --bib refs.bib --out review
python scripts/panel.py snapshot.txt --out review > reader-form.json
python -m unittest discover -s tests -v
```

The first command checks extracted main-body prose only. The second seeds a
ledger and returns 3 while evidence is missing. The third prepares a form for
host-managed sessions. See the project workflow for validation and recording.

Read `summary.json` after each completed batch. Exit priority is 2 (execution
error), 3 (incomplete), 1 (hard finding), 0 (no blocking finding). Review warnings,
skipped checks and REVIEW_REQUIRED even on zero. Online mode sends titles to
Crossref, Semantic Scholar and arXiv and supplied DOIs to Crossref. Run only on authorized data.

## Install

```bash
git clone https://github.com/shiyow5/research-paper-pipeline
```

**Claude Code — personal**

```bash
git clone https://github.com/shiyow5/research-paper-pipeline ~/.claude/skills/research-paper-pipeline
```

**Claude Code — one project**

```bash
mkdir -p .claude/skills
cp -r research-paper-pipeline .claude/skills/research-paper-pipeline
```

The skill loads when you ask about drafting, reviewing, checking or submitting a paper.
You can also invoke it by name.

**Without an agent** — read `references/` and run `scripts/` directly.

## What is in it

```
SKILL.md                     routing, the working loop, honesty rules
references/
  structure.md               what a paper must answer; section by section; paragraphs
  literature.md              survey in five steps; grouping; finding the gap; citation hygiene
  expression.md              five recurring problems; vocabulary; wording to question
  evidence.md                facts vs interpretation; calibrated certainty; statistical traps
  technical.md               the five C's; definitions, notation, proofs
  formatting.md              IEEE and ACM; figures, tables, citations, equations
  review.md                  how review works; a three-pass protocol; self-review
  response.md                the concern table; writing a response; disagreeing well
  submission.md              the final gate, item by item; venue choice; integrity
  audit.md                   the four audits done by reading: numbers, results, figures, citations
  prose-review.md            fresh readers quote generic passages until none are left
  workflow.md                from results to a submitted paper, stage by stage
  sources.md                 where this comes from, and where to read more
scripts/
  check_format.py            template, floats, labels, citations, page limits, anonymity
  check_figures.py           type size and image resolution, measured on the compiled PDF
  check_citations.py         duplicate keys, duplicate works, preprints, missing fields
  check_references.py        online: does each reference exist, under the cited year?
  check_quotes.py            is each passage a response quotes from the paper in the PDF?
  render_figures.py          every figure and table as an image, with the sentences about it
  cite_contexts.py           each citing sentence beside its source's abstract and link
  check_all.py               runs the rule checks and prepares the audit material
  new_paper.py               skeleton of a new IEEE or ACM paper
  verify_build.sh            clean-directory LaTeX build
  texsrc.py                  shared loader: follows \input, keeps file:line
examples/seeded-draft/       a short draft with 26 planted defects, and the list of them
tests/                       script tests, run against that draft
```

## The scripts

The scripts check the rules and the build, and prepare material for reading. Python
standard library only, plus PyMuPDF to read a PDF; `verify_build.sh` needs `latexmk`.
All follow `\input`, `\include` and `\subfile` and report `file:line`.

```bash
python3 scripts/check_all.py paper.tex --pdf paper.pdf --bib refs.bib --out review/ \
        --max-pages 8 --paper letter --anonymous --online
bash    scripts/verify_build.sh paper.tex figures IEEEtran.cls refs.bib
```

Page limits, paper size and anonymity come from the call for papers, so you pass them
in; without them the script reports the numbers as INFO and does not judge them.
`--online` looks each reference up in Crossref, Semantic Scholar and arXiv; the first
run is slow because the services are paced, and later runs use the cache.

### Content is checked by reading

No script decides whether the paper is right. That is done in four audits, described in
[`references/audit.md`](references/audit.md), which an agent carries out itself:

| Audit | Question | Material |
|---|---|---|
| Numbers | Can each value be what the paper says it is? | the evidence ledger; the protocol arithmetic |
| Results | Does each sentence about the results match the table? | tables as images |
| Figures | Is each figure legible as printed, and does it show what the text says? | figures at print size and enlarged |
| Citations | Does each source support the sentence that cites it? | citing sentences beside abstracts |

The numbers audit includes a test reviewers run with a calculator. If evaluation used 10
trials per run and 3 runs, every per-run rate is a multiple of 10, so every mean is a
multiple of 10/3: 90.0, 93.3, 96.7, 100.0. A table reporting 99.3% is then impossible:
either the description of the protocol is wrong or the number is.

Try the checks and the audits on the deliberately broken draft in
`examples/seeded-draft/`, whose 26 planted defects are listed in its `DEFECTS.md`.
`python3 -m unittest discover -s tests` runs the script tests.

## A principle the skill keeps returning to

Three kinds of finding, which get conflated and should not be:

- **Rule violation** — breaks a stated requirement. Must be fixed.
- **Inaccuracy** — false, or contradicted by the paper's own data. Must be fixed.
- **Weakness** — the work is thin somewhere. The author may choose to ship it.

Authors can reasonably submit with weaknesses. They cannot reasonably submit
inaccuracies. A review that does not say which is which is not finished.

## Scope

Written around computer science conference and journal papers, IEEE and ACM formats, and
LaTeX. The structure, evidence and review material is field-independent; the formatting
material is not.

It will not tell you whether a reference exists, whether a result is interesting, or
whether your advisor will agree. Where this skill and your advisor disagree, follow your
advisor.

## Contributing

Issues and pull requests welcome. Useful additions: more venue templates, checks for
other build systems, grouping heuristics for literature review.

Keep the rule that made it worth writing: **nothing asserted that cannot be verified
from a source you can open.**

## License

MIT — see [LICENSE](LICENSE).

Further reading: [`references/sources.md`](references/sources.md).
