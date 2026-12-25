#!/usr/bin/env python3
"""Cut every figure and table out of a compiled paper as images, for reading.

Usage:
    python3 render_figures.py paper.pdf --out review/
    python3 render_figures.py paper.pdf --tex paper.tex --out review/

For each figure and table it finds by its caption ("Fig. 3", "Figure 3",
"TABLE II", "Table 2") it writes:

    fig03_print.png   the float at about the size a reader sees it (100 dpi)
    fig03_zoom.png    the same region at 300 dpi, for reading the content
    manifest.json     page, caption, printed size (the height is that of the float
                      without its caption), smallest type inside it and,
                      with --tex, every sentence of the paper that refers to it

The print image answers "can this be read as printed?"; the zoom image answers
"what does it show?". Open both, then compare what the figure shows with the
sentences listed for it. references/audit.md gives the questions to answer.

The region is found from the caption and the graphics around it, so check the
print image covers the whole float; --pages also writes each full page.
Needs PyMuPDF (pip install pymupdf).
"""

import argparse
import json
import os
import re
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import texsrc  # noqa: E402

# "Table 4 shows ..." opens a sentence, not a caption: after the number a caption has
# punctuation, a line break, or a title in capitals.
CAPTION = re.compile(r"^\s*(Fig\.|Figure|FIGURE|Table|TABLE)\s*([0-9]+|[IVXLC]+)\s*(?:[.:]|\n|\s+[A-Z]{2}|$)", re.S)
ROMAN = {"I": 1, "V": 5, "X": 10, "L": 50, "C": 100}


def number(token):
    if token.isdigit():
        return int(token)
    total = 0
    for a, b in zip(token, token[1:] + " "):
        total += -ROMAN[a] if b in ROMAN and ROMAN[b] > ROMAN[a] else ROMAN[a]
    return total


def roman(n):
    out = ""
    for value, sym in ((100, "C"), (90, "XC"), (50, "L"), (40, "XL"), (10, "X"), (9, "IX"),
                       (5, "V"), (4, "IV"), (1, "I")):
        while n >= value:
            out, n = out + sym, n - value
    return out


def overlap_x(a, b):
    return min(a[2], b[2]) - max(a[0], b[0])


def within(r, col, slack=12):
    """Is r inside the horizontal span of col (so a title above a column is left out)?"""
    return r[0] >= col[0] - slack and r[2] <= col[2] + slack


def union(rects):
    return (min(r[0] for r in rects), min(r[1] for r in rects),
            max(r[2] for r in rects), max(r[3] for r in rects))


