# From results to a submitted paper

The whole path as one procedure, for an agent working on its own. Each stage has an
entry condition, a product and an exit test. Do not start a stage whose entry condition
is not met; stop and say what is missing.

## 0. Gate

1. **Are the results real?** Find out where the data came from. If the material says they
   are simulated, placeholders or partial, the paper must say so in the same terms, and
   the readiness report puts it first. Do not present such data as measurements.
2. **Collect the inputs**: the call for papers, the official template, the results
   (logs, tables, scripts), any existing text, the bibliography.
3. **Ask the author only for what cannot be found**: the target venue, the author list,
   which results are final, and any claim they intend that the data do not yet show.

Exit: the call and the results are in hand, and their origin is known.

`project.md` describes optional tools: design and novelty review, and a state file for
work that spans sessions. A single run of this workflow does not need them; the files
listed in stage 7 are the record.

## 1. Evidence ledger

Before any prose, write down what the data support.

| # | Result | Value | Source (file, line or command) | Conditions | Reproduced now? |
|---|---|---|---|---|---|

Recompute every value from the logs or rerun the script that produced it. A value that
cannot be traced is not in the ledger and does not enter the paper. **Never estimate,
round towards a nicer number, or fill a gap with a plausible value.** If the data are
missing, the paper waits.

Three additions to the ledger:

- **Stated, not recomputed.** Settings the author reports (layer sizes, learning rate,
  seeds, hardware) cannot be recomputed. Give them rows marked "stated by the author", and
  copy them exactly: an ambiguous phrase stays as written and goes on the question list.
  In the paper, state such a caveat once, where the setup is described, not at every use.
- **Cross-checks between files.** Where two logs describe the same run, compare them. A
  mismatch is recorded and reported, not averaged away.
- **Precision.** Compute from unrounded values and round once, to the same number of
  decimals throughout. When a difference of two rounded cells disagrees with the rounded
  difference, state the range or the unrounded figure. Values equal at the printed
  precision are a tie: mark both, and say "the same", not "higher".

Exit: every number the paper will state has a row.

## 2. Plan

- Paper type and research question (`structure.md`, "Before the outline").
- The claim–evidence table (`structure.md`, "Writing the contribution statement"), built
  from the ledger. Contributions are the rows with evidence.
- The gap, from the grouped literature (`literature.md`; pattern in `structure.md`).
  Search before claiming one: record each query, where it was run and what it returned,
  and follow the citations of the two or three closest papers in both directions. Where
  one index is thin or refuses requests, use another route: the venue's own proceedings,
  a scholarly search engine, the reference lists of the closest papers. References you add
  beyond the author's are verified and listed for the author. With no means of searching, use only the references in hand, verify that they exist
  (`scripts/check_references.py`), and do not write "no prior work" or "the first".
- The outline with a page budget, and the list of figures and tables with what each must
  show.

Exit: the claim can be stated in one sentence, with the evidence for it named.

## 3. Scaffold

`scripts/new_paper.py --class ieee|acm --out DIR` creates the main file, one file per
section and an empty `refs.bib`; add `--short` for a paper of a few pages. Keep each
float in its own file as a complete environment (`\begin{table}` to `\end{table}`);
`\input` of bare rows inside a `tabular` does not compile. Put the venue's class file beside the main file.
Generate figures at their printed width (`formatting.md`), from the same data as the
ledger.

## 4. Draft

Order: floats, Method, Results, Related Work, Introduction and Discussion, Conclusion,
Abstract, Title. For each section, the contents are listed in `structure.md`; the
sentences follow `expression.md` and `evidence.md`; mathematics follows `technical.md`.

With few runs, report the mean, the spread and how the runs overlap, and do not use
"significant" without a test. You may add an analysis the author did not ask for when it
uses only their data: a test suited to the design, a derived quantity that makes a cost
tangible. Record it in the ledger, state its assumptions in the paper, and list it for the
author to confirm.

