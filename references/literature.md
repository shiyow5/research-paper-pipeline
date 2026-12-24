# Literature survey and related work

A literature review does two jobs at once: it establishes that your contribution is new
(novelty) and it gives you something to compare against (evidence). A paper with
neither is the one that claims to cook the best ramen in the world while admitting it
has never eaten ramen.

A manuscript with no literature review can be desk-rejected before peer review, because
the editor has no way to assess context or contribution.

## Five steps

### 1. Define the scope
State a specific question. Too broad and you cannot cover it; too narrow and you find
nothing.

> artificial intelligence → reinforcement learning for robotic navigation

### 2. Search
Start from the terms in your question, then try synonyms. Filter by time to find recent
work, but do not drop the foundational papers.

Google Scholar · IEEE Xplore · ACM Digital Library · arXiv · Semantic Scholar

**Follow the citation graph in both directions.** When you find a good paper, read what
it cites and what cites it. This finds more relevant work than any keyword search.

### 3. Filter
Relevance, methods and evidence, date, and the mix of foundational and recent. Searching
within a venue is a fast way to find the conversation your paper is joining.

### 4. Summarize
Read the index terms and abstract first — does it actually fit? Then take notes in a
reference manager (JabRef, Zotero, Mendeley), with **your own comment on each entry**:
what it does, what it does not do, and how it relates to your question.

The note that matters most is the one recording **the gap this paper does not fill**.

### 5. Organize
Classify every reference. Three schemes:

| Scheme | Groups by | Use when |
|---|---|---|
| **Thematic** | topic or application | the field splits by problem |
| **Methodological** | approach | the field splits by technique |
| **Chronological** | time | the point is how the field developed |

Once everything is grouped, look at what is missing. That is your gap. If there is only
one theme, you do not need to split.

## Finding the gap

- **Within a paper** — its stated limitations, settings it did not test, questions it
  declared out of scope.
- **Across papers** — a recurring unresolved question, or findings that contradict.

Check the related work before calling something a gap. A "gap" that exists because you
did not search hard enough is the easiest thing for a reviewer to destroy.

A large gap is not a research problem. Break it into something you can actually do.

## Assessing a paper you might cite

A citation is not automatically evidence. Before you lean on one:

- Do the methods support the claims the paper makes?
- Are the evidence, comparisons and limitations stated clearly?
- Are artifacts available, and are the results reproducible?
- Does the result apply to *your* question? (Training or inference? Which hardware?
  Which workload? Can you trace the number to a table?)

Venue, citation count and reputation are signals, not substitutes for reading. A trusted
source still needs careful reading.

## Citation hygiene

**Cite the published version, not the preprint, when a published version exists.** Do not
use arXiv for every paper. Check the publisher's page for the venue, volume and pages.
Papers that were never formally published (many well-known systems papers) are correctly
cited as preprints.

**One BibTeX key per paper.** When several authors contribute references, the same work
arrives three times with three keys — one from Google Scholar, one from the publisher,
one typed by hand — and the paper then cites it three times in three places. Normalize
keys before merging.

**Prefer primary sources** for methods, datasets and results; use surveys for field-level
synthesis.

**Represent sources accurately.** Do not turn "may improve" into "improves". Place the
citation next to the claim it supports, not at the end of a paragraph covering four.

## Using language models for the survey

They are useful for skimming and for finding entry points. They are unreliable for
exactly the thing a survey needs: accurate references.

Fixed procedure:

1. Ask for key papers. Compare against what you found yourself — anything missing,
   invented, or misdated?
2. Ask for the BibTeX. **Open the publisher record and compare field by field.**
3. Ask for a summary. **Check one specific claim against a table or figure in the paper.**

A hallucinated citation in a submitted paper is a serious problem. Verify every reference
against the original source.

## Common mistakes

- A scope that is too broad or too narrow
- Uncritical source selection
- A list of summaries with no synthesis
- A gap claim resting on an incomplete search