def find_floats(page, fitz):
    """[(kind, number, caption text, clip rect, caption rect)] for one page."""
    blocks = [b for b in page.get_text("blocks") if b[6] == 0 and b[4].strip()]
    caps = []
    for b in blocks:
        m = CAPTION.match(b[4])
        if m:
            kind = "fig" if m.group(1)[0] in "Ff" else "tab"
            caps.append((kind, number(m.group(2)), " ".join(b[4].split()), b[:4]))
    if not any(c[0] == "tab" for c in caps):   # IEEE sets "TABLE I" on a line of its own, which
        for b in page.get_text("dict").get("blocks", []):       # may sit inside a larger text block
            lines = b.get("lines", [])
            for i, ln in enumerate(lines):
                text = "".join(sp.get("text", "") for sp in ln.get("spans", [])).strip()
                m = re.fullmatch(r"TABLE\s+([IVXLC]+|[0-9]+)", text)
                if m:
                    nxt = lines[i + 1] if i + 1 < len(lines) else ln
                    title = "".join(sp.get("text", "") for sp in nxt.get("spans", [])).strip()
                    rect = union([tuple(ln["bbox"]), tuple(nxt["bbox"])])
                    caps.append(("tab", number(m.group(1)), "%s %s" % (text, title), rect))
    graphics = []
    for img in page.get_images(full=True):
        graphics += [tuple(r) for r in page.get_image_rects(img[0]) if r.width > 4 and r.height > 4]
    for d in page.get_drawings():
        r = d.get("rect")
        if r is not None and (r.width > 2 or r.height > 2) and r.width < page.rect.width * 0.98:
            graphics.append(tuple(r))
    cap_rects = [c[3] for c in caps]
    panels = [g for g in graphics if g[3] - g[1] > 30 and g[2] - g[0] > 60]

    def in_panel(b):                           # tick labels and legends are not body text
        cx, cy = (b[0] + b[2]) / 2, (b[1] + b[3]) / 2
        return any(g[0] - 2 <= cx <= g[2] + 2 and g[1] - 2 <= cy <= g[3] + 2 for g in panels)

    body = [b[:4] for b in blocks if b[:4] not in cap_rects and len(b[4].split()) >= 14
            and not in_panel(b)]
    out = []
    table_bottoms = []                         # tables first, so a figure below one stops at it
    caps.sort(key=lambda c: (c[0] != "tab", c[3][1]))
    for kind, num, text, cap in caps:
        wide = (cap[2] - cap[0]) > page.rect.width * 0.55
        # a short centred caption is narrower than its float: use the whole column it sits in
        mid = (page.rect.x0 + page.rect.x1) / 2
        two_col = any(b[2] < mid - 5 for b in body) and any(b[0] > mid + 5 for b in body)
        if wide or not two_col:
            col = (page.rect.x0 + 30, cap[1], page.rect.x1 - 30, cap[3])
        elif (cap[0] + cap[2]) / 2 < mid:
            col = (page.rect.x0 + 30, cap[1], mid - 4, cap[3])
        else:
            col = (mid + 4, cap[1], page.rect.x1 - 30, cap[3])
        if kind == "fig":                      # the graphic is above its caption
            limit = max([b[3] for b in body if b[3] <= cap[1] + 2 and overlap_x(b, col) > 20]
                        + [page.rect.y0 + 20])
            limit = max(limit, max([c[3] for c in cap_rects if c[3] < cap[1] - 2 and overlap_x(c, col) > 20]
                                   + [limit]))
            limit = max([limit] + [bt for bx, bt in table_bottoms if bt < cap[1] and overlap_x(bx, col) > 20])
            inside = [g for g in graphics if g[3] <= cap[1] + 6 and g[1] >= limit - 6
                      and (overlap_x(g, col) > 5 or within(g, col, 5))]      # a vertical line has no width
            # keep only the graphics that form one block above the caption: a rule or a logo
            # far above it (a title, a header) is not part of the figure
            kept, top = [], cap[1]
            for g in sorted(inside, key=lambda g: -g[3]):
                if top - g[3] > (45 if kept else 110):  # axis labels sit between a plot and its caption
                    break
                kept.append(g)
                top = min(top, g[1])
            inside = kept
            texts = [b[:4] for b in blocks if b[:4] != cap and b[3] <= cap[1] + 2 and b[1] >= limit - 2
                     and overlap_x(b, col) > 5]
            if inside:                         # labels belong to the figure only inside its own extent
                texts = [b for b in texts if b[1] >= top - 14 and within(b, union(inside), 30)]
            region = union(inside + texts + [cap]) if inside or texts else \
                (col[0], max(limit, cap[1] - 220), col[2], cap[3])
        else:                                  # a table is below its caption
            below = sorted([b for b in blocks if b[1] >= cap[3] - 2 and overlap_x(b, col) > 20],
                           key=lambda b: b[1])
            rules = sorted([g for g in graphics if g[1] >= cap[3] - 4 and overlap_x(g, col) > 20
                            and (g[3] - g[1]) < 4], key=lambda g: g[1])
            bottom = cap[3] + 30
            # a table ends before the next caption or the first picture below it
            pictures = [g[1] for g in graphics if g[1] > cap[3] + 8 and overlap_x(g, col) > 20 and (g[3] - g[1]) > 6]
            others = [c[1] for c in cap_rects if c[1] > cap[3] + 8 and overlap_x(c, col) > 20]
            ceiling = min(pictures + others + [page.rect.y1])
            rules = [g for g in sorted([g for g in graphics if g[1] >= cap[3] - 4 and overlap_x(g, col) > 20
                                        and (g[3] - g[1]) < 4], key=lambda g: g[1]) if g[3] < ceiling]
            below = [b for b in below if b[3] <= ceiling + 1]
            if rules:
                last = rules[0]
                for g in rules[1:]:
                    if g[1] - last[3] > 160:
                        break
                    last = g
                bottom = last[3] + 3
            else:
                for b in below:
                    if len(b[4].split()) >= 14 and b[:4] not in cap_rects:
                        break
                    bottom = max(bottom, b[3])
            parts = [cap] + [b[:4] for b in below if b[3] <= bottom + 2] + [g for g in rules if g[3] <= bottom + 2]
            region = union(parts)
            near_above = [g for g in graphics if overlap_x(g, col) > 20 and cap[1] - 18 <= g[3] <= cap[1] + 4]
            near_below = [g for g in graphics if overlap_x(g, col) > 20 and cap[3] - 4 <= g[1] <= cap[3] + 45]
            if (near_above and not near_below) or region[3] - cap[3] < 25:
                # the caption was put under the table: take what is above it instead
                limit = max([b[3] for b in body if b[3] <= cap[1] + 2 and overlap_x(b, col) > 20]
                            + [page.rect.y0 + 20])
                span = col if wide else (min(g[0] for g in near_above + [cap]), cap[1],
                                         max(g[2] for g in near_above + [cap]), cap[3])
                above = [g for g in graphics if g[3] <= cap[1] + 6 and g[1] >= limit - 6 and within(g, span)]
                top = min([g[1] for g in above] + [cap[1]])
                above += [b[:4] for b in blocks if b[3] <= cap[3] + 2 and b[1] >= top - 4 and within(b[:4], span)]
                region = union(above + [cap])
        if kind == "tab":
            table_bottoms.append((region, region[3]))
        clip = fitz.Rect(max(region[0] - 6, page.rect.x0), max(region[1] - 6, page.rect.y0),
                         min(region[2] + 6, page.rect.x1), min(region[3] + 14, page.rect.y1))
        out.append((kind, num, text, clip, cap))
    return out


