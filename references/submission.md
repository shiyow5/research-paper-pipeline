# Submission

The last gate. Everything here is checkable, and every item on it has sunk a paper that
was otherwise finished.

## Read the call, then check it line by line

Do not check against your memory of the rules. Open the call for papers and go through it one
sentence at a time. The rules that cost the most are the boring ones.

| Rule | How to check |
|---|---|
| Template | `\documentclass` line identical to the official file; class file shipped beside the source |
| Page limit | page count of the **final** PDF, not an estimate |
| Page size | the PDF's page size must be the one the venue asks for (US Letter for most IEEE conferences) |
| Authorship | author block, acknowledgements, `\thanks`, PDF metadata |
| Anonymity | names, affiliations, self-citations in first person, repository links, file paths, metadata |
| Deadline | the venue's time zone, not yours |
| File format | some venues want the sources, not only the PDF |

## Running the checks

Take the limits from the call and pass them in. A script that is not told the limit can
only report the number. Pass only the limits the call states: leave out `--min-pages`
when there is no minimum.

```bash
latexmk -pdf paper.tex                                   # the PDF the checks read
python3 scripts/check_all.py paper.tex --pdf paper.pdf --bib refs.bib --out review/ \
        --max-pages 8 --min-pages 6 --paper letter [--anonymous] [--online]
bash    scripts/verify_build.sh paper.tex figures IEEEtran.cls refs.bib
```

`check_all.py` checks the template, page limits, paper size, anonymity, floats, labels,
citation use, the bibliography, figure type size and resolution and, with `--online`,
whether each reference exists. `verify_build.sh` proves the paper builds from only the
files named. Add `--pdf-text` to `check_format.py` to read the compiled PDF as text.

The online lookup takes about a minute for a short bibliography. When an index refuses,
the affected references are "unverified" and the lookup is shown as INCOMPLETE; the exit
status still reports the rule checks only. Run it again later: answers already received
are kept in `review/lookup-cache.json`.

Some warnings come back on every run although you have looked into them: a preprint that
was never published elsewhere, proceedings without page numbers, a paper indexed under
its preprint year. Record the decision once, with the reason, in `review/settled.json`:

```json
{"schulman2017ppo": {"preprint": "no published version; checked at the publisher"},
 "kingma2015adam":  {"year": "ICLR 2015; the arXiv version is dated 2014"}}
```

The topics are `preprint`, `pages`, `year` and `not found`. A settled entry is listed with
its reason and no longer counted. Remove the line when the entry changes.

If TeX is not installed, the clean build cannot run. Say that it is unverified, and rely
on the PDF checks, which read the existing PDF for page count, paper size, unresolved
"??" and unembedded fonts.

The scripts cover the rules. The content is covered by the four audits in `audit.md`:
numbers, results, figures, citations. Do them all, then:

- Compare the abstract with the body: the same number of datasets, the same figures.
- Read the whole compiled PDF once, start to finish.
- For blind review, read it once more for identity leaks the patterns cannot know: a
  named lab, a project name, "our previous work [3]".
- For each reference marked "not found", open the source.

## The template

Download it from the venue and build against **its** class file, placed next to your
source. A class file from your TeX distribution may be a different version, and the
difference is invisible until someone else compiles your paper.

Copy the `\documentclass` line exactly. An added font size or column option changes the
layout and can move you across a page limit. An added paper size produces a PDF on the
wrong paper, even where, as in IEEEtran, the text block stays the same.

## Page count

Measure it, never estimate it. If you are at the limit with no margin, decide
deliberately whether that is acceptable: revision rounds add text, and a paper that goes
one page over at the final submission can be rejected for that alone.

Ways to recover space without deleting content:

- Abbreviate conference and periodical names in the bibliography, as IEEE style does
  anyway (`Proc. 33rd Int. Conf. Mach. Learn.`)
- For references with more than six authors, IEEE style gives the first author followed
  by *et al.*
- Set short one-line display equations inline
- Tighten table cells that wrap over several lines
- Resize floats — but never below the legibility floor (see `formatting.md`)
- Cut text you added that repeats a caption or an earlier section

