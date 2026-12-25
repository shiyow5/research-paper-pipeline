#!/usr/bin/env python3
"""Check that the text a response quotes from the paper is in the paper.

Usage:
    python3 check_quotes.py review/RESPONSE.md paper.pdf
    python3 check_quotes.py review/RESPONSE.md paper.txt --min-words 6

A response to reviewers quotes the revised text, and the text is often revised
again afterwards. This script takes every passage in double quotation marks of
at least --min-words words (default 8) and looks for it in the paper. A passage
with an ellipsis is checked piece by piece, in order.

Quotations in italics, *"like this"*, are taken to be the reviewer's words and
are not looked for: write the concern in italics and the paper's text upright.

Spaces, line breaks, hyphens and the difference between straight and curly
marks are ignored, so a word hyphenated at a line end still matches, and so does
a sentence that a table or a page break cuts in two. Formulas rarely survive
extraction from a PDF: a quotation reported as missing that contains one must be
compared by eye.

Reading a PDF needs PyMuPDF (pip install pymupdf); a .txt needs nothing.
Exit status: 1 if a quoted passage is not in the paper, 3 if the PDF cannot be
read, 2 error.
"""

import argparse
import difflib
import os
import re
import sys
import unicodedata

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import texsrc  # noqa: E402

# Every pair of marks is matched, short ones too, so that the pairing cannot slip; a
# quotation does not run across a blank line, so one stray mark spoils one paragraph only.
INSIDE = r"((?:(?!\n[ \t]*\n)[^%s])*)"
QUOTED = re.compile(r'(\*?)(?:"%s"|\u201c%s\u201d)(\*?)' % (INSIDE % '"', INSIDE % "\u201c\u201d"))
GAP = re.compile(r"\[\s*(?:\.\.\.|…)\s*\]|\.\.\.|…")


def plain(text):
    """Text with typographic variants reduced to one form."""
    text = unicodedata.normalize("NFKC", text).replace("\u00ad", "")
    for a, b in (("\u201c", '"'), ("\u201d", '"'), ("\u2018", "'"), ("\u2019", "'"),
                 ("\u2013", "-"), ("\u2014", "-"), ("\u2212", "-")):
        text = text.replace(a, b)
    return text


def squash(text):
    """Only the letters, digits and punctuation that carry the wording, in lower case."""
    return re.sub(r"[\s\-*_`~\\]", "", plain(text).lower())


def quotations(response, min_words):
    """[(line number, passage)] for upright quotations of at least min_words words."""
    text = re.sub(r"(?m)^[ \t]*>[ \t]?", "", response)      # block-quote markers
    out = []
    for m in QUOTED.finditer(text):
        if m.group(1) and m.group(4):                      # *"..."*: the reviewer's words
            continue
        passage = " ".join(plain(m.group(2) or m.group(3) or "").split())
        if len(re.findall(r"\w+", passage)) >= min_words:
            out.append((text.count("\n", 0, m.start()) + 1, passage))
    return out


def missing_pieces(passage, paper):
    """The pieces of a quotation that are not in the squashed paper text, in order."""
    lost, start = [], 0
    for piece in GAP.split(passage):
        key = squash(piece)
        if len(key) < 12:
            continue
        at = paper.find(key, start)
        if at >= 0:
            start = at + len(key)
            continue
        end = resumed(key, paper, start)
        if end < 0:
            lost.append(piece.strip())
        else:
            start = end
    return lost


def resumed(key, paper, start, reach=4000):
    """Where a passage ends that a float or a page break cuts in two, or -1.

    The extracted text of a PDF puts a table, a caption or a running head in the middle
    of the sentence that flows around it. Accept the passage when it begins in one place
    and its rest follows within the next `reach` characters.
    """
    lo, hi = 0, len(key)
    while lo < hi:                                         # the longest beginning that occurs
        mid = (lo + hi + 1) // 2
        if paper.find(key[:mid], start) >= 0:
            lo = mid
        else:
            hi = mid - 1
    if lo < 30 or len(key) - lo < 12:
        return -1
    at = paper.find(key[:lo], start) + lo
    rest = paper.find(key[lo:], at, at + reach + len(key))
    return rest + len(key) - lo if rest >= 0 else -1


def closest(piece, words):
    """The stretch of the paper that shares the longest run of words with the piece."""
    bare = lambda w: re.sub(r"\W", "", w).lower()
    want = [bare(w) for w in plain(piece).split()]
    have = [bare(w) for w in words]
    m = difflib.SequenceMatcher(None, have, want, autojunk=False).find_longest_match(
        0, len(have), 0, len(want))
    if m.size < 3:
        return ""
    lo = max(0, m.a - m.b)
    return " ".join(words[lo:lo + len(want) + 2])


def paper_text(path):
    if not path.lower().endswith(".pdf"):
        with open(path, encoding="utf-8", errors="replace") as fh:
            return fh.read()
    import fitz
    with fitz.open(path) as doc:
        return "\n".join(page.get_text() for page in doc)


def main():
    texsrc.utf8_output()
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("response")
    ap.add_argument("paper", help="the compiled PDF, or its text as .txt")
    ap.add_argument("--min-words", type=int, default=8)
    args = ap.parse_args()
    try:
        with open(args.response, encoding="utf-8", errors="replace") as fh:
            response = fh.read()
        text = plain(paper_text(args.paper))
    except ImportError:
        print("error: reading a PDF needs PyMuPDF (pip install pymupdf)", file=sys.stderr)
        return 3
    except OSError as exc:
        print("error: cannot read %s: %s" % (exc.filename, exc.strerror), file=sys.stderr)
        return 2
    except Exception as exc:                               # a damaged PDF
        print("error: cannot read %s: %s" % (args.paper, exc), file=sys.stderr)
        return 3
    paper, words = squash(text), text.split()
    found = bad = 0
    quotes = quotations(response, args.min_words)
    for line, passage in quotes:
        lost = missing_pieces(passage, paper)
        if not lost:
            found += 1
            continue
        bad += 1
        print("L%d  NOT IN THE PAPER" % line)
        for piece in lost:
            print('    quoted:  "%s"' % piece[:300])
            near = closest(piece, words)
            print('    closest: "%s"' % near[:300] if near else "    closest: nothing similar")
    print("%d quoted passage%s of %d words or more: %d in the paper, %d not"
          % (len(quotes), "" if len(quotes) == 1 else "s", args.min_words, found, bad))
    if not quotes:
        print("nothing to check: quote the paper's text upright in double quotation marks")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
