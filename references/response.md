# Revision and response to reviewers

The sequence, with the section that describes each step:

1. **Decide** whether this is a rebuttal or a revision ("Rebuttal or revision?").
2. **Set aside** the reports handed over with the submitted version: move them to
   `review/submitted/` before any check writes new ones.
3. **Read** every review and list the concerns. Do not draft replies yet.
4. **Check** each concern against the paper and the data ("Planning before anything is
   changed"), and classify it. The table of that section, with its Checked and Blocked
   columns, is the deliverable; the shorter table below is its skeleton.
5. **Revise**, in the order given under "Order of work".
6. **Audit and rebuild** ("After the changes").
7. **Respond**, writing from the table ("The response document", "Tone").
8. **Check** the paper and the response against each other ("Checking before you
   resubmit").

## Build a concern table first

Before writing anything, extract every concern into a table. Reviewers often raise the
same issue in different words; a table merges those and exposes the ones you would
otherwise skip.

| # | Reviewer | Concern (their words, condensed) | Class | Action | Where |
|---|---|---|---|---|---|
| 1 | R1, R3 | variance not reported | must fix | added std dev to Table II | §IV-A, Tab. II |
| 2 | R2 | related work thin on X | should fix | added 4 papers, new paragraph | §II-B |
| 3 | R1 | "why not compare with Y?" | disagree | Y needs labelled data we do not have; now stated | §VI-C |

Classes: **must fix** (correctness, rule violation), **should fix** (improves the paper),
**disagree** (you will argue), **cannot fix now** (the remedy is a new experiment), and
**blocked on the author** (the reviewer is right and only the author has the missing
fact). A row may be part one class and part another: write "should fix; definition
blocked" and split the action the same way.

A comment that only confirms or praises is recorded with the class "none needed" and no
action. Every other row needs an Action and a Where. The one exception is a row blocked on the author
with nothing yet to change: it carries the question instead, and gets its Where when the
answer arrives. A row with none of these is a concern you are ignoring, and reviewers
notice.

## The response document

For each concern:

1. **Quote** the concern.
2. **Say what you did**, in one sentence.
3. **Point to where** — section, table, figure, line.
4. **Quote the new text** if it is short.

Make it mechanically checkable. A reviewer should be able to verify each item in under a
minute without hunting.

> **R1.2** — *"The paper does not report variance across runs."*
>
> We now report the standard deviation across the three seeds for every configuration
> (Table II) and state in §IV-A that the 0.5-point gap between A and B is smaller than
> the variance of either, so these runs do not separate them.

## Disagreeing

You may disagree. Support it with reasons and evidence, not with assertion.

> **R1.4** — *"The authors should compare with Y."*
>
> Y requires per-token supervision, which our dataset does not provide; applying it
> would mean changing the task definition. We have added this to the limitations (§VI-C)
> and compare instead with Z, which operates under the same supervision.

Three rules:

- Address the concern behind the comment, not just its wording. "Add experiment Y" often
  means "I do not believe the claim" — strengthening the evidence may satisfy it better
  than running Y.
- Concede what you cannot defend. Fighting every point costs you the points you could
  have won.
- Never be rude, however the review was written. The response is read by the editor too.

## When the review is wrong

It happens: a reviewer points at a mistake that is not there. Usually it means the text
allowed the misreading.

Fix the text anyway. "We have clarified this in §III-A" is a better response than "the
reviewer is mistaken", and it prevents the next reader making the same mistake.

Reserve a flat correction for cases where the reviewer's claim is factually wrong and
the text was unambiguous — then state the fact, cite the line, and move on in two
sentences.

## Multi-round review

Where a venue runs several rounds with several reviewers, two constraints are
usually explicit:

- The final draft must address concerns from **all** reviewers, not the convenient ones.
- You must **explain how** each concern was addressed. The explanation is read
  alongside the paper.

The concern table is the deliverable for this. Keep it from the first round; it becomes
the response document.

## Checking before you resubmit

- [ ] Every concern in the table has an Action and a Where, or is blocked with its question listed.
- [ ] Every Where actually contains the change.
- [ ] Changes did not break something else — rebuild, re-check numbers, re-check the
      page limit.
- [ ] The response quotes the paper accurately (`scripts/check_quotes.py`).
- [ ] Cross-references and citations still resolve.
- [ ] A reader of only the response can tell what changed.

## Planning before anything is changed

The table is useful before the revision exists. At that stage add two columns and keep
Action in the future tense:

| # | Reviewer | Concern | Checked against the paper | Class | Planned action | Where | Blocked on |
|---|---|---|---|---|---|---|---|

**Check every concern against the paper before classifying it.** "Do not argue yet" means
do not draft replies; it does not mean taking each comment on trust. Open the section the
reviewer names. Where the comment is about numbers, format or references, the scripts
settle it: for "I do not see how this value arises", do the protocol arithmetic of the
numbers audit in `audit.md` by hand; for format, `check_format.py`
for unresolved references. Record what you found in the Checked column.

**Blocked on** names what you need before the action is possible: the logs, a new run, a
decision by the author. Never fill a blocked cell with a plausible value. Write
"unverified" and ask.

### How the classes relate to the three kinds of finding

| Class here | Kind of finding |
|---|---|
| must fix | rule violation or inaccuracy |
| should fix | weakness the reviewer is right about |
| disagree | the reviewer's request or reading is not accepted |
| cannot fix now | a real weakness whose remedy is a new experiment |
| blocked on the author | the reviewer is right, and only the author has the missing fact |

When you cannot tell whether the missing data exist, class the row "blocked on the
author", ask, and narrow the claim meanwhile.

### "Cannot fix now"

Two different cases, handled differently:

- **The data or the fact exist but you do not have them** (per-run logs, the original
  split, what an "episode" was). Class the row **blocked on the author**. Make the part of
  the change you can make, write the reply up to the missing fact, and mark the rest
  `[AUTHOR TO COMPLETE: what is missing]`. Collect the questions in one list. A response
  with such a mark in it is a draft and must not be sent; say so at its head. A blocked
  row with nothing to change yet has no Where until the answer arrives.
- **A new experiment would be needed** and there is no time. The action is to narrow the
  claim to what was shown, state the missing experiment as a limitation, and say so
  plainly in the response. "We did not compare with Y because …; we now state this in
  the limitations and no longer claim …" The reason given must be the true one.

A row that narrows a claim has a Where: the sentence that was narrowed or the limitation
that was added.

### A comment about something that is not in the paper

A reviewer sometimes criticises a proof, experiment or claim the paper does not contain,
most likely through confusion with another submission. Class: disagree. Action: none in
the paper. Do not add text to give the comment something to refer to; that would insert
a claim you cannot support. Where: the section the reviewer named, cited in the reply.

> The paper contains no convergence proof and makes no convergence claim; Section III
> describes the method only. If the comment refers to a specific statement, we would be
> glad to address it.

### A comment that is partly right

Separate the conclusion from the premise. If the conclusion holds ("the generalization
claim is unsupported") and the premise is a guess ("all workloads were used for
training"), accept the conclusion, fix the claim, and state the fact the reviewer had to
guess. The guess shows the paper left it out.

### Several reviewers, one concern

Merge them into one row and answer once. In the response document, write the answer
under the first reviewer who raised it and refer to it from the others ("see R1.3").
When reviewers ask for different strengths of the same thing — one demands a comparison,
another accepts an explanation — say which you did, and why, to both.

Keep related but distinct concerns in separate rows. "Compare with Y" is about evidence;
"the contribution relative to Y is unclear" is about the text. One experiment does not
answer the second.

### What the reviewers did not raise

Checking their comments usually turns up more. Fix these in the same revision, and list
them at the end of the response under "Additional changes", briefly. An error you found
and corrected yourself counts for you.

### When no new experiment is possible

Before settling for a limitation, look again at the data you already have. A reanalysis
often answers part of the request: per-run values in place of a mean, a break-even
calculation that makes a cost tangible, a second view of the same logs. That is the
substance to pair with a narrowed claim. State any assumption the reanalysis rests on,
in the paper and in the reply.

### Reviewers who ask for opposite things

One wants a figure removed and another builds an argument on it. Decide by what the paper
needs, keep the evidence that cuts against you, and tell both reviewers what you did and
why. Do not satisfy each in the reply while the paper satisfies only one.

### After the changes

- Redo the audits in `audit.md` for everything that changed, and rerun the checks. Extend
  the ledger and the audit tables with rows for the new and changed text; unchanged rows
  are carried over and marked as such. The ledger format and the precision rule are in
  `workflow.md`, stage 1. The online lookup need not be rerun if the bibliography is
  unchanged.
- Quote revised text in the response exactly as it now appears in the PDF, and use the
  new numbering of sections, figures and tables, noting where a number changed. Write the
  reviewer's words in italics and the paper's text upright, both in double quotation
  marks; then `python3 scripts/check_quotes.py review/RESPONSE.md paper.pdf` reports every
  quoted passage that is not in the PDF. Run it last, after the final build: text quoted
  early is often revised again.
- Provide a marked copy if the venue asks for one. `latexdiff --flatten old/main.tex
  new/main.tex` follows `\input`; where it is not installed, colour the changed text or
  rely on the changelog, which you keep in any case.
- Marks for the author go into the source as comments, so the PDF stays clean, and into
  the response as visible `[AUTHOR TO COMPLETE]` passages. Where the missing fact matters
  to a reader, the paper says once, in the setup, what is not recorded; it does not
  repeat this at every use.
- An illustrative figure you assume for a what-if ("with a miss penalty of 1 ms") is
  allowed when the sentence calls it an assumption. It is never presented as measured.
- A changed title, a dropped measure or a new framing sentence is the author's decision:
  make the change you judge right, and list it for confirmation.
- When a reviewer names specific works, read those and their closest neighbours, and say
  that this is the extent of the new search.

### Order of work

1. Anything that changes the numbers (logs, recomputed tables), because later sentences
   depend on them.
2. Decisions that need the author (run the missing baseline or explain its absence).
3. Text that reports results: results section, abstract, conclusion.
4. Structure and related work.
5. Format, anonymity and length.
6. The response document, written from the table.

Additions requested by reviewers compete with the page limit. Decide what is cut to make
room before writing, not after. If the review is anonymous, the response and the revised
paper stay anonymous too.

## Rebuttal or revision?

Identify which one you are writing before anything else.

| | Conference rebuttal | Journal revision |
|---|---|---|
| Length | short, usually limited | as long as the comments need |
| What it may do | clarify misunderstandings, correct factual errors, defend key choices | change the manuscript and answer every comment point by point |
| New results | normally not allowed; do not present promised changes as done | expected where asked for |
| Who reads it | the same reviewers, then the committee, whose decision need not follow the scores | normally the same referees, over one or more rounds |

A workshop or a venue that names no process is treated as a revision: change the paper
and answer point by point, briefly.

A conference paper goes through a desk check, two to four reviews, sometimes a rebuttal, a
committee discussion and a camera-ready version. A journal paper goes through editorial
triage, a review lasting months, a decision of minor or major revision, further rounds, and
proofs. "Minor" or "major" matters less than doing the work asked for.

## Tone

- Open by thanking the editor and the reviewers. Thank the reviewer for a comment even
  when you go on to refute it.
- Frame the exchange as joint work on the paper: "Following the referee's comment, we
  added a note in Section Y."
- Reviewers are busy volunteers and forget details. Where it helps, restate the context,
  a definition or the page limit you were working under.
- Keep the points numbered and short. Be firm where you are right, and never sharp.

## Do not write your own rejection

Some sentences hand the reviewer a reason to reject: "we did not check", "this is hard to
improve", "we added a note explaining why strengthening the result is not easy".

When a reviewer says the contribution is too simple, or asks for stronger results, take
the request at face value. Add substance: a strengthened result, a further application,
another experiment. If the full request is out of reach, state the concrete partial
improvement you did achieve. Present a short argument as concise and show its non-trivial
consequences. Acknowledge the concern without agreeing that the work is weak.

This sits beside the rule under "Cannot fix now", and both hold. Where the paper claimed
more than it showed, narrow the claim; that is a correction and is owed. But a response
made only of limitations reads as a report of failure. Pair every narrowed claim with
something gained.

## Replies to common comments

| Comment | Reply that works |
|---|---|
| "The presentation is unclear" / "I stopped reading at Section 3" | Do not defend the text. List the changes: notation introduced up front, a glossary table, examples moved forward, pointers from the introduction. |
| "The authors should cite these works" | Read them. If relevant, cite them and say how they relate. If not, say they study a different model and add one sentence stating the difference. |
| "The proof omits steps" | Expand the steps, add a roadmap, and name the lemmas each step uses. |
| "The English needs work" | Have the text proofread and say so. A proofreader is acknowledged, not made an author. |
| "There are no experiments" (theory paper) | The proofs cover every admissible instance, which no finite set of simulations can. Add a section of illustrative examples. |
| A comment resting on a false premise | Reply briefly, citing a textbook result or a lemma with page and line. |
| New objections in round two that were absent in round one | Answer them, or ask the editor for another expert opinion. |

If a referee stays unreasonable, write to the editor with the evidence and ask for an
additional referee. Report a suspected conflict of interest the same way. If the editor
stands by the report, withdraw and submit elsewhere. Rejection is normal: revise with the
useful comments and send the paper to the next suitable venue promptly.
