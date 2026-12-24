# Reviewing a paper

Applies both to reviewing someone else's draft and to reviewing your own. Your own is
harder, because you already know what you meant.

## How review works

| Step | Who | What they check |
|---|---|---|
| 1 Screening | editorial office, editor or chair | format, required information, scope — **a paper can be rejected here, before review** |
| 2 Handling | editor, area or track chair | assigns reviewers, manages the process |
| 3 Review | reviewers | novelty, technical quality, clarity, significance |
| 4 Decision | editor or programme committee | weighs reports and recommendations |

Reviewers are usually experts in the specific field; editors and chairs have broad
knowledge but may not be specialists in your topic, and generally give significant
weight to the reviewers' recommendations.

**Single-anonymous**: reviewers hidden, authors visible. **Double-anonymous**: both
hidden — do not reveal your identity anywhere in the paper, including acknowledgements,
repository links and PDF metadata.

Decisions are accept, revise, or reject. A revision request is not an acceptance.

## Review protocol

Three passes. Do not mix them — looking for typos while assessing the argument means
doing neither well.

### Pass 1: the argument (no notes on wording)
- What problem does the paper claim to solve?
- What does it claim to contribute? Can you find that claim, or are you inferring it?
- Does the conclusion follow from the results?
- Is the related work grouped and does it end in a gap?
- Does each section do its job, and does each paragraph follow from the last?

### Pass 2: the evidence
- For each important claim: what evidence, and is it the right kind?
- Does the measurement capture the construct the paper names? (Reporting success rate
  while claiming to compare "planning ability" does not.)
- Are baselines, conditions, datasets and hardware stated and fair?
- Is variance reported? Is a claimed difference larger than the variance?
- **Recompute what you can.** Averages, percentages, speedups, ratios. Check that each
  reported value is reachable from the stated protocol.
- Are limitations stated, and do they cover the real ones?

### Pass 3: expression and format
- Sentences, per `expression.md`.
- Figures, tables, citations, template, per `formatting.md`.
- Every float referenced; every citation supporting its exact claim.

## Classify every finding

| Class | Definition | Author's choice? |
|---|---|---|
| **Rule violation** | breaks a stated submission requirement | No — must fix |
| **Inaccuracy** | asserts something false, or contradicted by the paper's own data | No — must fix |
| **Weakness** | the work is thin somewhere | Yes — may ship |

An unresolved "??", a placeholder figure or a reference to a table that is not there
counts as an inaccuracy. A formatting convention counts as a rule violation only where
the call requires it.

The distinction matters most when you are reviewing your own draft and deciding what to
spend your remaining time on. An author can defensibly submit with a thin related-work
section. An author cannot defensibly submit a sentence their own table disproves.

## Writing a useful review

| Vague | Useful |
|---|---|
| "The experiments are weak." | "Test a second workload to show whether the result applies more widely." |
| "The writing is unclear." | "Section III-B defines *latency* two ways; which is used in Table II?" |

Be specific, fair and constructive. Say what would change your assessment. Keep reviews
confidential. Decline a review when the authors are friends or colleagues, or when you
have a competing unpublished paper; tell the editor why.

Review is noisy. Scores vary between reviewers, expertise does not always match the
paper, new ideas meet conservatism, and a committee's decision need not follow the scores.
Write for that process: a paper has to survive a reader who is rushed and half outside
the area.

Separate what the authors must do from what you would like them to do, and say which is
which. A reviewer who lists ten items without ranking them is not helping.

## Reviewing your own draft

The failure mode is reading what you meant instead of what you wrote. Countermeasures:

- **Leave it.** A week away from the text is the usual advice; take at least a day when
  the deadline allows no more.
- **Read it in a different form** — printed, or the compiled PDF rather than the source.
- **Read the paper backwards**, last section first, for the argument check.
- **Ask someone to tell you your main point.** If they get it wrong, the paper is wrong,
  not the reader.
- **Check the parts you are proudest of.** They get the least scrutiny.

### Self-review checklist

- [ ] Can a stranger state my contribution after reading only the abstract and intro?
- [ ] Is every number traceable to a log, table or source I can open right now?
- [ ] Does every claim's strength match its evidence?
- [ ] Is each figure and table referenced, and does each earn its space?
- [ ] Does every citation support the exact sentence it is attached to?
- [ ] Have I stated the limitations a reviewer would otherwise find?
- [ ] Does the paper build clean, in a clean directory?
- [ ] Does it satisfy every submission rule, checked one by one against the call?

## Common problems in a draft

- A broad problem with no clear research question
- A contribution readers cannot identify
- Claims without enough evidence
- A list of papers with no comparison or analysis
- Figures or explanations that are hard to follow
- Missing citations or incorrect formatting

**Fix the main argument before polishing sentences.** Time spent on wording in a paper
whose argument is broken is time wasted twice — once writing it, once deleting it.
