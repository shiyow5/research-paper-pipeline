# Formatting

Formatting is the cheapest way to lose everything. A paper in the wrong template, or one
page over the limit, can be returned unread. Check it first as a gate, and again last as
a confirmation.

The rules below are IEEE's and ACM's as published; each venue can add its own. Where the
call for papers says something different, the call wins.

## Templates

| | IEEE | ACM |
|---|---|---|
| Class file | `IEEEtran.cls` | `acmart.cls` |
| Layout for review | the conference's own; normally the two-column template | one column: `\documentclass[manuscript]{acmart}` |
| Layout for proceedings | two columns | `\documentclass[sigconf]{acmart}` for most conferences |
| Citations in the text | numbers in brackets | numbers by default; author–year via `\citestyle{acmauthoryear}` |
| BibTeX style | `IEEEtran.bst` | `ACM-Reference-Format.bst` |
| Order of the reference list | order of first citation | sorted by author name and year |
| Author names in references | initials and surname | full names preferred over initials |
| Caption position | figures below, tables above | figures below, tables above |

**Get the template from the venue and build with the class file inside it.** Your TeX
distribution has its own copy, possibly another version. A `.cls` placed beside your
`.tex` is found first, so your build and the reviewer's are the same build.

**Keep the `\documentclass` line as the template has it.** The IEEE conference template
uses `\documentclass[conference]{IEEEtran}`, which produces US Letter pages. In IEEEtran,
adding `a4paper` changes the page size and margins but not the text block, so line and
page breaks stay the same — the paper still arrives on the wrong paper size. Use A4 only
when the conference asks for it. Other classes and options (font size, `onecolumn`) do
change the text block and the page count.

## Source layout

A main file that only assembles the parts keeps each part easy to edit and to diff:

```latex
\documentclass[conference]{IEEEtran}
\begin{document}
\title{...}
\author{...}
\maketitle
\begin{abstract} ... \end{abstract}
\begin{IEEEkeywords} ... \end{IEEEkeywords}
\input{sections/intro}
\input{sections/related}
\input{sections/method}
\input{sections/results}
\input{sections/discussion}
\bibliographystyle{IEEEtran}
\bibliography{refs}
\end{document}
```

Give anything you refer to a label, and refer to it by label, never by a typed number:

```latex
\section{Evaluation}\label{sec:eval}
... as Section~\ref{sec:eval} shows ...
```

Remove labels that nothing refers to, except on equations, where a reader may want to
cite the number.

## Figures

- **Vector (PDF, EPS) for plots and diagrams; PNG or TIFF for raster images.** IEEE does
  not accept JPEG for graphics other than author photographs, and JPEG compression
  smears text and thin lines in any case.
- Raster images need enough resolution for print. IEEE asks for more than 300 dpi for
  colour and greyscale and more than 600 dpi for line art. Keep the aspect ratio.
- **Text inside a figure must be readable at the printed size.** IEEE's guidance is that
  type should appear at about 9–10 pt at final size, and its conference template asks for
  8 pt figure labels. What matters is the size after scaling:

  > printed size = font size in the source figure × (printed width ÷ source width)

  A plot drawn 15 inches wide with 12 pt labels and placed in a 3.5-inch IEEE column
  prints its labels at 2.8 pt. `\includegraphics` cannot fix that. Regenerate the figure
  at roughly its printed width.
- Name every axis and give its unit. Every line style and marker needs a legend entry.
- One font across all figures. In a multi-panel figure, put each caption directly under
  its panel (`subcaption`). Encode a distinction with colour and with texture or marker
  shape, so that it survives greyscale printing and colour-blind readers.
- Float to the top of the page with `[t]` unless the venue says otherwise. Put the float's
  source just after the paragraph that first refers to it, so that it lands on that page
  or the next and never on a page before its first mention.
- A caption sits under its figure and should make sense to someone who has not read the
  text yet. Do not explain the same colour coding again in the body.

```latex
\begin{figure}[t]
  \centering
  \includegraphics[width=0.9\linewidth]{figures/pipeline}
  \caption{What the figure shows, and what to notice in it.}
  \label{fig:pipeline}
\end{figure}
```

Give widths as a fraction of `\linewidth`. A width in centimetres breaks when the
template changes.

Papers in many areas lean on three figures: one early figure with the headline result,
one that conveys the central idea, and one that maps the whole method and points to the
sections that explain each part.

## Tables

- The caption goes above the table.
- No vertical lines. Three horizontal rules from `booktabs` are enough: `\toprule`,
  `\midrule`, `\bottomrule`. This is typographic practice, not a published IEEE rule.
- Put numbers and short text in cells, not pictures.
- Mark the best and the second-best result per column; keep methods that had extra data
  or supervision in a separate block; cite the source of every method you list.
