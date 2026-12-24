#!/usr/bin/env python3
"""Audit a LaTeX paper against IEEE/ACM formatting conventions and a venue's limits.

Usage:
    python3 check_format.py paper.tex
    python3 check_format.py paper.tex --pdf paper.pdf --max-pages 8 --min-pages 6 --paper letter
    python3 check_format.py paper.tex --pdf paper.pdf --anonymous

\\input, \\include and \\subfile are followed. Checks: captions, table rules, float
placement, labels, cross-references, citation use. With --pdf: page count and
size against the limits you give, unresolved "??" references, embedded fonts.
With --anonymous: author block, acknowledgements, e-mail addresses, PDF metadata.

FAIL marks something broken (a missing label, an unresolved reference), a
convention IEEE and ACM both publish (table captions above, figure captions
below), or a limit you passed in. WARN marks common practice that a venue may
or may not require (booktabs, [t], ~ before \\cite, citations as nouns). A page
count or paper size is INFO unless you state the limit, since only the call for
papers knows it. With --pdf-text the text of the PDF is printed for reading.
Exit status: 1 if any check FAILs, 2 on a usage or file error, 0 otherwise.
Standard library only; --pdf uses PyMuPDF (fitz) or pypdf if installed.
"""

import argparse
import os
import re
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import texsrc  # noqa: E402

PAPER = {"letter": (612, 792), "a4": (595, 842)}
TEXTUAL = ("citet", "citeauthor", "citeyear", "textcite", "citealt", "citealp",
           "citenum", "nocite", "citetext")
COMMON = {"KB", "MB", "GB", "TB", "MS", "HZ", "KHZ", "MHZ", "GHZ", "IEEE", "ACM", "PDF", "URL", "DOI", "RGB", "CPU", "GPU", "API", "ASCII", "RAM",
          "OS", "IO", "HTTP", "HTTPS", "JSON", "XML", "CSV", "HTML", "USA", "UK", "AI",
          "ML", "ID", "FAQ", "TODO", "II", "III", "IV", "VI", "VII", "VIII", "IX"}


class Report:
    def __init__(self):
        self.rows = []

    def add(self, section, name, ok, detail="", severity="fail"):
        self.rows.append((section, name, ok, detail, severity))

    def info(self, section, name, detail):
        self.rows.append((section, name, True, detail, "info"))

    def failures(self):
        return [r for r in self.rows if not r[2] and r[4] == "fail"]

    def warnings(self):
        return [r for r in self.rows if not r[2] and r[4] == "warn"]

    def show(self):
        order = []
        for section, *_ in self.rows:
            if section not in order:
                order.append(section)
        for section in order:
            print("\n== %s ==" % section)
            for s, name, ok, detail, severity in self.rows:
                if s != section:
                    continue
                tag = ("INFO" if severity == "info" else "PASS" if ok
                       else "WARN" if severity == "warn" else "FAIL")
                shown = detail if (severity == "info" or not ok or detail[:1].isdigit()) else ""
                print("  %-50s %-4s %s" % (name[:50], tag, shown))
        print("\nfailures: %d   warnings: %d" % (len(self.failures()), len(self.warnings())))


def places(src, positions, limit=6):
    shown = [src.where(p) for p in positions[:limit]]
    more = len(positions) - len(shown)
    return " ".join(shown) + (" (+%d more)" % more if more > 0 else "")


def environments(tex, name):
    """[(start offset, body)] of every \\begin{name}...\\end{name} (starred too)."""
    pat = r"\\begin\{%s\*?\}(.*?)\\end\{%s\*?\}" % (name, name)
    return [(m.start(), m.group(1)) for m in re.finditer(pat, tex, re.S)]


