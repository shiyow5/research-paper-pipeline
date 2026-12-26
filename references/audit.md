# The audits

The scripts settle the rules: template, length, anonymity, a clean build, a consistent
bibliography. Whether the content is right is settled by reading, in four audits: the
numbers, the sentences about the results, the figures, and the citations. An agent does
all four itself. `scripts/check_all.py … --out review/` prepares the material: the tables
and figures as images, and each citing sentence beside its source.

Record every audit as a table. A row with no verdict is an audit not done.

## 0. Numbers audit: can each value be what the paper says it is?

**Trace.** Every number in the paper has a row in the evidence ledger (`workflow.md`,
stage 1). List the numbers in the abstract, the text, the tables and the captions; any
without a row is traced to its source or removed.

**Protocol.** Check that each reported value can arise from the protocol as described.
For a rate measured as successes out of N trials per run and averaged over R runs:

- each run's rate is a multiple of 100/N, so the sum over runs is a multiple of 100/N;
- a mean printed with d decimals stands for any value within half a unit of the last
  digit, so the sum lies in [(m − h)·R, (m + h)·R] with h = 0.5·10^(−d);
- the mean is possible only if a multiple of 100/N lies in that interval.

> N = 10, R = 3, reported 99.3%: the sum lies in [297.75, 298.05]; the multiples of 10
> nearby are 290 and 300. Impossible. Reported 93.3%: [279.75, 280.05] contains 280. Fine.

When a standard deviation is given, find the R per-run rates that give both the mean and
the deviation, trying the sample (n − 1) and the population (n) formula. 90.0 ± 17.3 is
70, 100, 100 with the sample formula; 90.0 ± 3.5 has no solution. If the interval is
wider than 100/N, the test decides nothing: say so, and recompute from the logs.
For a count out of a total, check that it is a whole number no larger than the total.

**Precision.** Compute from unrounded values and round once. Recompute every derived
number (difference, ratio, percentage) from the cells as printed; if it disagrees with
the stated one in the last digit, print more decimals or state it as "about". Values
equal at the printed precision are a tie.

**Consistency.** The same quantity has the same value everywhere: abstract, text, table,
caption. Counts agree ("four workloads" in one place and "three" in another). Units and
decimals are uniform. Two logs of the same run agree, or the disagreement is reported.

| Value | Where | Ledger row | Protocol | Consistent | Verdict |
|---|---|---|---|---|---|
| 99.3% | Table IV | 12 | 10 trials × 3 runs: impossible | yes | inaccuracy: protocol or value is wrong |

## 1. Results audit: sentences against tables

**Material.** `review/floats/tabNN_zoom.png` is each table as printed, which reads
correctly even where the LaTeX has multi-row headers.

**Procedure.**

1. List every sentence in the paper that makes a comparison or states a result: each
   "highest", "lowest", "best", "fastest", "all", "every", "outperforms", "more than",
   every stated difference, ratio, percentage and count. Include the abstract, the
   introduction and the conclusion; the numbers there are the ones readers quote.
2. For each, open the table or figure it is about and check it cell by cell. A margin is
   recomputed from the two cells. A superlative is checked against every row it covers.
3. A sentence that rests on values the paper does not show is marked "cannot be checked
   from the paper". Print the values, or point to where they are, or soften the sentence.
4. Check the scope of the subject: "each policy was trained" is false if two of the three
   are fixed heuristics. Check qualifiers: "on the two traces" must name the right two.
5. Check that the abstract and the body agree on the number of datasets, baselines, runs.
6. Check each explanation of a result ("one explanation is", "because", "this suggests")
   as a claim of its own. Which observation supports it? Does the same cause apply to
   the conditions that did not show the effect? An explanation that holds equally for the
   models that succeeded explains nothing. Without support it is marked as untested in
   the text, or withdrawn.

| Where | Sentence | Table, cells | Verdict | Note |
|---|---|---|---|---|
| L76 | "highest hit rate on all three workloads" | Table I, hit rate | false | ARC 76.2 > 75.8 on Zipf |

Verdicts: **true**, **false**, **true but narrower** (holds for fewer conditions than the
wording covers), **cannot be checked from the paper** (the data are not shown).

