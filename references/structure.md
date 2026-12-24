# Structure

## What a paper has to answer

Four questions, in this order. If a reader cannot find all four, the paper is not done.

| | Question | Where it lives |
|---|---|---|
| 1 | What is the problem, and why does it matter? | Introduction |
| 2 | What did you do? | Method |
| 3 | What did you find? | Results |
| 4 | What does it mean, and where does it stop? | Discussion, Conclusion |

IMRaD (Introduction, Method, Results, and Discussion) is the skeleton. Related Work
sits between 1 and 2; Conclusion closes 4.

## A generic outline

Title · Abstract · Introduction · Related Work · Method · Evaluation · Results ·
Discussion · Conclusion · Future Work · References

This is a starting point, not a law. Section names and order vary by field and venue;
some papers merge Results into Evaluation, or Future Work into Conclusion. What does
not vary is that each of the four questions is answered somewhere a reader can find it.

**Check your target venue's recent papers before deciding.** Two or three papers from
the last year tell you more about the expected shape than any general advice.

## Section by section

### Title
Short, informative, and specific about the contribution. Avoid abbreviations: a reader
searching a database may not know yours. Think about what makes the paper findable —
the keywords should complement the title rather than repeat it.

### Abstract
Four to six sentences, in this order:

1. **Motivation** — what problem, why it matters
2. **Approach** — what you did, in one sentence
3. **Results** — the actual numbers, not "promising results"
4. **Contribution** — what the reader can now do that they could not before

Write it last. An abstract written first describes the paper you intended, not the one
you have.

### Introduction
Narrows from the field to your specific question. By the end the reader knows the
problem, why existing work does not solve it, what you did, and what you found.

Two things reviewers look for and often cannot find:

- **An explicit contribution statement.** "The contributions of this paper are: (i) …
  (ii) … (iii) …". Reviewers look here first. If it is not there, they infer your
  contribution, and they may infer something weaker than you meant.
- **A roadmap paragraph.** "Section II reviews … Section III describes …". One short
  paragraph; conventional in most venues.

### Related Work
Not a list of summaries. Group the studies, then say what is missing. Three grouping
schemes (see `literature.md`): thematic, methodological, chronological.

The section ends in a gap, and the gap is what your paper fills. If the last paragraph
does not state the gap, the section is doing nothing.

A thin Related Work undermines a novelty claim. If you write "comparisons of this kind
are limited", a reviewer will count your citations and ask "limited compared to what?"

### Method
Enough detail to reproduce. State what was held constant and what varied — and be
honest when "identical conditions" is not literally true. Naming what differed, and why,
is stronger than a claim of uniformity that a reader can disprove from your own table.

### Results
Report, do not interpret. Numbers, measures, conditions, variation. Interpretation
belongs in Discussion. A results section that argues is a results section a reviewer
distrusts.

Every figure and table must be referenced in the text. One that is not referenced
should be removed.

### Discussion
What the results mean, how they compare with prior work, and where they stop holding.
Include limitations — explicitly, as their own subsection if the venue allows. A paper
that names its own limits is harder to attack than one that pretends it has none.

### Conclusion
The take-home message, as strongly as the evidence warrants and no more. Then the open
directions.

## Paragraphs

**One paragraph, one step in the argument.** For each paragraph, state its point in five
words. If you cannot, the paragraph is doing two jobs or none — split it or cut it, even
if it took you an afternoon to write.

**Topic sentence first.** A reader who stops after the first sentence should still get
the point. Burying the conclusion at the end of the paragraph makes readers work for it,
and busy readers do not.

Rearrange paragraphs until each one follows from the one before it. If two adjacent
paragraphs could swap without anyone noticing, the section has no argument.

## Organizing the files

For anything longer than a few pages:

- One `.tex` file per major section, pulled in with `\input{}`. Avoids merge conflicts
  and lets you work on one section without scrolling past the others.
- One file per figure or table, in a `figures/` directory. Lets you tune a float without
  copying a block around.
- Label sections, figures, tables and equations, and reference them. An unused label is
  dead weight; a float with no reference should not be in the paper.

## Writing order

The order that is easiest to write is not the order the paper is read:

```
Method ──► Results ──► Related Work ──► Introduction ──► Discussion ──► Conclusion ──► Abstract ──► Title
```

Method and Results are the parts you already know. Everything else is easier once they
exist, because you then know what the paper actually claims.

## Restructuring a draft that already exists

Do not start from the outline. Start from what the draft currently says.

