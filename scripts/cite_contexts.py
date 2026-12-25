#!/usr/bin/env python3
"""List, for every reference, the sentences that cite it - and what the source says.

Usage:
    python3 cite_contexts.py paper.tex refs.bib
    python3 cite_contexts.py paper.tex refs.bib --online          # adds each abstract
    python3 cite_contexts.py paper.tex refs.bib --online --only song2020lrb

A citation is a claim that the source supports the sentence. This script puts
the two side by side so that the claim can be judged:

    [song2020lrb] Learning Relaxed Belady for Content Distribution Network Caching (2020)
      cited at L24: "Learned policies have recently been proposed [song2020lrb]."
      cited at L33: "LRB uses gradient boosting to approximate Belady's algorithm."
      abstract: ...

With --online the abstract is fetched from Crossref, Semantic Scholar, arXiv or
OpenAlex (the title and any identifier in the entry are sent), with a link to an
open copy, or to the index's page for the paper, when one is known. Many proceedings papers
have no abstract in any index: open the link. Judge each pair as: supported by the
abstract / not addressed in the abstract (open the paper) / contradicted.
references/audit.md describes the procedure. An abstract is not the paper:
"not addressed" means read further, not that the citation is wrong.
Standard library only.
"""

import argparse
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import texsrc  # noqa: E402
from check_citations import parse  # noqa: E402
from check_references import link_for, source_for, use_cache  # noqa: E402

CITE = re.compile(r"\\(?:no)?cite[a-zA-Z]*\*?\s*((?:\[[^\]]*\])*)\s*\{([^{}]*)\}")


def contexts(src):
    """{key: [(where, sentence with the citation shown as [key])]}"""
    text = src.text
    for env in ("filecontents", "thebibliography", "lstlisting", "verbatim"):
        text = texsrc.blank(text, r"\\begin\{%s\*?\}.*?\\end\{%s\*?\}" % (env, env), re.S)
    out = {}
    start = 0
    bounds = [m.end() for m in re.finditer(r"[。！？]|[.!?](?=\s+[A-Z\\(])|\n\s*\n", text)] + [len(text)]
    for end in bounds:
        chunk = text[start:end]
        keys = [k.strip() for m in CITE.finditer(chunk) for k in m.group(2).split(",") if k.strip()]
        if keys:
            shown = CITE.sub(lambda m: "[" + m.group(2).strip() + (", " + m.group(1).strip("[]").replace("~", " ")
                                                                   if m.group(1) else "") + "]", chunk)
            shown = re.sub(r"\\(?:section|subsection|subsubsection|paragraph)\*?\{[^{}]*\}", " ", shown)
            shown = " ".join(re.sub(r"~", " ", shown).split())
            lead = len(chunk) - len(chunk.lstrip())
            for k in dict.fromkeys(keys):
                out.setdefault(k, []).append((src.where(start + lead), shown))
        start = end
    return out


def main():
    texsrc.utf8_output()
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("tex")
    ap.add_argument("bib")
    ap.add_argument("--online", action="store_true",
                    help="fetch each abstract from Crossref, Semantic Scholar or arXiv")
    ap.add_argument("--only", nargs="+", metavar="KEY")
    ap.add_argument("--cache", metavar="FILE", help="reuse the indexes' answers kept in this file")
    args = ap.parse_args()
    try:
        src = texsrc.load(args.tex)
        with open(args.bib, encoding="utf-8", errors="replace") as fh:
            entries, _ = parse(fh.read())
    except OSError as exc:
        print("error: cannot read %s: %s" % (exc.filename, exc.strerror), file=sys.stderr)
        return 2
    if args.cache:
        use_cache(args.cache)
    ctx = contexts(src)
    by_key = {e["key"]: e for e in entries}
    keys = [k for k in ctx if not args.only or k in args.only]
    print("%d cited keys in %s\n" % (len(keys), src.summary()))
    incomplete = False
    for k in keys:
        e = by_key.get(k)
        title = e["fields"].get("title", "") if e else ""
        title = re.sub(r"[{}]", "", title)
        print("[%s] %s%s" % (k, title or "(no entry in the .bib)",
                             " (%s)" % e["fields"]["year"] if e and e["fields"].get("year") else ""))
        for where, sent in ctx[k]:
            print("  cited at %s: \"%s\"" % (where, sent[:400]))
        if args.online and title:
            try:
                text, source, link = source_for(e)
                print("  abstract (%s): %s" % (source, text[:1500]) if text else
                      "  abstract: none in the indexes (%s): read the paper itself" % source)
            except (urllib.error.URLError, OSError, ValueError) as exc:
                incomplete = True
                link = link_for(e)
                print("  abstract: lookup failed (%s): unverified" % str(exc)[:50])
            print("  open it at: %s" % (link or "no link in the indexes or the entry: find the publisher's "
                                                "or the authors' copy"))
        print()
    return 3 if incomplete else 0


if __name__ == "__main__":
    sys.exit(main())
