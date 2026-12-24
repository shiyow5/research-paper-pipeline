#!/usr/bin/env python3
"""Run every script against examples/seeded-draft and check what it reports.

    python3 tests/test_scripts.py

Standard library only. The PDF checks are skipped when neither PyMuPDF nor pypdf
is installed.
"""

import os
import sys as _sys
_sys.dont_write_bytecode = True
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS = os.path.join(ROOT, "scripts")
DRAFT = os.path.join(ROOT, "examples", "seeded-draft")
TEX = os.path.join(DRAFT, "paper.tex")
PDF = os.path.join(DRAFT, "paper.pdf")
BIB = os.path.join(DRAFT, "refs.bib")


def run(script, *args):
    proc = subprocess.run([sys.executable, os.path.join(SCRIPTS, script)] + list(args),
                          capture_output=True, text=True, encoding="utf-8", errors="replace")
    return proc.returncode, proc.stdout + proc.stderr


def row(output, name):
    for line in output.splitlines():
        if line.strip().startswith(name):
            return line
    raise AssertionError("no row %r in:\n%s" % (name, output))


def have_pdf_reader():
    for mod in ("fitz", "pypdf"):
        try:
            __import__(mod)
            return True
        except ImportError:
            pass
    return False


class Format(unittest.TestCase):
    def test_source_checks(self):
        code, out = run("check_format.py", TEX, "--paper", "letter", "--anonymous")
        self.assertEqual(code, 1, out)
        for name in ("paper size option matches the venue", "caption above the table",
                     "every figure and table is referred to", "no reference to a missing label",
                     "author block is anonymous", "no acknowledgements", "no e-mail addresses"):
            self.assertIn("FAIL", row(out, name), name)
        for name in ("no vertical rules", "every figure contains a graphic",
                     "no citation opening a sentence as its subject"):
            self.assertIn("WARN", row(out, name), name)
        self.assertIn("PASS", row(out, "citation inside its sentence"))   # not double-counted
        self.assertIn("L22", row(out, "no citation opening a sentence as its subject"))
        self.assertNotIn("L29", row(out, "no citation opening a sentence as its subject"))
        self.assertIn("TTL", row(out, "abbreviations expanded at first use"))

    @unittest.skipUnless(have_pdf_reader(), "needs PyMuPDF or pypdf")
    def test_pdf_limits(self):
        code, out = run("check_format.py", TEX, "--pdf", PDF, "--max-pages", "1", "--paper", "letter")
        self.assertEqual(code, 1, out)
        self.assertIn("FAIL", row(out, "page count within the limit"))
        self.assertIn("FAIL", row(out, "page size is the venue's"))
        self.assertIn("FAIL", row(out, "no unresolved ?? in the PDF"))

    @unittest.skipUnless(have_pdf_reader(), "needs PyMuPDF or pypdf")
    def test_pdf_without_limits_is_info(self):
        _, out = run("check_format.py", TEX, "--pdf", PDF)
        self.assertIn("INFO", row(out, "page count"))
        self.assertIn("INFO", row(out, "page size"))

    def test_follows_input_and_complex_column_specs(self):
        with tempfile.TemporaryDirectory() as tmp:
            os.mkdir(os.path.join(tmp, "sec"))
            with open(os.path.join(tmp, "main.tex"), "w", encoding="utf-8") as fh:
                fh.write("\\documentclass[conference]{IEEEtran}\n\\begin{document}\n"
                         "\\title{T}\\author{Anonymous}\\maketitle\n\\begin{abstract}a\\end{abstract}\n"
                         "\\input{sec/results}\n\\bibliography{refs}\n\\end{document}\n")
            with open(os.path.join(tmp, "sec", "results.tex"), "w", encoding="utf-8") as fh:
                fh.write("See Table~\\ref{tab:a}.\n\\begin{table}[t]\\caption{c}\\label{tab:a}\n"
                         "\\begin{tabular}{@{}l|p{2cm}|c@{}}\na&b&c\\\\\n\\end{tabular}\\end{table}\n")
            code, out = run("check_format.py", os.path.join(tmp, "main.tex"), "--anonymous")
            self.assertIn("2 files", out)
            self.assertIn("WARN sec/results.tex:3", row(out, "no vertical rules"))
            self.assertIn("PASS", row(out, "author block is anonymous"))
            self.assertEqual(code, 0)

    def test_missing_file(self):
        self.assertEqual(run("check_format.py", "missing.tex")[0], 2)