## 2. Figure audit: each figure as printed

**Material.** `review/floats/figNN_print.png` shows the figure at roughly the size a
reader sees it. `figNN_zoom.png` shows it enlarged. `manifest.json` gives the caption,
the printed size, the smallest type measured inside it, and every sentence of the paper
that refers to it, and whether it is printed before its first mention.
`review/check_figures.txt` has the measured type sizes and resolutions.

**Procedure.** Open the print image first, then the zoom image, and answer:

1. **Legible as printed?** In the print image, can every axis label, tick value and
   legend entry be read without effort? If you need the zoom image to read it, a reader
   of the printed page cannot read it.
2. **Complete?** Both axes named, with units. A legend entry for every line and marker.
   Error bars or bands explained. Panels labelled.
3. **Distinguishable?** Would the series still be told apart in greyscale?
4. **Is it a figure at all?** An empty box, a placeholder or a screenshot of a table is
   a defect.
5. **Does the caption stand alone?** Can someone who has not read the text say what is
   plotted and what to notice?
6. **Does it show what the text says?** Take each sentence listed in the manifest and
   check it against the figure: the trend, the ordering of the curves, any value quoted.
   "The improvement is stable over time" needs a time axis and a flat gap.
7. **Is it cut correctly?** If the image misses part of the figure, rerun
   `render_figures.py --pages` and read the page instead.

| Figure | Legible | Complete | Caption | Text matches | Defects |
|---|---|---|---|---|---|
| Fig. 2 | no: tick labels need the zoom image | yes | yes | yes | regenerate at column width |

## 3. Citation audit: sentences against sources

**Material.** `review/cite_contexts.txt` lists, for each reference, every sentence that
cites it and, with `--online`, the abstract of the source and a link to an open copy or to the index's page for it.
`review/check_references.txt` says whether each reference was found in an index.

Indexes hold no abstract for many proceedings papers, so expect gaps. When the lookup
returns no abstract, open the link given with it; when there is no link either, find the
paper yourself: the publisher's page, arXiv, the conference's open proceedings or the
authors' page. The link may lead to an index's page for the paper and not to the
paper: follow it to the publisher's copy. Note where each came from. Text extracted
from an older PDF can lose its numbers without a trace ("LRU delivers a hit ratio of
while ARC achieves a hit ratio of ."): when a sentence that should hold a number has
none, render the page as an image and read it there. Quote numbers from the source's own text, never from a summary
of it: a paraphrase of "4-25%" came back as "5-24%" in one test of this procedure.

**Procedure.**

1. For each citing sentence, state what it asserts about the source.
2. Compare with the abstract. Verdicts:
   - **supported**: the abstract says it.
   - **not in the abstract**: neither confirmed nor refuted. Open the paper. If you
     cannot, report the citation as unverified.
   - **stronger than the source**: the source says "may" and the sentence says "does", or
     the source covers one setting and the sentence generalises.
   - **wrong source**: the source is about something else.
   Where the source qualifies its statement ("in practice LRU is sufficient"), the
   sentence keeps the qualifier; a qualified statement supports only a qualified sentence.
3. Give priority to the citations the argument leans on: the ones in the gap statement,
   the baselines, and any number taken from another paper. Those must be checked against
   the full text, not the abstract. No script reads the full text for you: open the link in
   `cite_contexts.txt`, or the publisher's or the authors' copy. If none is accessible, the citation is reported as checked against
   the abstract only.
4. A reference marked "not found" in an index must be opened at its source before it
   stays in the paper.

| Key | Citing sentence | What the source says | Verdict |
|---|---|---|---|
| megiddo2003arc | "show that adapting between recency and frequency improves the hit rate" | abstract: ARC adapts between recency and frequency and outperforms LRU | supported |

## Reporting

Each `false`, `wrong source` and each defect that makes a figure unreadable or
misleading is an **inaccuracy**. `true but narrower` and `stronger than the source` are
inaccuracies when the wording cannot be defended, weaknesses when a qualifier repairs it.
A value the protocol cannot produce is an inaccuracy: either the protocol as described
or the value is wrong. Say how many rows of each audit you completed and how many you
could not.