def check_structure(src, rep):
    tex = src.text
    rep.info("source", "files read", src.summary())
    if src.missing:
        rep.add("source", "every \\input target found", False,
                "; ".join(src.missing[:4]), severity="warn")
    rep.add("structure", "title present", bool(re.search(r"\\\w*title\*?\s*[\[{]", tex)))
    rep.add("structure", "author present", bool(re.search(r"\\\w*author\w*\s*[\[{]", tex)))
    rep.add("structure", "abstract present",
            "\\begin{abstract}" in tex or bool(re.search(r"\\abstract\s*\{", tex)))
    rep.add("structure", "bibliography present",
            bool(re.search(r"\\bibliography\{|\\printbibliography|\\begin\{thebibliography\}", tex)),
            severity="warn")

    prose = texsrc.blank(tex, r"\\begin\{(filecontents|thebibliography|lstlisting|verbatim)\*?\}"
                              r".*?\\end\{\1\*?\}", re.S)
    prose = texsrc.blank(prose, r"\\begin\{CCSXML\}.*?\\end\{CCSXML\}", re.S)
    prose = texsrc.blank(prose, r"\\(?:acmConference|acmBooktitle|acmJournal|copyrightyear|acmYear|acmDOI"
                                r"|acmISBN|ccsdesc|setcopyright|acmPrice|received)\*?"
                                r"(?:\[[^\]]*\])*(?:\{[^{}]*\})+")
    prose = texsrc.blank(prose, r"\\(?:texttt|url|href|label|ref|eqref|cref|Cref|includegraphics"
                                r"|input|bibliography|bibliographystyle|cite[a-zA-Z]*)\*?"
                                r"(?:\[[^\]]*\])*\{[^{}]*\}")
    prose = texsrc.blank(prose, r"\$[^$]*\$")
    for m in re.finditer(r"\\(?:author|affiliation|institution|email|thanks)\s*(?:\[[^\]]*\])?\s*(?=\{)", prose):
        _, end = texsrc.braced(prose, m.end())
        prose = prose[:m.start()] + re.sub(r"[^\n]", " ", prose[m.start():end]) + prose[end:]
    body = prose.find("\\begin{document}")
    if body > 0:                                   # the preamble holds colours and macros
        prose = " " * body + prose[body:]
    seen = {}
    for m in re.finditer(r"(?<![\\\w-])([A-Z][A-Z0-9]{1,6})(?![\w-])", prose):
        seen.setdefault(m.group(1), []).append(m.start())
    undeclared, late = [], []
    for abbr, pos in sorted(seen.items(), key=lambda kv: kv[1][0]):
        if abbr in COMMON or re.fullmatch(r"[0-9A-F]{6}", abbr):
            continue
        body_start = max(prose.find("\\end{abstract}"), 0)
        in_body = [p for p in pos if p >= body_start]
        defined = [m.start(1) for m in re.finditer(
            r"[A-Za-z][^()]{2,80}\(\s*(%s)\s*[),;]" % re.escape(abbr), prose[body_start:])]
        if defined and in_body and defined[0] + body_start <= in_body[0]:
            continue                                   # its first use in the body is its expansion
        if defined:
            late.append("%s(%s, expanded later)" % (abbr, src.where(in_body[0])))
            continue
        if re.search(r"\\(?:acrodef|acro|newacronym|DeclareAcronym)\s*\{%s\}" % re.escape(abbr), tex):
            continue
        undeclared.append("%s(%s)" % (abbr, src.where(pos[0])))
    undeclared = late + undeclared
    rep.add("structure", "abbreviations expanded at first use", not undeclared,
            " ".join(undeclared[:10]) + (" ..." if len(undeclared) > 10 else ""),
            severity="warn")


def check_captions(src, rep):
    tex = src.text
    below, missing = [], []
    tables = environments(tex, "table")
    for start, body in tables:
        cap, tab = body.find("\\caption"), body.find("\\begin{tabular")
        if cap == -1:
            missing.append(start)
        elif tab != -1 and cap > tab:
            below.append(start)
    if tables:
        rep.add("tables", "every table has a caption", not missing, places(src, missing))
        rep.add("tables", "caption above the table", not below, places(src, below))
    above = []
    for start, body in environments(tex, "figure"):
        cap, inc = body.find("\\caption"), body.find("\\includegraphics")
        if cap != -1 and inc != -1 and cap < inc:
            above.append(start)
    figures = environments(tex, "figure")
    if figures:
        rep.add("figures", "caption below the figure", not above, places(src, above))
        empty = [start for start, body in figures
                 if not re.search(r"\\includegraphics|\\begin\{(?:tikzpicture|picture|subfigure|minipage"
                                  r"|algorithm|lstlisting|tabular)|\\input|\\subfloat|\\draw", body)]
        rep.add("figures", "every figure contains a graphic", not empty, places(src, empty),
                severity="warn")


def column_specs(tex):
    """[(offset, spec)] for every tabular, tabular* and tabularx."""
    out = []
    for m in re.finditer(r"\\begin\{(tabular[x*]?)\}\s*(?:\[[^\]]*\])?\s*", tex):
        pos = m.end()
        if m.group(1) != "tabular":            # first argument is the width
            _, pos = texsrc.braced(tex, pos)
        spec, _ = texsrc.braced(tex, pos)
        if spec is not None:
            out.append((m.start(), spec))
    return out