- If a table is too wide, reduce `\tabcolsep`, use `\small`, or let it span both columns
  with `table*`. When cell text runs into the header, the table does not fit. Shrinking
  the font further only hides the problem.

```latex
\begin{table}[t]
  \caption{What is compared, on what, and in which unit.}
  \label{tab:latency}
  \small
  \begin{tabular}{lrr}
    \toprule
    System & Median (ms) & p99 (ms) \\
    \midrule
    Baseline & 41.0 & 118.2 \\
    Ours     & 29.3 &  77.5 \\
    \bottomrule
  \end{tabular}
\end{table}
```

A float that the text never mentions has no reason to be in the paper. Refer to every
figure and table, or delete it.

### Figure or table?

A table serves a reader who wants to look up exact values, or to compare several metrics
side by side. A figure serves a reader who needs to see a trend, a shape or a gap. Main
results usually deserve a figure, with the exact numbers in a table if space allows.

## Citations

Treat a citation as a pointer, not a word: delete every `\cite` and the sentence should
still read correctly. Numeric styles tolerate "as shown in [3]" more than this advice
does, but a sentence that opens with "[7] proposes" reads badly in any style, and many
venues and advisors ask authors to avoid both.

| Avoid | Write |
|---|---|
| "[7] proposes a scheduler ..." | "Lee and Park~\cite{lee} propose a scheduler ..." |
| "as described in [7]" | "as Lee and Park describe~\cite{lee}" |
| "... under load. \cite{lee}" | "... under load~\cite{lee}." |
| `\cite{a}, \cite{b}` | `\cite{a,b}` |

Tie the citation to the preceding word with `~` so it cannot start a line by itself.

Naming authors in the text, in IEEE style: one author by surname ("Dijkstra~\cite{d}
showed"), two joined by "and", three or more as the first author followed by "et al."
(Some guides still name all three authors and use "et al." from four; follow the venue.)
Put a citation directly after the item it supports when a sentence contains several
sourced items, not in a cluster at the end.

Do not put a page number of the cited source into the sentence ("Lee et al. [7]
investigated on page 2 how ..."). Where a page matters, it belongs in the citation.

A minimal entry:

```bibtex
@inproceedings{lee2021sched,
  author    = {Lee, Min and Park, Jae},
  title     = {A Work-Stealing Scheduler for Mixed Workloads},
  booktitle = {Proc. Example Conf. Syst.},
  pages     = {101--112},
  year      = {2021}
}
```

(This entry is a made-up illustration, not a real paper.)

IEEE reference lists abbreviate venue names ("Proc.", "Int. Conf.", "Trans."). For IEEE
publications they give every author when there are up to six; with more than six, the
first author followed by "et al."

## Algorithms

Pseudocode gives the main steps only, uses the notation of the text, defines every
variable it uses, and points to the equations and sections that explain each step. Prefer
pseudocode to real code.

## Front matter

For ACM review, the class line is `\documentclass[manuscript,screen,review]{acmart}`, with
`anonymous` added for double-blind venues. Authors give affiliation, e-mail and, where the
venue asks for it, an ORCID; equal contribution is marked with `\authornote`. For
anonymous review, the author block is replaced as the venue instructs.

IEEE's templates ask for index terms in alphabetical order.

## Equations

- `equation` for a single displayed formula, `align` (from `amsmath`) for several lines.
- Label displayed equations you refer to.
- Inline mathematics goes in `$...$`.
- Say what each symbol means at its first appearance.

## Packages that pay for themselves

| Package | Use |
|---|---|
| `graphicx` | images |
| `subcaption` | panels within a figure |
| `booktabs` | table rules |
| `multirow` | cells spanning rows |
| `amsmath` | mathematics |
| `algorithm2e` or `algorithmicx` | pseudocode |
| `siunitx` | numbers with units |
| `acronym` | abbreviations |
| `cleveref` | cross-references with the right word attached |
| `xcolor` | colour |

For ACM proceedings, packages must come from ACM's accepted list, because the production
system converts the source to HTML. Check the list before depending on anything unusual.

## Footnotes

Suitable for pointers outside the paper, such as the address of your code or dataset:
`\footnote{\url{...}}`. Not suitable for arguments the reader needs.

## Before you submit

- Build in an empty directory with only the files you will upload
  (`scripts/verify_build.sh`). `scripts/check_format.py` checks most of this file's
  rules; give it `--max-pages`, `--paper` and `--anonymous` as the call requires.
- No errors, no undefined references or citations. Look at each overfull box.
- Count pages on the final PDF.
- Fonts embedded; no JPEG graphics.
- For anonymous review: no names, no acknowledgements, no identifying paths or links, and
  clean PDF metadata.