1. **Settle the facts first.** Run `scripts/check_format.py` (with the venue's limits) and
   do the numbers audit in `audit.md`. A structure built around a claim the table contradicts, or
   around twice the allowed length, has to be rebuilt.
2. **Reverse-outline.** Write one line per existing paragraph: its point, in five words.
3. **Sort each line** under one of the four questions (problem, what you did, what you
   found, what it means). Lines that fit nowhere are cut candidates. Two lines with the
   same point are merged. A question with no lines is a missing section.
4. **Decide the moves**: which paragraph goes where, what is new, what is deleted. Only
   then rewrite.

When the author asks for guidance and not for text, stop at step 4. Return the outline,
the moves, and for each section a list of what it has to state, phrased as questions the
author answers. Do not supply the prose.

## Inside the Introduction

A sequence that works for most papers, one or two sentences each in a short paper and a
paragraph each in a long one:

1. **Context** — the setting, in terms a reader outside the subfield follows.
2. **Problem** — what goes wrong or is unknown, with one concrete consequence.
3. **Gap** — why existing work does not settle it. This sentence must agree with the last
   sentence of Related Work.
4. **Approach** — what you did, in one sentence. Parameters, optimizers and tooling belong
   in Method.
5. **Findings** — the main result, with numbers that appear in a table.
6. **Contributions** — the explicit list.

## Writing the contribution statement

A contribution is something a reader can use or cite afterwards: a method, a result, a
dataset, an analysis. "We study X" and "we implement Y" are activities, not
contributions.

List only what the paper supports. Before writing the list, fill in one row per claim:

| Claim | Evidence in the paper | Where | Scope it holds for |
|---|---|---|---|
| higher hit rate than ARC | hit-rate column | Table I | two of three workloads |

A claim with an empty Evidence cell comes out of the list. A claim whose scope is
narrower than its wording gets reworded. Two solid items are better than three where one
is padding.

## Writing the gap statement

The gap is one or two sentences at the end of Related Work, built from the groups you
formed:

> [Group A] achieves X but not Y. [Group B] achieves Y only under condition Z. No work we
> found achieves Y under [your setting].

Weak: "However, few studies have addressed this problem." It names no group and no
missing property, and a reviewer cannot check it.

Three checks before you keep it:

- **Is it specific?** It should say whether the gap is a setting nobody tested, a cost
  nobody reduced, or a question nobody asked.
- **Did you search for it?** See `literature.md`. "No work" is a claim about your search.
- **Does your evaluation answer it?** If the gap is "learned policies are too slow" and
  your method is the slowest in your own table, the paper argues against itself. The
  closest prior work named in the gap should be a baseline, or the paper should say why
  it is not.

## Short papers and tight limits

At one to four pages the generic outline does not fit, and the paper keeps the four
questions while dropping sections:

- Merge Evaluation with Results, and Future Work with the Conclusion. Related Work can
  shrink to one paragraph, or become the second paragraph of the Introduction. Keep it
  as a section when it has more than one group to contrast; fold it in when it is three
  or four sentences.
- Drop the roadmap paragraph. Keep the contribution statement, in one sentence.
- Limitations become two or three sentences in the Discussion, not a subsection.
- **Choose floats deliberately.** A page holds one float comfortably. Keep the one that
  carries the main result. A figure that a sentence can replace (a standard architecture,
  a pipeline of three boxes) does not earn its space.
- Keep enough related work to support the gap: the nearest neighbours, not a survey.

To budget, measure your own template: a page of plain text in the venue's class gives
the words per page, and each float costs the text it displaces. As a rough split for a
short paper, the Introduction with related work takes about a quarter of the text,
Method and Results together about half, and the rest goes to discussion, conclusion and
references. Abstract limits are set by the venue; IEEE journals, for example, ask for a
single paragraph of up to 250 words.

## Before the outline: paper type and question

Decide what kind of paper this is, because the kind fixes what counts as the contribution
and which sections carry the weight: a survey, an empirical finding, a method or system,
a theory paper, or a resource such as a dataset.

A usable research question is clear to readers, narrow enough for the planned study,
answerable with the resources you have, and important to the community. "How does image
augmentation affect a fixed model's accuracy on a held-out test set?" qualifies. "How
does AI improve healthcare?" does not.

The whole paper has the shape of an hourglass. It narrows from broad context to the
specific question, stays narrow through method and results, and widens again in the
discussion and conclusion. The introduction is the shortest path from a fact most readers
accept to your research question; cut whatever is not on that path. The abstract
summarises the content. It is not a table of contents.

## What the method and evaluation sections contain

A **method or system section** states the requirements; each critical design decision
with its justification, backed by data where there is any; the implementation in enough
detail to replicate; and a walkthrough of how it operates or what its user goes through.

An **evaluation** states what is still unknown about the solution and why that matters;
the hypotheses, meaning what you expect to happen; and the study design: apparatus,
participants or datasets, conditions, task, procedure, measures, data gathering and
analysis. Then come the results, reported by the field's norms, saying for each hypothesis
whether it was supported. State ethics approval and funding where they apply.

Report outcomes, not the diary: see "Outcome, not chronology" in `expression.md`.

## Discussion, conclusion, future work

Open the **Discussion** by restating in a sentence or two what was done and found. Compare
each finding, with numbers, with the closest prior results. Then give the insights or
lessons, how far the result generalises, and recommendations. Then the limitations, each
with how it could be overcome, including approaches you tried that led nowhere.

The **Conclusion** reiterates the contributions and the key finding, gives the take-home
message, and says who would find it useful.

**Future Work** lists open questions and possible applications. It need not describe in
detail the ideas you intend to pursue yourself.

## Related work, paragraph by paragraph

Within each group: a statement about the group, a representative example, the follow-up
work, then the work closest to yours, then the gap. Say what each line of work achieves
and where it falls short, and say it politely. Leave out work that does not bear on the
gap. Tie each group to your study, and note where groups agree, disagree or show a trend.
A table comparing prior work with yours on a few properties makes the difference visible
at a glance.

## Title and keywords

Build the title from the variables studied, the population or setting, the study design
and, where possible, the main result. Use initial capitals. It may be catchy if it stays
informative. Choose keywords that run from the generic topic to the specific topics and
the technique, and that add to the title instead of repeating it.

## Budget for a full paper

For a paper of eight to ten pages: title, half a sentence to one sentence; abstract, four
to six sentences; introduction, about one page; related work, about one page; method, two
to three pages; results, two to three pages; discussion, about one page.

## Order of work

Figures and tables come before prose. Start from the outline and the floats that carry
the results, write Method and Results around them, then Introduction and Discussion
together, then the Conclusion, and last the Abstract and Title. Related Work can be
drafted any time after the results are fixed, and must exist before the gap sentence in
the Introduction is final. Draft in bullets first, turn them into headings and sentences,
then edit: most of writing is editing.