def has_vertical_rule(spec):
    depth = 0
    for ch in spec:
        if ch == "{":
            depth += 1
        elif ch == "}":
            depth -= 1
        elif ch == "|" and depth == 0:
            return True
    return False


def check_tables(src, rep):
    tex = src.text
    specs = column_specs(tex)
    if not specs:
        return
    ruled = [p for p, s in specs if has_vertical_rule(s)]
    rep.add("tables", "no vertical rules", not ruled, places(src, ruled), severity="warn")
    hlines = [m.start() for m in re.finditer(r"\\hline\b", tex)]
    rep.add("tables", "booktabs rules instead of \\hline", not hlines,
            places(src, hlines, 3), severity="warn")


def check_floats(src, rep):
    tex = src.text
    bare, not_top = [], []
    for m in re.finditer(r"\\begin\{(?:figure|table)\*?\}(\[[^\]]*\])?", tex):
        if m.group(1) is None:
            bare.append(m.start())
        elif "t" not in m.group(1):
            not_top.append(m.start())
    if bare or not_top or re.search(r"\\begin\{(?:figure|table)", tex):
        rep.add("floats", "floats placed at the top of the page ([t])", not (bare or not_top),
                places(src, bare + not_top), severity="warn")


def check_units(src, rep):
    """An italic mu before a unit letter: SI and IEEE style set the micro sign upright."""
    tex = src.text
    italic = [m.start() for m in re.finditer(r"\$\\mu\$\s?(?:s|m|g|l|L|W|V|A|F|Hz)\b|\(\$\\mu\$[a-zA-Z]", tex)]
    if italic:
        rep.add("units", "micro sign set upright (\\textmu or siunitx)", False, places(src, italic),
                severity="warn")


def check_graphics(src, rep):
    tex = src.text
    incs = list(re.finditer(r"\\includegraphics(?:\[([^\]]*)\])?\{([^{}]*)\}", tex))
    if not incs:
        return
    jpeg = [m.start() for m in incs if m.group(2).lower().endswith((".jpg", ".jpeg"))]
    rep.add("figures", "no JPEG graphics", not jpeg, places(src, jpeg))
    absolute = [m.start() for m in incs
                if re.search(r"width\s*=\s*[\d.]+\s*(cm|in|mm|pt)\b", m.group(1) or "")]
    rep.add("figures", "widths relative to \\linewidth", not absolute,
            places(src, absolute), severity="warn")


def check_labels(src, rep):
    tex = src.text
    labels = {}
    for m in re.finditer(r"\\label\{([^{}]+)\}", tex):
        labels.setdefault(m.group(1).strip(), m.start())
    refs = {}
    for m in re.finditer(r"\\(?:ref|eqref|cref|Cref|autoref|pageref|subref)\*?\{([^{}]*)\}", tex):
        for key in m.group(1).split(","):
            if key.strip() and "#" not in key and "\\" not in key:   # not a macro argument
                refs.setdefault(key.strip(), m.start())

    float_labels = {}
    for env in ("figure", "table"):
        for start, body in environments(tex, env):
            for m in re.finditer(r"\\label\{([^{}]+)\}", body):
                float_labels[m.group(1).strip()] = start
    unreferenced = sorted(k for k in float_labels if k not in refs)
    rep.add("labels", "every figure and table is referred to", not unreferenced,
            " ".join("%s(%s)" % (k, src.where(float_labels[k])) for k in unreferenced[:6]))

    dangling = sorted(k for k in refs if k not in labels)
    rep.add("labels", "no reference to a missing label", not dangling,
            " ".join("%s(%s)" % (k, src.where(refs[k])) for k in dangling[:6]))

    unused = sorted(k for k in labels if k not in refs and k not in float_labels
                    and not k.startswith(("eq:", "eqn:")))
    rep.add("labels", "no unused labels (equations exempt)", not unused,
            " ".join(unused[:8]) + (" ..." if len(unused) > 8 else ""), severity="warn")