def mentions(src):
    """{('fig'|'tab', n): [sentences referring to it]} from the LaTeX source."""
    tex = src.text
    labels = {}
    for kind, env in (("fig", "figure"), ("tab", "table")):
        n = 0
        for m in re.finditer(r"\\begin\{%s\*?\}(.*?)\\end\{%s\*?\}" % (env, env), tex, re.S):
            if "\\caption" not in m.group(1):
                continue
            n += 1
            for lab in re.findall(r"\\label\{([^{}]+)\}", m.group(1)):
                labels[lab.strip()] = (kind, n)
    prose = texsrc.blank(tex, r"\\begin\{(table|figure)\*?\}.*?\\end\{\1\*?\}", re.S)
    out = {}
    start = 0                                  # "Fig." and "Sec." do not end a sentence
    ends = [m.end() for m in re.finditer(
        r"(?<!Fig)(?<!Figs)(?<!Sec)(?<!Eq)(?<!Tab)(?<!al)(?<!e\.g)(?<!i\.e)[.!?](?=\s+[A-Z\\(])|\n\s*\n", prose)]
    for end in ends + [len(prose)]:
        chunk = prose[start:end]
        for m in re.finditer(r"\\(?:ref|cref|Cref|autoref)\{([^{}]*)\}", chunk):
            for key in m.group(1).split(","):
                target = labels.get(key.strip())
                sent = " ".join(chunk.split())
                entry = "%s: %s" % (src.where(start + len(chunk) - len(chunk.lstrip())), sent)
                if target and entry not in out.get(target, []):
                    out.setdefault(target, []).append(entry)
        start = end
    return out


