#!/usr/bin/env python3
"""Measure how the figures of a compiled paper will print.

Usage:
    python3 check_figures.py paper.pdf
    python3 check_figures.py paper.pdf --tex paper.tex --min-pt 6 --min-dpi 300

Reads the compiled PDF, so every size is the size on the page:

  small text      text set below --min-pt anywhere on a page. Labels inside
                  vector figures (PDF, EPS, TikZ) are found this way.
  raster images   pixel size, printed size and effective resolution of each
                  embedded image; flagged below --min-dpi, and flagged if JPEG.
  raster scaling  with --tex, each PNG source is matched to its embedded copy.
                  From the size the file says it was drawn at, the script
                  works out the scale and what a 10 pt label shrinks to:
                  a plot drawn 15 in wide and printed 7 in wide prints 10 pt
                  text at 4.8 pt.

It cannot read text that is part of a raster image; for those it reports the
scale and leaves the label size to you. It does not judge whether axes are
labelled or a plot is clear. Needs PyMuPDF (pip install pymupdf).
"""

import argparse
import os
import re
import struct
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import texsrc  # noqa: E402

EXTS = ("", ".pdf", ".png", ".jpg", ".jpeg", ".eps")


def png_info(path):
    """(width px, height px, dpi or None) from a PNG header and its pHYs chunk."""
    with open(path, "rb") as fh:
        data = fh.read(1 << 16)
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        return None
    width, height = struct.unpack(">II", data[16:24])
    dpi, pos = None, 8
    while pos + 12 <= len(data):
        length, kind = struct.unpack(">I4s", data[pos:pos + 8])
        if kind == b"pHYs" and length == 9:
            ppu_x, _ppu_y, unit = struct.unpack(">IIB", data[pos + 8:pos + 17])
            if unit == 1 and ppu_x:
                dpi = ppu_x * 0.0254
            break
        if kind in (b"IDAT", b"IEND"):
            break
        pos += 12 + length
    return width, height, dpi


def graphics_sources(src):
    """Files named by \\includegraphics that exist on disk."""
    dirs = [""]
    gp = re.search(r"\\graphicspath\s*\{((?:\{[^{}]*\})+)\}", src.text)
    if gp:
        dirs += re.findall(r"\{([^{}]*)\}", gp.group(1))
    found = []
    for m in re.finditer(r"\\includegraphics\s*(?:\[[^\]]*\])?\s*\{([^{}]+)\}", src.text):
        for d in dirs:
            for ext in EXTS:
                path = os.path.join(src.root, d, m.group(1).strip() + ext)
                if os.path.isfile(path):
                    found.append((src.where(m.start()), path))
                    break
            else:
                continue
            break
    return found


def main():
    texsrc.utf8_output()
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("pdf", help="the compiled paper")
    ap.add_argument("--tex", help="the main source file, to match figure files to the PDF")
    ap.add_argument("--min-pt", type=float, default=6.0, help="smallest acceptable type (default 6)")
    ap.add_argument("--min-dpi", type=float, default=300.0,
                    help="lowest acceptable effective resolution (default 300)")
    args = ap.parse_args()

    try:
        import fitz
    except ImportError:
        print("error: check_figures.py needs PyMuPDF (pip install pymupdf)", file=sys.stderr)
        return 2
    try:
        doc = fitz.open(args.pdf)
    except Exception as exc:
        print("error: cannot open %s: %s" % (args.pdf, exc), file=sys.stderr)
        return 2

    failed = False
    small, embedded = [], []
    for number, page in enumerate(doc, 1):
        for block in page.get_text("dict").get("blocks", []):
            for line in block.get("lines", []):
                for span in line.get("spans", []):
                    text = span.get("text", "").strip()
                    if span.get("size", 99) < args.min_pt - 0.05 and len(re.findall(r"[A-Za-z0-9]", text)) >= 2:
                        small.append((number, span["size"], text))
        for img in page.get_images(full=True):
            xref, width, height, ext = img[0], img[2], img[3], img[8] if len(img) > 8 else ""
            for rect in page.get_image_rects(xref):
                if rect.width > 1:
                    try:
                        ext = doc.extract_image(xref).get("ext", ext)
                    except Exception:
                        pass
                    embedded.append({"page": number, "px": (width, height), "width_in": rect.width / 72.0,
                                     "dpi": width / (rect.width / 72.0), "ext": ext})

    print("== text smaller than %.1f pt (labels in vector figures, sub-subscripts) ==" % args.min_pt)
    if small:
        failed = True
        by_page = {}
        for number, size, text in small:
            by_page.setdefault(number, []).append((size, text))
        for number in sorted(by_page):
            items = sorted(by_page[number])
            sample = ", ".join("\"%s\" %.1f pt" % (t[:18], s) for s, t in items[:4])
            print("  page %d: %d spans, smallest %.1f pt  (%s%s)"
                  % (number, len(items), items[0][0], sample, ", ..." if len(items) > 4 else ""))
    else:
        print("  none")

    print("\n== raster images ==")
    if not embedded:
        print("  none embedded")
    for e in embedded:
        flags = []
        if e["dpi"] < args.min_dpi:
            flags.append("below %.0f dpi" % args.min_dpi)
        if e["ext"] in ("jpeg", "jpg"):
            flags.append("JPEG")
        failed = failed or bool(flags)
        print("  page %d: %dx%d px printed %.2f in wide = %.0f dpi  %s"
              % (e["page"], e["px"][0], e["px"][1], e["width_in"], e["dpi"],
                 "<-- " + ", ".join(flags) if flags else "ok"))

    if args.tex:
        try:
            src = texsrc.load(args.tex)
        except OSError as exc:
            print("error: cannot read %s: %s" % (args.tex, exc.strerror), file=sys.stderr)
            return 2
        print("\n== scaling of PNG sources (what a label drawn at 10 pt prints at) ==")
        any_png = False
        for where, path in graphics_sources(src):
            info = png_info(path) if path.lower().endswith(".png") else None
            if not info:
                continue
            any_png = True
            width, height, dpi = info
            match = next((e for e in embedded if e["px"] == (width, height)), None)
            name = os.path.basename(path)
            if not match:
                print("  %s (%s): not found in the PDF by pixel size" % (name, where))
            elif not dpi:
                print("  %s (%s): no size recorded in the file; printed %.2f in wide"
                      % (name, where, match["width_in"]))
            else:
                scale = match["width_in"] / (width / dpi)
                bad = 10 * scale < args.min_pt
                failed = failed or bad
                print("  %s (%s): drawn %.1f in wide, printed %.2f in = %.0f%%; 10 pt -> %.1f pt; "
                      "labels must be drawn at %.0f pt or more%s"
                      % (name, where, width / dpi, match["width_in"], 100 * scale, 10 * scale,
                         args.min_pt / scale, "  <-- too small at default sizes" if bad else ""))
        if not any_png:
            print("  no PNG sources")

    print("\nNot checked: text inside raster images, axis labels, legends, colour contrast.")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