def check_citations(src, rep):
    tex = src.text
    no_tilde, subject, after_stop, chained = [], [], [], []
    for m in re.finditer(r"\\(cite[a-zA-Z]*)\*?\s*(?:\[[^\]]*\])*\s*(?=\{)", tex):
        if m.group(1) in TEXTUAL:
            continue                         # \citet{x} is a noun and may start a sentence
        _, end = texsrc.braced(tex, m.end())
        before = tex[max(0, m.start() - 200):m.start()]
        stripped = before.rstrip()
        gap = before[len(stripped):]
        after = tex[end:end + 40]
        starts_sentence = (not stripped or stripped[-1] in ".!?:"
                           or "\n\n" in gap.replace("\r", "") or stripped.endswith("}") and "\n" in gap)
        used_as_noun = bool(re.match(r"\s+[a-z]", after))
        if stripped.endswith("}") and re.search(r"\\cite[a-zA-Z]*\*?(?:\[[^\]]*\])*\{[^{}]*\}$", stripped):
            chained.append(m.start())
        elif starts_sentence and used_as_noun:
            subject.append(m.start())
        elif stripped and stripped[-1] in ".!?":
            after_stop.append(m.start())
        elif gap and not before.endswith("~"):
            no_tilde.append(m.start())
    rep.add("citations", "non-breaking space (~) before \\cite", not no_tilde,
            places(src, no_tilde), severity="warn")
    rep.add("citations", "citations merged: \\cite{a,b}", not chained, places(src, chained),
            severity="warn")
    rep.add("citations", "no citation opening a sentence as its subject", not subject,
            places(src, subject), severity="warn")
    rep.add("citations", "citation inside its sentence", not after_stop, places(src, after_stop),
            severity="warn")


def documentclass(tex):
    m = re.search(r"\\documentclass\s*(?:\[([^\]]*)\])?\s*\{([^{}]*)\}", tex)
    if not m:
        return None, []
    return m.group(2).strip(), [o.strip() for o in (m.group(1) or "").split(",") if o.strip()]

def check_class(src, rep, paper):
    cls, opts = documentclass(src.text)
    if cls is None:
        rep.add("template", "\\documentclass found", False)
        return
    rep.info("template", "document class", "%s [%s]" % (cls, ",".join(opts)))
    known = {"ieeetran": "IEEEtran.cls", "acmart": "acmart.cls"}.get(cls.lower())
    if known:
        rep.add("template", "class file shipped beside the source",
                os.path.isfile(os.path.join(src.root, known)),
                "%s not next to the main file: the build uses your TeX installation's copy" % known,
                severity="warn")
    asked = "a4" if "a4paper" in opts else "letter" if "letterpaper" in opts else None
    if paper and asked and asked != paper:
        rep.add("template", "paper size option matches the venue", False,
                "%spaper set, venue wants %s" % (asked, paper))
    elif not paper and asked == "a4" and cls.lower().startswith("ieee"):
        rep.add("template", "paper size option", False,
                "a4paper set; IEEE conferences normally require US Letter (state --paper)",
                severity="warn")


def check_anonymity(src, rep):
    tex = src.text
    blocks = re.finditer(r"\\author\s*(?:\[[^\]]*\])?\s*(?=\{)", tex)
    names = ""
    for m in blocks:
        body, _ = texsrc.braced(tex, m.end())
        names += " " + re.sub(r"\\[a-zA-Z]+\*?|[{}\\~]", " ", body or "")
        names = re.sub(r"\b(?:anonymous|authors?|submission|paper|id|for|review|under|double|blind)\b|[\d#:.,-]",
                       " ", names, flags=re.I)
    rep.add("anonymity", "author block is anonymous", not names.split(),
            " ".join(names.split())[:90])
    acks = [x.start() for x in re.finditer(
        r"\\(?:section|subsection|paragraph)\*?\{\s*(?:Acknowledge?ments?|謝辞)\s*\}|\\begin\{acks\}", tex, re.I)]
    rep.add("anonymity", "no acknowledgements", not acks, places(src, acks))
    mails = [x.start() for x in re.finditer(r"[\w.+-]+@[\w-]+\.[\w.-]+", tex)]
    rep.add("anonymity", "no e-mail addresses", not mails, places(src, mails))
    thanks = [x.start() for x in re.finditer(r"\\thanks\s*\{", tex)]
    links = [x.start() for x in re.finditer(r"(?:github|gitlab|bitbucket)\.(?:com|io)/[\w.-]+", tex)]
    rep.add("anonymity", "no \\thanks or personal repository links", not (thanks or links),
            places(src, thanks + links), severity="warn")


def read_pdf(path):
    """Return dict(pages, size, text, author, unembedded) using whichever library exists."""
    try:
        import fitz  # PyMuPDF
        doc = fitz.open(path)
        fonts = set()
        for page in doc:
            for f in page.get_fonts(full=True):
                if f[1] == "n/a" and f[2] != "Type3":
                    fonts.add(f[3])
        return {"pages": doc.page_count, "size": (doc[0].rect.width, doc[0].rect.height),
                "text": "\n".join(p.get_text() for p in doc),
                "author": (doc.metadata or {}).get("author") or "", "unembedded": sorted(fonts)}
    except ImportError:
        pass
    from pypdf import PdfReader
    r = PdfReader(path)
    box = r.pages[0].mediabox
    meta = r.metadata
    return {"pages": len(r.pages), "size": (float(box.width), float(box.height)),
            "text": "\n".join((p.extract_text() or "") for p in r.pages),
            "author": (meta.author if meta and meta.author else ""), "unembedded": None}