Every sentence in the method and setup needs a source in the author's material, just as
every number does. Go through them one by one; a statement you inferred ("lookups are
unchanged") is either confirmed from the material or removed.

Write each declaration the call requires (funding, ethics, conflicts, anything else it
names) in the call's wording. Statements only the authors can make are drafted, marked,
and listed as questions.

With two floats competing for a short paper, keep the one that carries the headline
result; keep the second only if a sentence cannot carry what it shows.

Each section is done when: every paragraph has one point and states it first; every
number comes from the ledger; every claim has its evidence in the same paragraph or a
reference to it; every figure and table is referred to.

## 5. Build and check

```bash
latexmk -pdf main.tex                         # in the paper directory: produces main.pdf
bash    scripts/verify_build.sh main.tex sections figures IEEEtran.cls refs.bib   # clean-directory test
python3 scripts/check_all.py main.tex --pdf main.pdf --bib refs.bib --out review/ \
        --max-pages N --paper letter [--anonymous] [--online]
```

The first command makes the PDF the checks read. The second proves the paper builds from
only the files named, in a temporary directory, and leaves nothing behind. If the venue
wants sources, check whether it expects the `.bbl`, and ship the `.bst` the build used.

`--online` keeps its lookups in `review/lookup-cache.json`, so later runs are fast.

Then:

1. The four audits in `audit.md`: numbers, results, figures, citations. Read the wording
   against the checklist in `expression.md`.
2. Read the whole compiled PDF once, start to finish.
3. The three-pass review in `review.md`. An agent cannot put the draft away for a week or
   ask a colleague; the substitute is a reader with no memory of the drafting: start a
   fresh session or a separate agent, give it only the PDF and the call, and ask it to
   state the paper's main claim and list its objections. Where it misreads, the text is
   at fault.
4. Check each sentence for scope: "each policy was trained" is false if two of the three
   are fixed heuristics.
5. Check the PDF's metadata and fonts (`pdfinfo`, `pdffonts`) where the venue cares.

6. The prose review in `prose-review.md`, once the content is settled: fresh readers
   quote the generic passages, you replace them with specifics, and new readers check.

Classify every finding as rule violation, inaccuracy or weakness. A script hit you have
judged to be a false alarm goes in a "false alarms" table with the reason, so that the
next reader does not judge it again.

## 6. Revise

Fix in this order: rule violations, inaccuracies, the argument, then sentences. After each
round rebuild and rerun stage 5: a fix can break something else, and the page count moves.

After the last edit, rerun the ledger computation and the audits on the final text.

Stop when there are no rule violations and no inaccuracies, the audits are complete, and
the remaining weaknesses are listed with their cost. The test is your classified list,
alongside `summary.json`. Resolve execution errors (2) and incomplete checks (3)
before interpreting hard findings (1). A zero can include warnings, skipped
checks and comparisons needing review. If a round does not reduce the
count, or three rounds have passed, stop and report what is blocking: usually missing
data or a decision that belongs to the author.

For a requested multi-agent mock review, use the six roles in `project.md`
before final prose work. Resolve the meta-review and rerun affected checks.

When requested, run "AI writing impressions" in `prose-review.md` on the settled
draft before handover. Its rounds are separate from the three revision rounds above.
Include `review/IMPRESSIONS.md` in the handover and flag any incomplete review.
Any later prose edit invalidates the result.

## 7. Hand over

Give the author, in `review/`:

| File | Contents |
|---|---|
| `PLAN.md` | paper type, question, claim–evidence table, outline, search log |
| `READINESS.md` | rules, inaccuracies, weaknesses; false alarms; what was not checked |
| `LEDGER.md` | the evidence ledger |
| `AUDITS.md` | the four audit tables, and what the fresh readers said |
| `QUESTIONS.md` | every question for the author, with the assumption made meanwhile |
| `CHANGELOG.md` | changes to text the author wrote, if any |

Also say which claims the author asked for that the paper does not make, and why. If the
data are simulated or their origin is unconfirmed, the hand-over says so first and is
"waiting on the author", never "ready to submit". Bibliography fields no index could
confirm (pages, venue) are listed with the questions. **Do not submit.** Submission, the author list,
the declarations and the choice of venue are the authors' acts.

## 8. After the reviews

`response.md`: identify rebuttal or revision, build the concern table, check each concern
against the paper, revise through stages 5 and 6 again, and write the response from the
table.

## What stays with the author

- Whether the data are right, and running any new experiment.
- Authorship, conflicts of interest, ethics approval, permissions.
- Every statement of intent: what the work is for, what will be done next.
- The decision to submit, and where.

An agent that reaches one of these stops and asks. When nobody can be asked, it does not
guess: it writes the neutral version, records the question and the assumption in
`QUESTIONS.md`, and marks the hand-over as waiting on the answers.
