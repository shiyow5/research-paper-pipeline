"""Regression and integration coverage. No network calls or external AI required."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "scripts"
SEED = ROOT / "examples" / "seeded-draft"
sys.path.insert(0, str(SCRIPTS))
import check_references as references
import panel
from research_state import digest, save


class Pipeline(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.out = self.root / "review"
        self.paper = self.root / "main.tex"
        self.paper.write_text(r"""\documentclass[conference]{IEEEtran}
\begin{document}\title{Test}\author{Anonymous}
\begin{abstract}A test.\end{abstract}
\end{document}""", encoding="utf8")

    def command(self, name, *args, expected=0):
        proc = subprocess.run([sys.executable, str(SCRIPTS / (name + ".py")), *map(str, args)],
                              capture_output=True, text=True, encoding="utf8", timeout=45)
        if expected is not None:
            self.assertEqual(proc.returncode, expected, proc.stdout + proc.stderr)
        return proc.stdout

    def read(self, name):
        return json.loads((self.out / name).read_text(encoding="utf8"))

    def test_invalid_options(self):
        for option in [("--max-pages", 8), ("--online",)]:
            self.command("check_all", self.paper, "--out", self.out, *option, expected=2)

    def test_acm_anonymous_and_second_author(self):
        self.command("new_paper", "--out", self.out, "--class", "acm", "--anonymous")
        self.command("check_format", self.out/"main.tex", "--anonymous")
        with self.paper.open("a", encoding="utf8") as f:
            f.write(r"\author{Real Name}")
        self.command("check_format", self.paper, "--anonymous", expected=1)

    def test_docx_and_japanese(self):
        doc = self.root / "test.docx"
        with ZipFile(doc, "w") as z:
            z.writestr("word/document.xml", """<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">