def main():
    texsrc.utf8_output()
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("pdf")
    ap.add_argument("--tex", help="main source file: adds the sentences that refer to each float")
    ap.add_argument("--out", required=True, help="directory for the images and manifest.json")
    ap.add_argument("--pages", action="store_true", help="also write every page as page-NN.png")
    args = ap.parse_args()
    try:
        import fitz
    except ImportError:
        print("error: render_figures.py needs PyMuPDF (pip install pymupdf)", file=sys.stderr)
        return 2
    try:
        doc = fitz.open(args.pdf)
    except Exception as exc:
        print("error: cannot open %s: %s" % (args.pdf, exc), file=sys.stderr)
        return 2
    refs = {}
    if args.tex:
        try:
            refs = mentions(texsrc.load(args.tex))
        except OSError as exc:
            print("error: cannot read %s: %s" % (args.tex, exc.strerror), file=sys.stderr)
            return 2
    os.makedirs(args.out, exist_ok=True)

    manifest, seen = [], set()
    for pno, page in enumerate(doc, 1):
        if args.pages:
            page.get_pixmap(dpi=110).save(os.path.join(args.out, "page-%02d.png" % pno))
        for kind, num, caption, clip, _cap in find_floats(page, fitz):
            if (kind, num) in seen:
                continue
            seen.add((kind, num))
            stem = "%s%02d" % (kind, num)
            files = {}
            for tag, dpi in (("print", 100), ("zoom", 300)):
                name = "%s_%s.png" % (stem, tag)
                page.get_pixmap(clip=clip, dpi=dpi).save(os.path.join(args.out, name))
                files[tag] = name
            sizes = [s["size"] for b in page.get_text("dict", clip=clip).get("blocks", [])
                     for ln in b.get("lines", []) for s in ln.get("spans", [])
                     if len(re.findall(r"[A-Za-z0-9]", s.get("text", ""))) >= 2
                     and not (_cap[1] - 1 <= ln["bbox"][1] and ln["bbox"][3] <= _cap[3] + 1)]   # not the caption
            word = (r"(?:Fig\.|Figure|Figs\.)" if kind == "fig" else r"(?:Table|TABLE)")
            numeral = r"(?:%d|%s)" % (num, roman(num))
            first = next((i + 1 for i, pg in enumerate(doc) if any(
                re.search(word + r"\s*" + numeral + r"\b", b[4]) and tuple(b[:4]) != tuple(_cap)
                and not CAPTION.match(b[4]) for b in pg.get_text("blocks") if b[6] == 0)), None)
            manifest.append({
                "first_mentioned_on_page": first,
                "id": stem, "kind": "figure" if kind == "fig" else "table", "number": num, "page": pno,
                "caption": caption, "files": files,
                "printed_width_in": round(clip.width / 72.0, 2),
                "printed_height_in": round((clip.height - max(
                    0.0, min(clip.y1, _cap[3]) - max(clip.y0, _cap[1]))) / 72.0, 2),
                "smallest_type_pt": round(min(sizes), 1) if sizes else None,
                "sentences_referring_to_it": refs.get((kind, num), []),
            })
    manifest.sort(key=lambda m: (m["kind"], m["number"]))
    with open(os.path.join(args.out, "manifest.json"), "w", encoding="utf-8") as fh:
        json.dump(manifest, fh, indent=2, ensure_ascii=False)

    for m in manifest:
        print("%-6s p.%d  %.1f x %.1f in  smallest type %s  %d referring sentence(s)  %s"
              % (m["id"], m["page"], m["printed_width_in"], m["printed_height_in"],
                 "%s pt" % m["smallest_type_pt"] if m["smallest_type_pt"] else "n/a (raster or none)",
                 len(m["sentences_referring_to_it"]), m["caption"][:60]))
        first = m.get("first_mentioned_on_page")
        if first is None:
            print("       ^ never mentioned in the text of the PDF")
        elif first > m["page"]:
            print("       ^ printed on p.%d, a page before its first mention on p.%d" % (m["page"], first))
    print("\n%d float(s) written to %s; see manifest.json" % (len(manifest), args.out))
    if not manifest:
        print("no captions found: rerun with --pages and read the pages")
    return 0


if __name__ == "__main__":
    sys.exit(main())
