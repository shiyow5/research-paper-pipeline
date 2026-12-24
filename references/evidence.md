# Facts, opinions and evidence

A credible paper lets a reader trace every important claim to its basis. The goal is not
to remove judgment — it is to make the judgment inspectable.

## Four building blocks

| | | Example |
|---|---|---|
| **Fact** | verifiable statement about an observation, method, dataset or established result | "The dataset contains 12,400 records." |
| **Evidence** | material supporting or challenging a claim | measurements, experiments, logs, prior studies |
| **Interpretation** | what the evidence may mean, within the limits of the method | "This is consistent with fewer repeated reads." |
| **Opinion** | preference or judgment | replace unsupported opinion with reasoned, qualified evaluation |

Research writing does not eliminate interpretation. It makes the reasoning behind
interpretation visible, so a reader can disagree with it specifically.

## Writing factual statements

- Name the system, sample, period, metric and conditions.
- Report what was observed, not what you expected.
- Give numbers with units, denominators and context.
- Distinguish your findings from facts reported by others.
- Do not present a result as universal when it was observed in one setting.

> Vague: The algorithm was very fast.
>
> Factual: Median inference time was 42 ms across 1,000 requests on the test machine.

## Claim, evidence, reasoning

Make the logic of each important paragraph explicit:

1. **Claim** — what you want the reader to accept, focused and testable
2. **Evidence** — the observation, result or source, in enough detail to assess
3. **Reasoning** — why the evidence supports the claim, and where it stops

> Caching improved response time. Median latency fell by 22% in a controlled test. This
> is consistent with fewer repeated database reads, but may not generalize to all
> workloads.

## Evaluating evidence before you use it

Fit for the exact claim, not merely available:

| | |
|---|---|
| **Validity** | does the measure capture the concept you claim to measure? |
| **Reliability** | would the method give consistent results under comparable conditions? |
| **Representativeness** | do the data reflect the target setting? |
| **Comparison** | are baselines, hardware, datasets and parameters fair? |
| **Reproducibility** | are code, data and protocols documented enough? |
| **Uncertainty** | is variance, confidence or effect size reported? |

Under fair comparison, ask in particular whether the proposed method sees information the
baselines do not: an extra feature, more tuning, a peek at the test distribution. If it
does, the gain may come from the information and not from the method; say so, or add a
baseline with the same information. And when the same seeds or inputs are used for every
system, the runs are paired: compare them pairwise before choosing or omitting a test.

**Validity is the one that sinks papers.** If you write that you compare "planning
ability" and "reasoning", but you report only success rate, you have claimed a
comparison your measurements cannot deliver. A reviewer who notices will not be
satisfied by better prose.

## Calibrated certainty

Both directions are failures:

| | |
|---|---|
| Too strong | "Our method proves that the system is secure." |
| Calibrated | "The results provide evidence that the method mitigates the tested attack under the evaluated conditions." |
| Too vague | "The method might perhaps be somewhat useful." |

Excessive hedging obscures a real result as effectively as overclaiming invents a fake
one.

Useful hedges: *may, might, appears to, suggests, is associated with, under the tested
conditions, in this dataset.*

## Causal claims

| Level | Wording | Requires |
|---|---|---|
| Descriptive | "Users who received the tutorial finished faster." | observation |
| Associational | "Tutorial use was associated with shorter completion time." | a measured relationship |
| Causal | "The tutorial reduced completion time." | a design that supports causal inference |

Use causal verbs — *caused, led to, improved, reduced* — only when the design supports
them. "Our updates destroyed the pre-trained representations" is a causal claim about
something you probably did not measure; "the loss curve is consistent with the updates
overwriting them" is what the data support.

## Statistical claims

Three failures, all of them checkable with arithmetic:

**Claiming a difference your variance does not support.** If the gap between two systems
is smaller than the standard deviation of either, say so. Three seeds rarely separate
anything.

**Reporting precision the sample cannot produce.** If evaluation used 10 episodes per
run and three runs, every mean is a multiple of 10/3. A reported 99.3% is then
impossible, and a reviewer with a calculator finds it in under a minute. Before
submitting, check that every reported value is reachable from the stated protocol.

**Describing the protocol inaccurately.** If the numbers do not follow from the protocol
as described, one of them is wrong. Fix whichever is wrong — but do not leave a sentence
in the paper that the paper's own table contradicts.

## Subjective phenomena

Usability, trust, workload and satisfaction can be studied objectively:

- Define the construct.
- Say how it is measured.
- Use validated instruments.
- Report whose perspective, how many participants, how responses were analyzed.
- Do not turn "participants reported…" into "the system is…".

> Eighteen of 24 participants rated the interface easy to use (4 or 5 on a 5-point scale).

## Wording traps

| Avoid | Prefer |
|---|---|
| "Our revolutionary model dramatically outperforms all others." | "The model improved macro-F1 by 3.2 points over baseline B on Dataset X." |
| "The new interface caused higher engagement." | "Engagement was higher after the change; the design does not isolate causality." |
| "Most users preferred the tool." | "Seventeen of 25 participants preferred the tool in the post-study survey." |

## Voice and tense

Neither voice is more scientific. Choose for clarity.

| Prefer active | Prefer passive |
|---|---|
| explaining decisions: "We selected…" | the actor is unknown or unimportant |
| describing analysis: "The script removes…" | the object is the focus: "The packets were encrypted." |
| assigning responsibility | reporting a procedure without naming the actor each time |

Do not force the passive to hide an agent. "It was decided that…" conceals who decided.

Tense, by section:

| Section | Tense |
|---|---|
| Introduction, established knowledge | present simple |
| Related work | present or past, by emphasis |
| Method | past (completed procedures) |
| Results | past (completed observations) |
| Discussion | present for meaning; modals for caution |
| Conclusion | present, only as strongly as the evidence warrants |

Mixing tenses within one passage leaves the reader unsure whether the work was done or
is being proposed.

## Editing checklist

- Can a reader tell which statements are observations and which are interpretations?
- Does each important claim have relevant evidence and a stated reasoning link?
- Are numbers, units, sample sizes, baselines and conditions reported?
- Are unsupported adjectives — *excellent, novel, powerful, significant* — removed?
- Is each use of active or passive voice intentional?
- Are limitations acknowledged without weakening the supported findings?
- Does every citation support the precise statement it is attached to?

## Alternatives, and the full paragraph

When you interpret a result, name the other plausible explanations and say why the data
do or do not rule each out.

An evidence-led paragraph runs: topic sentence (the claim); the context needed to read the
result (system, dataset, setting, comparison); the evidence (numbers, with a table
reference); the analysis; a qualification (scope, uncertainty or an alternative); and a
link to the research question or the next paragraph.

Match the kind of evidence to the claim: empirical (benchmarks, ablations, logs, user
studies), formal (proofs, complexity analysis, model checking, simulation), or
documentary (peer-reviewed studies, standards, documentation).

Tense conventions vary. Some guides allow a mix of past and present in the abstract,
discussion and conclusion, and use the present for related work except when reporting what
a cited study did. Follow the venue's recent papers.