<w:body><w:p><w:r><w:t>世界</w:t></w:r><w:r><w:t>初</w:t></w:r></w:p>
<w:tbl><w:tr><w:tc><w:p><w:r><w:t>大幅に向上</w:t></w:r></w:p></w:tc></w:tr></w:tbl>
</w:body></w:document>""")
        self.command("check_all", doc, "--out", self.out)
        self.assertEqual((self.out / "manuscript.txt").read_text(encoding="utf8").split(), ["世界初", "大幅に向上"])
        self.assertEqual(self.read("summary.json")["state"], "PASS")
        self.assertTrue(self.read("summary.json")["skipped"])
        self.command("check_all", doc, "--out", self.out, "--anonymous", expected=2)

    def test_invalid_docx(self):
        doc = self.root / "bad.docx"
        doc.write_bytes(b"not a docx")
        self.command("check_all", doc, "--out", self.out, expected=2)
        self.assertEqual(self.read("summary.json")["state"], "ERROR")

    def test_missing_input_and_cycles(self):
        for target in ("main.tex", "absent.tex"):
            self.paper.write_text("\\input{" + target + "}", encoding="utf8")
            self.command("check_all", self.paper, "--out", self.out, expected=3)

    def test_panel_cli(self):
        args = ("panel", self.paper, "--out", self.out)
        form = json.loads(self.command(*args))
        payload = self.root/"readers.json"
        save(payload, form)
        self.command(*args, "--responses", payload, expected=3)
        form.update(responses=self.answers(), decision="accept")
        save(payload, form)
        self.assertIn("PASS", self.command(*args, "--responses", payload))
        self.command(*args, "--responses", payload, expected=3)

    def test_cached_reference(self):
        import check_citations
        self.assertNotEqual(check_citations.norm_title("東京大学"), check_citations.norm_title("京都大学"))
        bib = self.root / "refs.bib"
        bib.write_text("@article{k,title={日本語の研究},year={2025},doi={10.123/a}}", encoding="utf8")
        cache = self.root / "cache.json"
        save(cache, {"https://api.crossref.org/works/10.123/a":
                     {"message": {"title": ["日本語の研究"], "issued": {"date-parts": [[2025]]},
                                  "container-title": ["Example"], "DOI": "10.123/a"}}})
        self.assertIn("found", self.command("check_references", bib, "--cache", cache))

    def test_title_and_doi(self):
        self.assertLess(references.similarity("論文", "統計"), 0.9)
        entry = dict(fields=dict(title="論文", doi="10.123/a", year="2025"))
        record = dict(title="論文", doi="10.123/b", year="2025", venue="Workshop", source="fixture")
        self.assertEqual(references.judge(entry, [record])[0], "DOI differs")

    def test_state_and_evidence(self):
        log = self.root / "data.csv"
        log.write_text("10")
        args = ("research_state", self.paper, "--out", self.out)
        self.command(*args, expected=3)
        data = self.read("ledger.json")
        data["claims"].append(dict(id="c1", value=0, source=log.name, sha256=digest(log),
                                   locator="L1", metric="misses", conditions="test",
                                   used_in=["abstract"], status="verified"))
        save(self.out/"ledger.json", data)
        self.command(*args, "--done", "draft", "evidence")
        self.command(*args)
        self.assertIn("draft", self.read("progress.json")["done"])
        log.write_text("11")
        self.command(*args, expected=3)
        self.assertNotIn("evidence", self.read("progress.json")["done"])
        self.paper.write_text("Changed", encoding="utf8")
        self.command(*args, expected=3)
        self.assertFalse(self.read("progress.json")["done"])

    def test_stage_that_does_not_apply(self):
        args = ("research_state", self.paper, "--out", self.out)
        self.command(*args, "--skip", "novelty", expected=2)            # no reason given
        self.command(*args, "--skip", "novelty", "specialists", "--reason", "revision only", expected=3)
        state = self.read("progress.json")
        self.assertEqual(state["skipped"], {"novelty": "revision only", "specialists": "revision only"})
        self.assertNotIn("novelty", state["remaining"])
        self.paper.write_text("Changed", encoding="utf8")
        self.command(*args, expected=3)
        self.assertIn("novelty", self.read("progress.json")["skipped"])

    def test_settled_decisions(self):
        bib = self.root / "refs.bib"
        bib.write_text("@article{ppo,author={A},title={Proximal Methods},journal={arXiv preprint "
                       "arXiv:1707.06347},year={2017}}\n@inproceedings{ws,author={B},title={A Workshop "
                       "Paper},booktitle={Proc. Workshop},year={2018}}", encoding="utf8")
        first = self.command("check_citations", bib)
        self.assertIn("ppo\n  -> look each one up", first)
        self.assertIn("check the rest): ws", first)
        notes = self.root / "settled.json"
        save(notes, {"ppo": {"preprint": "never published elsewhere"}, "ws": {"pages": "no page numbers"},
                     "old": {"year": "removed entry"}})
        out = self.command("check_citations", bib, "--settled", notes)
        self.assertNotIn("look each one up", out)
        self.assertNotIn("check the rest", out)
        self.assertIn("preprint: never published elsewhere", out)
        self.assertIn("remove from the file: old", out)
        save(notes, {"ppo": {"anything": "x"}})
        self.command("check_citations", bib, "--settled", notes, expected=2)
        # the runner picks the file up from --out and drops reports that are not from this run
        self.out.mkdir()
        save(self.out / "settled.json", {"ppo": {"preprint": "never published elsewhere"}})
        (self.out / "check_references.txt").write_text("from an earlier run", encoding="utf8")
        out = self.command("check_all", self.paper, "--bib", bib, "--out", self.out, expected=None)
        self.assertIn("check_references.txt", out)
        self.assertFalse((self.out / "check_references.txt").exists())
        self.assertIn("never published elsewhere", (self.out / "check_citations.txt").read_text(encoding="utf8"))
        self.assertEqual(self.read("summary.json")["lookups_incomplete"], [])

    def test_quotes_against_the_paper(self):
        paper = self.root / "paper.txt"
        paper.write_text("The hit rate rose by 4.2 points in the four win-\ndows after the "
                         "start-up phase, and \u201cstayed\u201d there [3]. Nothing else changed in the setup.",
                         encoding="utf8")
        response = self.root / "RESPONSE.md"
        response.write_text('> **R1.1** *"The authors never say when the hit rate rose at all."*\n>\n'
                            '> The word "simulated" stays. So does \u201cstayed\u201d, as the log has it.\n'
                            '> We now write: "The hit rate rose by 4.2 points in the four windows\n'
                            '> after the start-up phase, and ... Nothing else changed in the setup."\n',
                            encoding="utf8")
        out = self.command("check_quotes", response, paper)
        self.assertIn("1 quoted passage of 8 words or more: 1 in the paper, 0 not", out)
        paper.write_text("We do not know whether the two layers are wide or narrow, how the\nTABLE I\n"
                         "RESULTS OF THE STUDY\naction distribution is formed, or what an epoch covers.",
                         encoding="utf8")
        response.write_text('It says: "whether the two layers are wide or narrow, how the action '
                            'distribution is formed, or what an epoch covers."', encoding="utf8")
        self.assertIn("1 in the paper, 0 not", self.command("check_quotes", response, paper))
        paper.write_text("The hit rate rose by 4.2 points in the four windows after the start-up phase.",
                         encoding="utf8")
        response.write_text('We now write: "The hit rate rose by 4.5 points in the four windows after '
                            'the start-up phase."', encoding="utf8")
        out = self.command("check_quotes", response, paper, expected=1)
        self.assertIn("NOT IN THE PAPER", out)
        self.assertIn("4.2 points", out)                    # the closest passage is shown

    def test_citation_inventory(self):
        self.command("research_state", SEED/"paper.tex", "--bib", SEED/"refs.bib",
                     "--out", self.out, expected=3)
        refs = self.read("ledger.json")["citations"]
        self.assertEqual(len(refs), 7)
        self.assertTrue(all(r["sentence"] and r["support"] == "pending" for r in refs))

    def answers(self, n=3):
        return [dict(session=str(i), model="fixture", version="1", score=3, section="Abstract",
                     quote="A test.", reason="direct", naturalness="plain", clarity="clear",
                     specificity="low") for i in range(n)]

    def test_panel_invalid(self):
        for key, value in [("score", True), ("score", 4), ("score", "3"), ("score", -1),
                           ("reason", ""), ("quote", "absent"), ("session", "1"), ("model", None)]:
            rows = self.answers()
            rows[0][key] = value
            with self.assertRaises(ValueError):
                panel.validate("A test.", rows, "impressions", 3, set())
        with self.assertRaises(ValueError):
            panel.validate("A test.", self.answers(2), "impressions", 3, set())

    def test_panel_history(self):
        path = self.out / "IMPRESSIONS.json"
        rows = self.answers()
        rows[1]["score"] = 2
        payload = dict(responses=rows, sha256=digest(self.paper), decision="revise")
        self.assertEqual(panel.record(path, self.paper, payload, "impressions", 3), "REVISE")
        with self.assertRaises(ValueError):
            panel.record(path, self.paper, payload, "impressions", 3)
        self.paper.write_text("A test. Revised.", encoding="utf8")
        with self.assertRaises(ValueError):
            panel.record(path, self.paper, payload, "impressions", 3)
        payload["sha256"] = digest(self.paper)
        with self.assertRaises(ValueError):
            panel.record(path, self.paper, payload, "impressions", 3)
        payload.update(responses=self.answers(6)[3:], decision="accept")
        self.assertEqual(panel.record(path, self.paper, payload, "impressions", 3), "PASS")
        self.assertEqual(self.read(path.name)[1]["repeated_quotes"], 2)

    def test_specialists(self):
        rows = self.answers(6)
        for row, role in zip(rows, panel.ROLES):
            row.update(role=role, action="clarify", strength="brief", recommendation="revise", confidence="low")
        self.assertEqual(panel.validate("A test.", rows, "specialists", 6, set()), 1)
        rows[1]["role"] = rows[0]["role"]
        with self.assertRaises(ValueError):
            panel.validate("A test.", rows, "specialists", 6, set())


class Lookup(unittest.TestCase):
    """The reference lookup, with the network replaced by canned answers."""

    def setUp(self):
        self.saved = references.fetch
        references.CACHE.update(path=None, data={})
        references.DOWN.clear()
        self.key = references.os.environ.pop("OPENALEX_API_KEY", None)

    def tearDown(self):
        references.fetch = self.saved
        if self.key is not None:
            references.os.environ["OPENALEX_API_KEY"] = self.key

    def entry(self, **fields):
        return {"key": "k", "type": "article", "fields": fields}

    def serve(self, table):
        def fake(url, timeout=25, raw=False, missing_ok=False):
            for part, answer in table:
                if part in url:
                    if isinstance(answer, Exception):
                        raise answer
                    return answer
            raise AssertionError("unexpected request " + url)
        references.fetch = fake

    def test_escaped_doi_is_looked_up_exactly(self):
        self.serve([("works/10.1000/example-chapter_3", {"message": {
            "title": ["Example: A Chapter Whose DOI Has an Underscore"],
            "DOI": "10.1000/example-chapter_3", "issued": {"date-parts": [[2019]]},
            "container-title": ["CCIS"]}})])
        e = self.entry(title="{Example}: A Chapter Whose DOI Has an Underscore",
                       doi="10.1000/example-chapter\\_3", year="2019")
        records, answered, refused = references.lookup(
            e, enough=lambda rs: references.judge(e, rs)[0] == "found")
        self.assertEqual(references.judge(e, records)[0], "found")
        self.assertEqual((answered, refused), (["crossref (DOI)"], []))

    def test_one_refusing_index_does_not_lose_the_others(self):
        import urllib.error
        feed = ("<feed><entry><title>Proximal Policy Optimization Algorithms</title>"
                "<published>2017-07-20</published><summary>We propose</summary></entry></feed>")
        self.serve([("api.crossref.org", {"message": {"items": []}}),
                    ("semanticscholar", urllib.error.URLError("429")), ("export.arxiv.org", feed),
                    ("openalex", {"results": []})])
        e = self.entry(title="Proximal Policy Optimization Algorithms", year="2017",
                       journal="arXiv preprint arXiv:1707.06347")
        records, answered, refused = references.lookup(e)
        self.assertEqual(references.judge(e, records)[0], "found")
        self.assertIn("arxiv (id)", answered)
        self.assertEqual(len(refused), 1)
        self.assertEqual(references.abstract_for(e)[0], "We propose")

    def test_absent_needs_two_answers(self):
        self.serve([("api.crossref.org", {"message": {"items": []}}), ("semanticscholar", None),
                    ("export.arxiv.org", "<feed></feed>")])
        records, answered, _ = references.lookup(self.entry(title="A paper nobody wrote", year="2024"))
        self.assertEqual(records, [])
        self.assertGreaterEqual(len(answered), 2)

    def test_absence_is_not_declared_without_a_broad_index(self):
        import urllib.error
        refusing = [("api.crossref.org", {"message": {"items": []}}),
                    ("semanticscholar", urllib.error.URLError("429")), ("export.arxiv.org", "<feed></feed>")]
        self.serve(refusing + [("openalex", urllib.error.URLError("429"))])
        status, detail = references.decide(self.entry(title="Learning Relaxed Belady", year="2020"))
        self.assertEqual(status, "unverified")
        self.serve(refusing + [("openalex", {"results": []})])      # the other broad index answers
        self.assertEqual(references.decide(self.entry(title="Learning Relaxed Belady", year="2020"))[0],
                         "not found")
        self.serve([("api.crossref.org", {"message": {"items": []}}), ("semanticscholar", None),
                    ("export.arxiv.org", "<feed></feed>")])
        self.assertEqual(references.decide(self.entry(title="A paper nobody wrote", year="2024"))[0], "not found")

    def test_openalex_stands_in_and_gives_abstract_and_link(self):
        import urllib.error
        work = {"title": "Driving Cache Replacement with ML-based LeCaR", "publication_year": 2018,
                "doi": None, "primary_location": {"source": {"display_name": "HotStorage"}},
                "abstract_inverted_index": {"caches": [1], "Small": [0], "matter": [2]},
                "open_access": {"oa_url": "https://example.org/lecar.pdf"}}
        self.serve([("api.crossref.org", {"message": {"items": []}}),
                    ("semanticscholar", urllib.error.URLError("429")),
                    ("export.arxiv.org", "<feed></feed>"), ("openalex", {"results": [work]})])
        e = self.entry(title="Driving Cache Replacement with {ML}-based {LeCaR}", year="2018")
        self.assertEqual(references.decide(e)[0], "found")
        self.assertEqual(references.source_for(e),
                         ("Small caches matter", "openalex", "https://example.org/lecar.pdf"))
        # with Semantic Scholar answering, the keyless allowance is not spent
        self.serve([("api.crossref.org", {"message": {"items": []}}), ("semanticscholar", None),
                    ("export.arxiv.org", "<feed></feed>")])
        self.assertNotIn("openalex", references.lookup(e)[1])

    def test_link_falls_back_to_the_entry(self):
        self.assertEqual(references.link_for(self.entry(title="t", doi="10.1000/a\\_b")),
                         "https://doi.org/10.1000/a_b")
        self.assertEqual(references.link_for(self.entry(title="t", journal="arXiv preprint arXiv:1707.06347")),
                         "https://arxiv.org/abs/1707.06347")
        self.assertEqual(references.link_for(self.entry(title="t")), "")

    def test_a_refusal_at_random_is_asked_again_at_once(self):
        import io
        import urllib.error
        references.fetch = self.saved
        calls = []

        def opener(req, timeout=0):
            calls.append(req.full_url)
            if len(calls) < 4:
                raise urllib.error.HTTPError(req.full_url, 429, "Too Many Requests", None, None)
            return io.BytesIO(b'{"data": []}')
        saved = references.urllib.request.urlopen, dict(references.PACE)
        references.urllib.request.urlopen = opener
        references.PACE.update({h: 0 for h in references.PACE})
        try:
            url = "https://api.semanticscholar.org/graph/v1/paper/search/match?query=x&api_key=SECRET"
            self.assertEqual(references.fetch(url), {"data": []})
        finally:
            references.urllib.request.urlopen = saved[0]
            references.PACE.update(saved[1])
        self.assertEqual(len(calls), 4)
        self.assertFalse(any("SECRET" in k for k in references.CACHE["data"]))

    def test_arxiv_identifier_forms(self):
        for fields, expected in (({"eprint": "1707.06347v2"}, "1707.06347"),
                                 ({"journal": "arXiv preprint arXiv:1412.6980"}, "1412.6980"),
                                 ({"url": "https://arxiv.org/abs/2005.14165"}, "2005.14165"),
                                 ({"journal": "Neural Computation", "volume": "9"}, "")):
            self.assertEqual(references.arxiv_id(self.entry(title="t", **fields)), expected)