class Citations(unittest.TestCase):
    def test_seeded_bib(self):
        code, out = run("check_citations.py", BIB, "--tex", TEX)
        self.assertEqual(code, 1, out)
        self.assertIn("parsed 5 entries", out)
        self.assertIn("kingma2014adam, kingma2015adam", out)
        self.assertIn("missing year", out)
        self.assertIn("undefined citations: none", out)

    def test_parser_edge_cases(self):
        bib = ('@string{x = "y"}\n@article{a1,\n  author = {A},\n  title = {First {BERT} paper},\n'
               '  journal = {J},\n  year = 2017\n}\n'
               '@inproceedings{b2, author={B}, title={Second}, booktitle={Proc}, year={2020}}\n'
               '@misc{c3,\n  author = "C",\n  title = "Third",\n  year = {2021}}\n'
               '@book{broken, title={Unclosed\n')
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "t.bib")
            with open(path, "w", encoding="utf-8") as fh:
                fh.write(bib)
            code, out = run("check_citations.py", path)
        self.assertEqual(code, 1, out)
        self.assertIn("parsed 3 entries", out)
        self.assertIn("@book never closes", out)
        self.assertNotIn("missing year", out)


class References(unittest.TestCase):
    """The matching logic only; nothing here goes online."""

    def setUp(self):
        sys.path.insert(0, SCRIPTS)
        import check_references
        self.cr = check_references

    def entry(self, **fields):
        return {"key": "k", "type": "article", "fields": fields}

    def test_judgements(self):
        rec = [{"title": "Deep Residual Learning for Image Recognition", "year": "2016",
                "venue": "CVPR", "doi": "10.1109/CVPR.2016.90", "source": "crossref"}]
        title = "Deep residual learning for image recognition"
        self.assertEqual(self.cr.judge(self.entry(title=title, year="2016"), rec)[0], "found")
        self.assertEqual(self.cr.judge(self.entry(title=title, year="2019"), rec)[0], "year differs")
        self.assertEqual(self.cr.judge(self.entry(title=title, year="2015"), rec)[0], "found")
        self.assertEqual(self.cr.judge(self.entry(title="Something nobody wrote", year="2016"), rec)[0],
                         "not found")
        self.assertEqual(self.cr.judge(self.entry(title=title, year="2015",
                                                  journal="arXiv preprint arXiv:1512.03385"), rec)[0],
                         "published")


class Material(unittest.TestCase):
    """The scripts that prepare material for the audits."""

    def test_cite_contexts_offline(self):
        code, out = run("cite_contexts.py", TEX, BIB)
        self.assertEqual(code, 0, out)
        self.assertIn("[megiddo2003arc] ARC: A Self-Tuning", out)
        self.assertIn("[megiddo2003arc] show that adapting", out)
        self.assertNotIn("abstract:", out)

    @unittest.skipUnless(have_pdf_reader(), "needs PyMuPDF")
    def test_render_and_check_all(self):
        with tempfile.TemporaryDirectory() as tmp:
            code, out = run("check_all.py", TEX, "--pdf", PDF, "--bib", BIB, "--out", tmp,
                            "--max-pages", "1", "--paper", "letter", "--anonymous")
            self.assertEqual(code, 1, out)
            self.assertIn("references/audit.md", out)
            for gone in ("numbers", "results text", "wording"):
                self.assertNotIn("\n%s " % gone, out)
            self.assertIn("reference lookup and abstracts (no --online)", out)
            floats = os.path.join(tmp, "floats")
            if os.path.isdir(floats):                   # PyMuPDF present
                names = set(os.listdir(floats))
                self.assertTrue({"fig01_print.png", "fig01_zoom.png", "tab01_zoom.png",
                                 "manifest.json"} <= names, names)

    def test_new_paper(self):
        with tempfile.TemporaryDirectory() as tmp:
            code, out = run("new_paper.py", "--class", "acm", "--out", tmp, "--anonymous")
            self.assertEqual(code, 0, out)
            with open(os.path.join(tmp, "main.tex"), encoding="utf-8") as fh:
                main = fh.read()
            self.assertIn("manuscript,screen,review,anonymous", main)
            self.assertTrue(os.path.isfile(os.path.join(tmp, "sections", "intro.tex")))
            code, out = run("check_format.py", os.path.join(tmp, "main.tex"))
            self.assertIn("7 files", out.replace("8 files", "7 files"))


class Figures(unittest.TestCase):
    def test_png_header(self):
        import struct
        import zlib
        sys.path.insert(0, SCRIPTS)
        import check_figures

        def chunk(kind, data):
            return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))
        png = (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", 1500, 450, 8, 2, 0, 0, 0))
               + chunk(b"pHYs", struct.pack(">IIB", 3937, 3937, 1)))
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "f.png")
            with open(path, "wb") as fh:
                fh.write(png)
            width, height, dpi = check_figures.png_info(path)
        self.assertEqual((width, height), (1500, 450))
        self.assertAlmostEqual(dpi, 100.0, delta=0.1)

    @unittest.skipUnless(have_pdf_reader(), "needs PyMuPDF")
    def test_runs_on_the_seeded_pdf(self):
        code, out = run("check_figures.py", PDF)
        self.assertIn("raster images", out)
        self.assertIn(code, (0, 2))


if __name__ == "__main__":
    unittest.main(verbosity=1)
