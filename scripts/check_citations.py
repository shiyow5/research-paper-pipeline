#!/usr/bin/env python3
"""Check a .bib file and its use in a paper.

Usage:
    python3 check_citations.py refs.bib
    python3 check_citations.py refs.bib --tex paper.tex

Reports:
  duplicate keys        two entries with the same key
  duplicate works       two keys that look like the same paper (title match)
  preprints             entries whose venue fields mention arXiv or a preprint server
  missing fields        entries without the fields their type needs
  undefined citations   \\cite keys with no entry   (with --tex)
  uncited entries       entries nothing cites       (with --tex)

Preprints and missing pages are listed for you to look up. Once you have looked,
record the decision so that it is not raised again on every run:

    python3 check_citations.py refs.bib --settled review/settled.json

    {"schulman2017ppo": {"preprint": "never published elsewhere; checked 2025-03"},
     "vietri2018lecar": {"pages": "the workshop proceedings have no page numbers"}}

Topics: "preprint" and "pages" here; "year" and "not found" in check_references.py.

It cannot tell you whether a reference is real. Open the publisher page for that.
Standard library only.
"""

import argparse
import json
import re
import os
import sys
from collections import defaultdict

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import texsrc  # noqa: E402

REQUIRED = {
    "article": ["author", "title", "journal", "year"],
    "inproceedings": ["author", "title", "booktitle", "year"],
    "incollection": ["author", "title", "booktitle", "year"],
    "book": ["author", "title", "publisher", "year"],
    "techreport": ["author", "title", "institution", "year"],
    "misc": ["author", "title", "year"],
}

PREPRINT = re.compile(r"arxiv|preprint|corr\b", re.I)


SKIPPED = ("comment", "string", "preamble")


def balanced(text, pos, open_ch="{", close_ch="}"):
    """Index just past the group that opens at text[pos], or -1 if it never closes."""
    depth = 0
    i = pos
    while i < len(text):
        ch = text[i]
        if ch == "\\":
            i += 2
            continue
        if ch == open_ch:
            depth += 1
        elif ch == close_ch:
            depth -= 1
            if depth == 0:
                return i + 1
        i += 1
    return -1


def parse_fields(body):
    """Parse `name = value` pairs; a value is {braced}, "quoted" or a bare token."""
    fields = {}
    i = 0
    while True:
        m = re.compile(r"\s*,?\s*([A-Za-z][\w-]*)\s*=\s*").match(body, i)
        if not m:
            return fields
        i = m.end()
        if i < len(body) and body[i] == "{":
            end = balanced(body, i)
            if end == -1:
                return fields
            value = body[i + 1:end - 1]
        elif i < len(body) and body[i] == '"':
            end = i + 1
            depth = 0
            while end < len(body) and (body[end] != '"' or depth):
                depth += (body[end] == "{") - (body[end] == "}")
                end += 1
            value = body[i + 1:end]
            end += 1
        else:
            bare = re.compile(r"[^,\s}]+").match(body, i)
            if not bare:
                return fields
            value, end = bare.group(), bare.end()
        fields[m.group(1).lower()] = " ".join(value.split())
        i = end


def parse(bib):
    """Return (entries, problems). An entry the parser cannot read is a problem, never a silent skip."""
    entries, problems = [], []
    for m in re.finditer(r"@\s*(\w+)\s*([{(])", bib):
        kind = m.group(1).lower()
        if kind in SKIPPED:
            continue
        open_ch = m.group(2)
        end = balanced(bib, m.end() - 1, open_ch, "}" if open_ch == "{" else ")")
        line = bib.count("\n", 0, m.start()) + 1
        if end == -1:
            problems.append("line %d: @%s never closes" % (line, kind))
            continue
        inner = bib[m.end():end - 1]
        key, sep, body = inner.partition(",")
        if not sep or not key.strip() or "=" in key:
            problems.append("line %d: @%s has no citation key" % (line, kind))
            continue
        entries.append({"type": kind, "key": key.strip(), "fields": parse_fields(body)})
    return entries, problems


def norm_title(t):
    return re.sub(r"[\W_]", "", t.lower())


TOPICS = ("preprint", "pages", "year", "not found")


def load_settled(path):
    """{key: {topic: reason}}: decisions already taken about single entries. {} without a path."""
    if not path:
        return {}
    with open(path, encoding="utf-8") as fh:
        try:
            data = json.load(fh)
        except ValueError as exc:
            raise ValueError("%s is not JSON: %s" % (path, exc))
    good = isinstance(data, dict) and all(
        isinstance(notes, dict) and all(topic in TOPICS and isinstance(reason, str) and reason.strip()
                                        for topic, reason in notes.items())
        for notes in data.values())
    if not good:
        raise ValueError("%s: expected {key: {topic: reason}}, topics %s, each with a reason"
                         % (path, ", ".join(TOPICS)))
    return data