Deleting a result to fit is a last resort, and it should be a deliberate decision, not a
side effect of trimming.

## Authorship and overlap

Authorship rules reach further than the author block:

- Everyone listed must have agreed to the submission, and everyone who qualifies as an
  author must be listed. Acknowledgements are for help that falls short of authorship.
- Most venues forbid submitting work that is under review elsewhere or that overlaps
  substantially with a paper already published, **including your own**. Reusing your own
  earlier text is a different question from plagiarism, but it is still governed by the
  venue's prior-publication policy.
- An extended version of an earlier paper normally has to cite it and say what is new.

When a rule's scope is unclear and the penalty is severe, ask. One email beats an
assumption.

## Final checklist

**Rules**
- [ ] Template and class file match the venue's
- [ ] Page count inside the limit, measured on the final PDF
- [ ] Page size correct
- [ ] Authorship rules satisfied; anonymity complete if required
- [ ] Deadline confirmed in the venue's time zone

**Build**
- [ ] Builds clean in a directory containing only the files you will ship
- [ ] Zero errors, zero undefined references, zero undefined citations
- [ ] Fonts embedded; no JPEG figures; no missing graphics

**Content**
- [ ] Every number traceable to a source you can open
- [ ] Every reported value reachable from the stated protocol
- [ ] Every claim as strong as its evidence and no stronger
- [ ] Every figure and table referenced; every float legible at print size
- [ ] Every citation verified against the publisher record
- [ ] Limitations stated

**Last**
- [ ] Read the compiled PDF once, start to finish, on screen or paper
- [ ] Someone else can state your contribution after reading the abstract

## Reporting on readiness

When asked whether a draft is ready, answer in three parts and keep them separate:

1. **Rules** — pass or fail, item by item. This is binary.
2. **Inaccuracies** — statements the paper's own data contradict. These must be fixed
   regardless of time remaining.
3. **Weaknesses** — ranked, each with its rough cost: minutes (wording), hours (a
   section, a figure), or a new experiment.

Say separately what you could not check: a build without TeX, references you did not
open at the publisher ("unverified", not "correct"), logs you were not given.

Then give a recommendation. "It will not be rejected on format; the evaluation protocol
contradicts five numbers in Table IV; the related work is thin" is useful. "Looks good"
is not.

## Choosing the venue

Choose before formatting. Does the venue publish this topic? Who reads it? Are the review
process and the publisher transparent? Can you meet the format and the deadline? Are the
costs acceptable?

Conferences have fixed deadlines, strict page limits and fast decisions. Journals have no
deadline, slower review and rounds of revision. A common path is a conference paper
first and an extended journal version later. Rankings give context: aim at a ranked venue
that fits and step down if needed. Avoid venues absent from the recognised lists and
publishers with predatory practices; acceptance with no requested changes is a warning
sign. Never submit one paper to several venues at once.

Posting a preprint establishes priority and makes the work visible and citable. Check the
venue's anonymity policy before posting.

## Integrity

**Authorship** requires all of: a substantial contribution to the work, drafting or
critically revising the paper, approval of the final version, and accepting
accountability for it. Agree the author list and order before submitting; everyone listed
reads and approves the final version.

**Conflicts of interest.** Declare every interest that could, even in theory, affect
objectivity. Financial: grants, employment, personal fees, stock, intellectual property,
donations. Non-financial: board positions, a relationship with an editor, competing work,
gifts, privileged access to data, legal action. ACM counts PhD supervision, family ties,
and co-authorship, shared grants or close collaboration within the past two years. IEEE
lists financial advantage, institutional affiliation, sponsor funding, and personal
friendships or rivalries. Write the statement per author — "A declares no conflicts of
interest. B received grant … from X. C is an employee of and holds stock in Y." — or "All
authors declare that they have no conflicts of interest."

**Human participants.** State the ethics approval and how consent was obtained.

**Data.** Never fabricate or alter data. Keep what is needed to regenerate every number.

**Plagiarism** includes paraphrasing a source closely without credit, reusing code without
attribution, and recycling your own published text. Quote or paraphrase with a citation,
cite your own earlier work, and obtain permission before reproducing a published figure,
table or passage. Run a similarity check before submitting.
