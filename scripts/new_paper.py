#!/usr/bin/env python3
"""Create the skeleton of a paper: a main file, one file per section, an empty .bib.

Usage:
    python3 new_paper.py --class ieee --out mypaper
    python3 new_paper.py --class acm  --out mypaper --anonymous

Nothing is overwritten. The class file is not included: download the template
from the venue and put its IEEEtran.cls or acmart.cls next to main.tex.
"""

import argparse
import os
import sys

sys.dont_write_bytecode = True

SECTIONS = [
    ("intro", "Introduction", "context; problem; gap; approach; findings; contributions"),
    ("related", "Related Work", "groups of prior work; what each leaves open; the gap"),
    ("method", "Method", "requirements; design decisions and why; enough detail to replicate"),
    ("evaluation", "Evaluation", "what is unknown; hypotheses; design; measures; procedure"),
    ("results", "Results", "report, with numbers from the evidence ledger; no interpretation"),
    ("discussion", "Discussion", "what it means; comparison with prior work; limitations"),
    ("conclusion", "Conclusion", "contributions; key finding; who can use it; open questions"),
]

SHORT = [
    ("intro", "Introduction", "context; problem; prior work and the gap; approach; findings; contribution"),
    ("method", "Method", "design decisions and why; enough detail to replicate"),
    ("results", "Evaluation and Results", "setup; then the numbers, from the evidence ledger"),
    ("discussion", "Discussion and Conclusion", "what it means; limitations; take-home message"),
]

IEEE = r"""\documentclass[conference]{IEEEtran}
\usepackage{cite}
\usepackage{amsmath,amssymb}
\usepackage{graphicx}
\usepackage{booktabs}
\begin{document}

\title{TITLE}
\author{%(author)s}
\maketitle

\begin{abstract}
%% motivation; approach; results with numbers; contribution. Write it last.
\end{abstract}

%(inputs)s
\bibliographystyle{IEEEtran}
\bibliography{refs}
\end{document}
"""

ACM = r"""\documentclass[%(options)s]{acmart}
\usepackage{booktabs}
\begin{document}

\title{TITLE}
%(author)s

\begin{abstract}
%% motivation; approach; results with numbers; contribution. Write it last.
\end{abstract}

\maketitle

%(inputs)s
\bibliographystyle{ACM-Reference-Format}
\bibliography{refs}
\end{document}
"""


def write(path, text):
    if os.path.exists(path):
        print("  kept     %s (already exists)" % path)
        return
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)
    print("  created  %s" % path)


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--class", dest="cls", choices=["ieee", "acm"], required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--anonymous", action="store_true", help="leave the author block anonymous")
    ap.add_argument("--short", action="store_true",
                    help="short paper: four sections, with related work inside the introduction")
    args = ap.parse_args()

    os.makedirs(os.path.join(args.out, "sections"), exist_ok=True)
    os.makedirs(os.path.join(args.out, "figures"), exist_ok=True)
    sections = SHORT if args.short else SECTIONS
    inputs = "\n".join("\\input{sections/%s}" % name for name, _, _ in sections)
    if args.cls == "ieee":
        author = ("Anonymous Author(s)" if args.anonymous else
                  "\\IEEEauthorblockN{NAME}\n\\IEEEauthorblockA{AFFILIATION\\\\ EMAIL}")
        main_text = IEEE % {"author": author, "inputs": inputs}
    else:
        options = "manuscript,screen,review" + (",anonymous" if args.anonymous else "")
        author = "\\author{NAME}\n\\affiliation{\\institution{AFFILIATION}\\country{COUNTRY}}\n\\email{EMAIL}"
        if args.anonymous:
            author = r"\author{Anonymous Authors}"
        main_text = ACM % {"options": options, "author": author, "inputs": inputs}
    write(os.path.join(args.out, "main.tex"), main_text)
    for name, title, hint in sections:
        write(os.path.join(args.out, "sections", name + ".tex"),
              "\\section{%s}\n%% %s\n" % (title, hint))
    write(os.path.join(args.out, "refs.bib"), "% one entry per work; cite the published version\n")
    print("\nNext: put the venue's %s beside main.tex, then build with scripts/verify_build.sh"
          % ("IEEEtran.cls" if args.cls == "ieee" else "acmart.cls"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