def main():
    texsrc.utf8_output()
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("bib")
    ap.add_argument("--tex", help="also cross-check against the paper")
    ap.add_argument("--settled", metavar="FILE",
                    help="JSON of decisions already taken: {key: {topic: reason}}")
    args = ap.parse_args()

    try:
        with open(args.bib, encoding="utf-8", errors="replace") as fh:
            entries, problems = parse(fh.read())
        settled = load_settled(args.settled)
    except OSError as exc:
        print("error: cannot read %s: %s" % (exc.filename or args.bib, exc.strerror), file=sys.stderr)
        return 2
    except ValueError as exc:
        print("error: %s" % exc, file=sys.stderr)
        return 2
    done = lambda key, topic: bool(settled.get(key, {}).get(topic))
    print("parsed %d entries from %s" % (len(entries), args.bib))
    failed = False
    if problems:
        failed = True
        print("\n== entries that could not be parsed ==")
        for p in problems:
            print("  " + p)
    print()

    seen = defaultdict(list)
    for e in entries:
        seen[e["key"]].append(e)
    dups = {k: v for k, v in seen.items() if len(v) > 1}
    print("== duplicate keys ==")
    if dups:
        failed = True
        for k, v in dups.items():
            print("  %s  (%d times)" % (k, len(v)))
    else:
        print("  none")

    by_title = defaultdict(list)
    for e in entries:
        t = e["fields"].get("title")
        if t:
            by_title[norm_title(t)].append(e["key"])
    same = {t: ks for t, ks in by_title.items() if len(set(ks)) > 1}
    print("\n== the same work under several keys ==")
    if same:
        failed = True
        for t, ks in same.items():
            print("  %s" % ", ".join(sorted(set(ks))))
        print("  -> one key per paper; merge before the citations diverge")
    else:
        print("  none")

    print("\n== cited as a preprint ==")
    pre = []
    for e in entries:
        blob = " ".join(e["fields"].get(f, "")
                        for f in ("journal", "booktitle", "note", "eprint", "archiveprefix",
                                  "howpublished", "url", "publisher"))
        if PREPRINT.search(blob):
            pre.append(e["key"])
    if [k for k in pre if not done(k, "preprint")]:
        print("  " + ", ".join(k for k in pre if not done(k, "preprint")))
        print("  -> look each one up: cite the published version if there is one")
    else:
        print("  none")

    print("\n== missing required fields ==")
    bad = []
    for e in entries:
        need = REQUIRED.get(e["type"], [])
        missing = [f for f in need if f not in e["fields"]]
        if missing:
            bad.append((e["key"], e["type"], missing))
    if bad:
        failed = True
        for key, kind, missing in bad:
            print("  %-28s (%s) missing %s" % (key, kind, ", ".join(missing)))
    else:
        print("  none")

    print("\n== journal articles without pages ==")
    norange = [e["key"] for e in entries
               if e["type"] == "article" and e["key"] not in pre
               and "pages" not in e["fields"] and "articleno" not in e["fields"]
               and not done(e["key"], "pages")]
    print("  %s" % (", ".join(norange) if norange else "none"))
    noproc = [e["key"] for e in entries if e["type"] == "inproceedings" and "pages" not in e["fields"]
              and not done(e["key"], "pages")]
    if noproc:
        print("  proceedings papers without pages (some venues have none; check the rest): %s"
              % ", ".join(noproc))

    if settled:
        known = {e["key"] for e in entries}
        print("\n== settled earlier (%s) ==" % args.settled)
        for key in sorted(settled):
            for topic, reason in sorted(settled[key].items()):
                print("  %-28s %s: %s" % (key, topic, reason))
        gone = sorted(set(settled) - known)
        if gone:
            print("  no longer in the bibliography, remove from the file: %s" % ", ".join(gone))

    if args.tex:
        try:
            src = texsrc.load(args.tex)
        except OSError as exc:
            print("error: cannot read %s: %s" % (args.tex, exc.strerror), file=sys.stderr)
            return 2
        tex = re.sub(r"\\begin\{filecontents\*?\}.*?\\end\{filecontents\*?\}", " ", src.text, flags=re.S)
        used = set()
        for group in re.findall(r"\\(?:no)?cite[a-zA-Z]*\*?(?:\[[^\]]*\])*\{([^{}]*)\}", tex):
            used.update(k.strip() for k in group.split(",") if k.strip())
        used.discard("*")                                  # \nocite{*}
        keys = {e["key"] for e in entries}
        undefined = sorted(used - keys)
        uncited = sorted(keys - used)
        print("\n== cross-check with %s ==" % args.tex)
        print("  %s; cited keys: %d   entries: %d" % (src.summary(), len(used), len(keys)))
        if undefined:
            failed = True
            print("  undefined citations: %s" % ", ".join(undefined))
        else:
            print("  undefined citations: none")
        print("  uncited entries: %s" % (", ".join(uncited) if uncited else "none"))

    print("\nexit status %d: duplicates, missing fields, unparsed entries and undefined citations"
          "\ncount as failures; preprints and missing pages are listed for you to look up."
          % (1 if failed else 0))
    print("\nNote: this checks consistency, not existence. Verify every entry against"
          "\nthe publisher record before submitting.")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
