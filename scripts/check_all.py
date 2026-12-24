#!/usr/bin/env python3
"""Run the rule checks on a paper, and prepare the material for the audits.

Usage:
    python3 check_all.py paper.tex --pdf paper.pdf --bib refs.bib --out review/ \\
        [--max-pages 8] [--min-pages 6] [--paper letter] [--anonymous] [--online]

What is checked: template, page limits, paper size, anonymity, floats, labels and
citation use (check_format); bibliography consistency (check_citations); type
size and image resolution (check_figures); with --online, whether each reference
exists (check_references). What is prepared for reading: figures and tables as
images (render_figures) and every citing sentence beside its source
(cite_contexts). Reports go to --out, with one line per check and summary.json.

Whether the content is right - the numbers, the sentences about them, the
figures, the citations - is not decided here. That is the work of the audits in
references/audit.md. A .docx or .txt input is only extracted to text.
Exit status: 1 a rule check failed, 3 a check was incomplete, 2 error.
"""

import argparse
import os
import json
import re
from pathlib import Path
import texsrc
import subprocess
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))


def run(name, args, out_dir, report):
    proc = subprocess.run([sys.executable, os.path.join(HERE, name)] + args, capture_output=True,
                          text=True, encoding="utf-8", errors="replace")
    path = os.path.join(out_dir, report)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(proc.stdout + proc.stderr)
    return proc.returncode, proc.stdout + proc.stderr


def last_line(text, contains=None):
    lines = [ln.strip() for ln in text.splitlines() if ln.strip()]
    if contains:
        lines = [ln for ln in lines if contains in ln] or lines
    return lines[-1][:110] if lines else ""


def main():
    texsrc.utf8_output()
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("tex")
    ap.add_argument("--pdf")
    ap.add_argument("--bib")
    ap.add_argument("--out", required=True)
    ap.add_argument("--max-pages"); ap.add_argument("--min-pages")
    ap.add_argument("--paper", choices=["letter", "a4"])
    ap.add_argument("--anonymous", action="store_true")
    ap.add_argument("--online", action="store_true")
    args = ap.parse_args()
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    summary_path = out / "summary.json"
    if any(Path(p).resolve() == summary_path.resolve() for p in (args.tex, args.pdf, args.bib) if p):
        ap.error("input collides with summary.json")
    summary_path.write_text(json.dumps(dict(exit_code=2, state="ERROR",
                                            error="batch did not complete", arguments=vars(args))), encoding="utf8")
    for path in (args.tex, args.pdf, args.bib):
        if path and not os.path.isfile(path):
            print("error: no such file: %s" % path, file=sys.stderr)
            return 2

    if (args.min_pages or args.max_pages) and not args.pdf:
        ap.error("page limits require --pdf")
    if args.online and not args.bib:
        ap.error("--online requires --bib")
    if args.tex.lower().endswith((".docx", ".txt")):
        if any((args.pdf, args.bib, args.anonymous, args.paper)):
            ap.error("DOCX/TXT input is only extracted to text. Use TeX for the checks.")
        from read_prose import review
        return review(Path(args.tex), Path(args.out))

    if not args.tex.lower().endswith(".tex"):
        ap.error("supported inputs: .tex, .docx, .txt")
    fmt = [args.tex]
    for flag, val in (("--pdf", args.pdf), ("--max-pages", args.max_pages),
                      ("--min-pages", args.min_pages), ("--paper", args.paper)):
        if val:
            fmt += [flag, val]
    if args.anonymous:
        fmt.append("--anonymous")
    jobs = [("format", "check_format.py", fmt, "failures:")]
    if args.bib:
        jobs.append(("citations", "check_citations.py", [args.bib, "--tex", args.tex], "exit status"))
        cache = os.path.join(args.out, "lookup-cache.json").replace("\\", "/")
        ctx = [args.tex, args.bib] + (["--online", "--cache", cache] if args.online else [])
        jobs.append(("citation contexts", "cite_contexts.py", ctx, "cited keys"))
        if args.online:
            jobs.append(("references online", "check_references.py", [args.bib, "--cache", cache], "found"))
    if args.pdf:
        jobs.append(("figures", "check_figures.py", [args.pdf, "--tex", args.tex], "Not checked"))
        jobs.append(("floats as images", "render_figures.py",
                     [args.pdf, "--tex", args.tex, "--out", os.path.join(args.out, "floats")], "float(s)"))

    checks = {}
    print("%-18s %-16s %s" % ("check", "state", "summary  (full report in %s)" % args.out))
    for label, script, argv, key in jobs:
        report = script.replace(".py", ".txt")
        code, out = run(script, argv, args.out, report)
        hard = script in ("check_format.py", "check_citations.py")
        if code == 2 or code not in (0, 1, 3) or "Traceback (most recent call last)" in out:
            state = "ERROR"
        elif code == 3 or re.search(r"(?:target found|PDF could be read)\s+WARN", out):
            state = "INCOMPLETE"
        elif code == 1:
            state = "FAIL" if hard else "REVIEW_REQUIRED"
        elif re.search(r"warnings: [1-9]", out):
            state = "WARNING"
        elif label == "references online" and ("published:" in out or "indexed under" in out):
            state = "REVIEW_REQUIRED"
        else:
            state = "PASS"
        summary = last_line(out, key)
        if state in ("ERROR", "INCOMPLETE"):
            summary = last_line(out)
        elif label == "figures":
            summary = ("type size and resolution within limits" if code == 0
                       else "small type, low resolution or JPEG: see the report")
        elif label == "citations":
            summary = "inspect bibliography report" if code else "bibliography consistency checked"
        checks[label] = dict(state=state, code=code, report=report, summary=summary)
        print("%-18s %-16s %s" % (label, state, summary))

    skipped = [name for name, enabled in (
        ("PDF checks (no --pdf)", args.pdf), ("bibliography checks (no --bib)", args.bib),
        ("reference lookup and abstracts (no --online)", args.online)) if not enabled]
    print("\nSkipped: " + (", ".join(skipped) or "nothing"))
    states = {item["state"] for item in checks.values()}
    worst = next((n for state, n in (("ERROR", 2), ("INCOMPLETE", 3), ("FAIL", 1))
                  if state in states), 0)
    result = dict(exit_code=worst, checks=checks, skipped=skipped, arguments=vars(args))
    summary_path.write_text(json.dumps(result, indent=2), encoding="utf8")
    print("These checks cover the rules and the build. The content is checked by reading:")
    print("the numbers, results, figure and citation audits in references/audit.md.")
    if args.pdf:
        print("Inspect floats/manifest.json and the printed PDF.")
    if args.bib:
        print("Verify each citation against the source using cite_contexts.txt.")
    return worst


if __name__ == "__main__":
    sys.exit(main())