def check_pdf(path, rep, args):
    try:
        pdf = read_pdf(path)
    except ImportError:
        rep.add("pdf", "PDF could be read", False, "install PyMuPDF or pypdf", severity="warn")
        return
    except Exception as exc:                              # a damaged PDF is a finding
        rep.add("pdf", "PDF could be read", False, str(exc)[:60])
        return
    pages, (w, h) = pdf["pages"], pdf["size"]
    if args.max_pages is None and args.min_pages is None:
        rep.info("pdf", "page count", "%d pages (give --max-pages/--min-pages to test)" % pages)
    else:
        ok = ((args.max_pages is None or pages <= args.max_pages)
              and (args.min_pages is None or pages >= args.min_pages))
        limit = " and ".join(x for x in (
            "at least %d" % args.min_pages if args.min_pages else "",
            "at most %d" % args.max_pages if args.max_pages else "") if x)
        rep.add("pdf", "page count within the limit", ok, "%d pages, limit %s" % (pages, limit))
    name = next((k for k, v in PAPER.items() if abs(w - v[0]) < 3 and abs(h - v[1]) < 3), "custom")
    if args.paper:
        rep.add("pdf", "page size is the venue's", name == args.paper,
                "%.0f x %.0f pt (%s), venue wants %s" % (w, h, name, args.paper))
    else:
        rep.info("pdf", "page size", "%.0f x %.0f pt (%s) (give --paper to test)" % (w, h, name))
    unresolved = len(re.findall(r"\?\?|\[\?\]", pdf["text"]))
    rep.add("pdf", "no unresolved ?? in the PDF", unresolved == 0, "%d printed" % unresolved)
    if pdf["unembedded"] is None:
        rep.info("pdf", "fonts embedded", "not checked (needs PyMuPDF)")
    else:
        rep.add("pdf", "fonts embedded", not pdf["unembedded"], ", ".join(pdf["unembedded"])[:60])
    if args.anonymous:
        rep.add("anonymity", "PDF metadata has no author", not pdf["author"].strip(),
                pdf["author"][:40])


def positive(value):
    n = int(value)
    if n < 1:
        raise argparse.ArgumentTypeError("must be a positive integer")
    return n


def main():
    texsrc.utf8_output()
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("tex")
    ap.add_argument("--pdf", help="the compiled PDF")
    ap.add_argument("--max-pages", type=positive, metavar="N")
    ap.add_argument("--min-pages", type=positive, metavar="N")
    ap.add_argument("--paper", choices=sorted(PAPER), help="paper size the venue requires")
    ap.add_argument("--pdf-text", action="store_true",
                    help="also print the text of the PDF, for reading it against the source")
    ap.add_argument("--anonymous", action="store_true",
                    help="the venue is double-blind: check that the paper hides its authors")
    args = ap.parse_args()

    try:
        src = texsrc.load(args.tex)
    except OSError as exc:
        print("error: cannot read %s: %s" % (args.tex, exc.strerror), file=sys.stderr)
        return 2
    if args.pdf and not os.path.isfile(args.pdf):
        print("error: no such PDF: %s" % args.pdf, file=sys.stderr)
        return 2

    rep = Report()
    check_structure(src, rep)
    check_class(src, rep, args.paper)
    check_captions(src, rep)
    check_tables(src, rep)
    check_floats(src, rep)
    check_graphics(src, rep)
    check_units(src, rep)
    check_labels(src, rep)
    check_citations(src, rep)
    if args.anonymous:
        check_anonymity(src, rep)
    if args.pdf:
        check_pdf(args.pdf, rep, args)
    elif args.max_pages or args.min_pages:
        rep.add("pdf", "page count within the limit", False, "needs --pdf", severity="warn")
    rep.show()
    if args.pdf and args.pdf_text:
        try:
            print("\n== text of %s ==\n%s" % (os.path.basename(args.pdf), read_pdf(args.pdf)["text"]))
        except Exception as exc:
            print("\ncould not extract the PDF text: %s" % exc)
    return 1 if rep.failures() else 0


if __name__ == "__main__":
    sys.exit(main())
