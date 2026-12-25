#!/usr/bin/env python3
"""Look every bibliography entry up in public indexes: does it exist, and as cited?

Usage:
    python3 check_references.py refs.bib
    python3 check_references.py refs.bib --only kingma2014adam song2020lrb

This script goes online. For each entry it asks, in turn: Crossref by DOI when
the entry has one; arXiv by identifier when it has one; Crossref by title and
Semantic Scholar by title; arXiv by title. Only the title and identifiers
already in the entry are sent. It stops
as soon as the entry is confirmed, and compares what came back with the entry:

  found          a record with the same title; check the displayed venue against your entry
  year differs   the index has the work under another year
  published      the entry cites a preprint, and the index lists a version in
                 a journal or proceedings
  not found      no record with a matching title in either index

An entry is called "not found" only when at least two indexes answered, one of
them an index that covers venues without DOIs (Semantic Scholar or OpenAlex),
and none had it; otherwise it is "unverified". Requests are paced per service.
Without a key Semantic Scholar refuses at random, so it is asked again at once,
up to twelve times; when it still does not answer, OpenAlex is asked instead
(about a hundred searches a day without a key). Set S2_API_KEY or
OPENALEX_API_KEY to use a key of your own.

--settled FILE names decisions already taken, as {key: {topic: reason}} with the
topics "year", "preprint" and "not found": such an entry is listed as settled,
with the reason, instead of being raised again on every run.

"Not found" is not proof that a reference is invented: books, theses, web
pages and some venues are not indexed. It means: open the source yourself.
The index's venue name is shown for you to compare; it is often abbreviated or
wrong, so a different venue is not counted as an error. A network failure is
reported as "unverified", never as a pass. --cache FILE makes reruns instant.
An entry with a doi field is looked up by DOI first, which is exact. Standard
library only. Exit status: 1 if any entry is not found or differs; 3 if some
entries could not be looked up, so the run is incomplete.
"""

import argparse
import difflib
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
from check_citations import load_settled, parse  # noqa: E402

AGENT = "research-paper-pipeline reference check (python urllib)"
PREPRINT = re.compile(r"arxiv|corr\b|preprint|biorxiv|ssrn", re.I)


def norm(title):
    title = re.sub(r"\\[a-zA-Z]+\s*|[{}$\\]", "", title)
    return re.sub(r"[\W_]", " ", title.lower()).split()


def similarity(a, b):
    left, right = norm(a), norm(b)
    if not left or not right:
        return 0.0
    x, y = " ".join(left), " ".join(right)     # an index may store "Title" apart from ": subtitle"
    if min(len(x), len(y)) >= 6 and (x.startswith(y) or y.startswith(x)):
        return 1.0
    return difflib.SequenceMatcher(None, " ".join(left), " ".join(right)).ratio()


CACHE = {"path": None, "data": {}}
DOWN = set()
LAST = {}
# seconds to leave between two requests to one host, and the waits after a refusal
PACE = {"api.crossref.org": 1.0, "api.semanticscholar.org": 1.2, "export.arxiv.org": 3.0,
        "api.openalex.org": 1.0}
RETRY = (6, 20)
# Without a key Semantic Scholar shares one allowance among all its callers and refuses
# at random: waiting longer does not help, asking again does.
QUICK = {"api.semanticscholar.org": (0,) * 11}
BROAD = ("semantic scholar", "openalex")       # indexes that also cover venues without DOIs
PASSES = 2                                      # how often to come back to entries left unsettled
COOL_DOWN = 20                                  # seconds before the second pass


def use_cache(path):
    """Remember answers in a file, so that a rerun does not ask the indexes again."""
    CACHE["path"] = path
    try:
        with open(path, encoding="utf-8") as fh:
            CACHE["data"] = json.load(fh)
    except (OSError, ValueError):
        CACHE["data"] = {}


def remember(url, data):
    CACHE["data"][url] = data
    if CACHE["path"]:
        try:
            with open(CACHE["path"], "w", encoding="utf-8") as fh:
                json.dump(CACHE["data"], fh)
        except OSError:
            pass


def fetch(url, timeout=25, raw=False, missing_ok=False):
    """GET a document, from the cache if present. JSON unless raw. Paces and retries per host.

    A 404 returns None when missing_ok is set: for a lookup by identifier, "no such
    record" is an answer, not a failure.
    """
    name = re.sub(r"[?&]api_key=[^&]*", "", url)        # a key is never written to the cache
    if name in CACHE["data"]:
        return CACHE["data"][name]
    host = urllib.parse.urlparse(url).netloc
    waits = QUICK.get(host, RETRY)
    if host in DOWN:
        raise urllib.error.URLError("%s is refusing requests; skipped for the rest of this run" % host)
    headers = {"User-Agent": AGENT, "Accept": "*/*" if raw else "application/json"}
    if host == "api.semanticscholar.org" and os.environ.get("S2_API_KEY"):
        headers["x-api-key"] = os.environ["S2_API_KEY"]
    req = urllib.request.Request(url, headers=headers)
    for attempt in range(len(waits) + 1):
        pause = PACE.get(host, 1.0) - (time.time() - LAST.get(host, 0))
        if pause > 0:
            time.sleep(pause)
        try:
            LAST[host] = time.time()
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                text = resp.read().decode("utf-8", "replace")
            data = text if raw else json.loads(text)
            break
        except urllib.error.HTTPError as exc:
            if exc.code == 404 and missing_ok:
                data = None
                break
            if exc.code not in (429, 500, 502, 503, 504):
                raise
            if attempt == len(waits):
                DOWN.add(host)                         # stop asking a host that keeps saying no
                raise
            wait = exc.headers.get("Retry-After") if exc.headers else None
            time.sleep(min(float(wait), 60) if wait and wait.isdigit() else waits[attempt])
        except (urllib.error.URLError, TimeoutError, OSError):
            if attempt == len(waits):
                raise
            time.sleep(waits[attempt])
    remember(name, data)
    return data


def record(title, year, venue, doi, source, abstract="", pdf=""):
    return {"title": title or "", "year": str(year or ""), "venue": venue or "",
            "doi": (doi or "").replace("https://doi.org/", ""), "source": source,
            "abstract": " ".join((abstract or "").split()), "pdf": pdf or ""}


def crossref(title, author=""):
    url = ("https://api.crossref.org/works?rows=5&select=title,issued,container-title,DOI,type,abstract"
           "&query.bibliographic=" + urllib.parse.quote(" ".join(norm(title))))
    if author:
        url += "&query.author=" + urllib.parse.quote(author)
    out = []
    for it in fetch(url).get("message", {}).get("items", []) or []:
        parts = (it.get("issued", {}).get("date-parts") or [[None]])[0]
        out.append(record((it.get("title") or [""])[0], parts[0], (it.get("container-title") or [""])[0],
                          it.get("DOI", ""), "crossref", re.sub(r"<[^>]+>", " ", it.get("abstract", ""))))
    return out


def by_doi(doi):
    """The Crossref record for a DOI, as a one-element list, or [] if Crossref has none."""
    doi = clean_doi(doi)
    data = fetch("https://api.crossref.org/works/" + urllib.parse.quote(doi), missing_ok=True)
    if not data:
        return []
    it = data.get("message", {})
    parts = (it.get("issued", {}).get("date-parts") or [[None]])[0]
    return [record((it.get("title") or [""])[0], parts[0], (it.get("container-title") or [""])[0],
                   it.get("DOI", ""), "crossref, by DOI", re.sub(r"<[^>]+>", " ", it.get("abstract", "")))]


def semantic_scholar(title):
    """The closest title match in Semantic Scholar, which also covers venues without DOIs."""
    url = ("https://api.semanticscholar.org/graph/v1/paper/search/match?fields=title,year,venue,abstract,"
           "externalIds,publicationVenue,openAccessPdf,url&query=" + urllib.parse.quote(" ".join(norm(title))))
    data = fetch(url, missing_ok=True)                 # 404 here means "no paper with this title"
    out = []
    for it in (data or {}).get("data", []) or []:
        venue = it.get("venue") or ((it.get("publicationVenue") or {}).get("name") or "")
        ids = it.get("externalIds") or {}
        if not venue and ids.get("ArXiv"):
            venue = "arXiv"
        out.append(record(it.get("title"), it.get("year"), venue, ids.get("DOI", ""),
                          "semantic scholar", it.get("abstract") or "",
                          (it.get("openAccessPdf") or {}).get("url") or it.get("url")))
    return out


ARXIV_ID = re.compile(r"(?:arxiv[:/ ]\s*|abs/)?(\d{4}\.\d{4,5})(?:v\d+)?|\b([a-z-]+(?:\.[A-Z]{2})?/\d{7})\b", re.I)


def arxiv_id(entry):
    """The arXiv identifier an entry carries in any of its fields, or ''."""
    f = entry["fields"]
    if f.get("eprint") and re.fullmatch(r"\d{4}\.\d{4,5}(?:v\d+)?|[a-z-]+(?:\.[A-Z]{2})?/\d{7}", f["eprint"].strip()):
        return re.sub(r"v\d+$", "", f["eprint"].strip())
    blob = " ".join(f.get(k, "") for k in ("journal", "howpublished", "note", "url", "doi", "eprint", "volume"))
    if not re.search(r"arxiv", blob, re.I):
        return ""
    m = ARXIV_ID.search(blob)
    return (m.group(1) or m.group(2)) if m else ""


def arxiv(query):
    """Records from the arXiv API. query is 'id_list=...' or 'search_query=...'."""
    text = fetch("https://export.arxiv.org/api/query?max_results=3&" + query, raw=True)
    out = []
    for block in re.findall(r"<entry>(.*?)</entry>", text, re.S):
        def tag(name):
            m = re.search(r"<%s[^>]*>(.*?)</%s>" % (name, name), block, re.S)
            return " ".join(m.group(1).split()) if m else ""
        title = tag("title")
        if not title or title.lower() == "error":
            continue
        journal = tag("arxiv:journal_ref")
        out.append(record(title, tag("published")[:4], "arXiv", tag("arxiv:doi"), "arxiv", tag("summary"),
                          tag("id")))
        if journal:                                    # the authors recorded where it was published
            year = re.search(r"(19|20)\d\d", journal)
            out.append(record(title, year.group() if year else "", journal, tag("arxiv:doi"),
                              "arxiv journal_ref", tag("summary")))
    return out


def openalex(title):
    """The closest titles in OpenAlex.

    Without OPENALEX_API_KEY it allows about a hundred searches a day for one address,
    so lookup() then asks it only for entries that Semantic Scholar did not answer.
    """
    url = ("https://api.openalex.org/works?per-page=5&select=title,publication_year,primary_location,doi,"
           "abstract_inverted_index,open_access&filter=title.search:"
           + urllib.parse.quote(" ".join(norm(title))))
    if os.environ.get("OPENALEX_API_KEY"):
        url += "&api_key=" + urllib.parse.quote(os.environ["OPENALEX_API_KEY"])
    out = []
    for it in fetch(url).get("results", []) or []:
        source = ((it.get("primary_location") or {}).get("source") or {})
        placed = sorted((pos, word) for word, where in (it.get("abstract_inverted_index") or {}).items()
                        for pos in where)
        out.append(record(it.get("title"), it.get("publication_year"), source.get("display_name"),
                          it.get("doi"), "openalex", " ".join(word for _, word in placed),
                          (it.get("open_access") or {}).get("oa_url")))
    return out


def lookup(entry, enough=None):
    """Ask each index in turn. Returns (records, answered, refused).

    answered lists the indexes that replied, whether or not they had the work;
    refused lists those that failed. enough(records) may stop the search early.
    """
    title = entry["fields"].get("title", "")
    doi = clean_doi(entry["fields"].get("doi", ""))
    aid = arxiv_id(entry)
    steps = []
    if doi and not doi.lower().startswith("10.48550"):
        steps.append(("crossref (DOI)", lambda: by_doi(doi)))
    if aid:
        steps.append(("arxiv (id)", lambda: arxiv("id_list=" + urllib.parse.quote(aid))))
    steps.append(("crossref", lambda: crossref(title)))
    steps.append(("semantic scholar", lambda: semantic_scholar(title)))
    if not aid:
        steps.append(("arxiv (title)", lambda: arxiv("search_query=" + urllib.parse.quote(
            'ti:"%s"' % " ".join(norm(title))))))
    steps.append(("openalex", lambda: openalex(title)))
    records, answered, refused = [], [], []
    for name, call in steps:
        if (name == "openalex" and "semantic scholar" in answered
                and not os.environ.get("OPENALEX_API_KEY")):
            continue                                   # keep the keyless allowance for when it is needed
        try:
            records += call()
            answered.append(name)
        except (urllib.error.URLError, OSError, ValueError) as exc:
            refused.append("%s: %s" % (name, str(getattr(exc, "reason", exc))[:40]))
        if enough and enough(records):
            break
    return records, answered, refused


def link_for(entry, records=()):
    """Where to open the source: an open copy or the page an index listed, else what the entry names."""
    fields = entry["fields"]
    title = fields.get("title", "")
    for r in records:
        if r.get("pdf") and similarity(title, r["title"]) >= 0.9:
            return r["pdf"]
    if fields.get("url"):
        return re.sub(r"\\url|\\|[{}\s]", "", fields["url"])
    if arxiv_id(entry):
        return "https://arxiv.org/abs/" + arxiv_id(entry)
    doi = clean_doi(fields.get("doi", ""))
    return "https://doi.org/" + doi if doi else ""


def source_for(entry):
    """(abstract, where it came from, link to the full text). Raises if no index answered."""
    title = entry["fields"].get("title", "")
    records, answered, refused = lookup(
        entry, enough=lambda rs: any(r["abstract"] and similarity(title, r["title"]) >= 0.9 for r in rs))
    link = link_for(entry, records)
    for r in records:
        if r["abstract"] and similarity(title, r["title"]) >= 0.9:
            return r["abstract"], r["source"], link
    if not answered:
        raise urllib.error.URLError("no index answered (%s)" % "; ".join(refused))
    return "", "asked " + ", ".join(answered), link


def abstract_for(entry):
    """(abstract, where it came from) for an entry, or ('', note). Raises if no index answered."""
    return source_for(entry)[:2]


def clean_doi(text):
    """A DOI as the registry writes it: no resolver prefix, no LaTeX escapes, lower case."""
    text = re.sub(r"^https?://(?:dx\.)?doi\.org/", "", text.strip())
    return re.sub(r"\\|[{}\s]", "", text).lower()


TOPIC = {"not found": "not found", "year differs": "year", "published": "preprint"}


def is_preprint(record):
    return bool(PREPRINT.search(record["venue"])) or record["doi"].lower().startswith("10.48550")


def cites_preprint(entry):
    return bool(PREPRINT.search(" ".join(entry["fields"].get(f, "") for f in (
        "journal", "booktitle", "note", "eprint", "archiveprefix", "eprinttype", "howpublished"))))


def judge(entry, records, threshold=0.9):
    """Return (status, detail) for one entry given candidate records."""
    title = entry["fields"].get("title", "")
    same = [r for r in records if similarity(title, r["title"]) >= threshold]
    if not same:
        return "not found", ""
    doi = clean_doi(entry["fields"].get("doi", ""))
    if doi and not cites_preprint(entry):
        matching = [r for r in same if r["doi"].lower() == doi]
        if not matching and any(r["doi"] for r in same):
            return "DOI differs", "verify the DOI against the publisher record"
        same = matching or same                        # records without a DOI cannot contradict it
    cited_year = re.sub(r"\D", "", entry["fields"].get("year", ""))[:4]
    cited_venue = " ".join(entry["fields"].get(f, "") for f in ("journal", "booktitle", "note", "eprint"))
    archival = [r for r in same if not is_preprint(r) and r["venue"]]
    if PREPRINT.search(cited_venue) and archival:
        r = archival[0]
        return "published", "%s %s%s" % (r["venue"], r["year"], " doi:" + r["doi"] if r["doi"] else "")
    years = {r["year"] for r in same if r["year"]}
    exact = [r for r in (archival or same) if r["year"] == cited_year]
    best = (exact or archival or same)[0]
    where = "%s %s (%s)" % (best["venue"] or "no venue listed", best["year"], best["source"])
    near = [y for y in years if y.isdigit() and cited_year.isdigit() and abs(int(y) - int(cited_year)) == 1]
    if cited_year and years and cited_year not in years and near:
        return "found", "%s; indexed under %s, cited as %s (preprint and published years often differ)" % (
            where, "/".join(sorted(years)), cited_year)
    if cited_year and years and cited_year not in years:
        return "year differs", "cited %s; index has %s; %s" % (cited_year, "/".join(sorted(years)), where)
    return "found", where


def decide(entry):
    """(status, detail) for one entry. "not found" needs a broad index among the answers."""
    title = entry["fields"].get("title", "")
    if not title:
        return "no title", ""
    settled = lambda rs: judge(entry, rs)[0] == "found" and not cites_preprint(entry)
    records, answered, refused = lookup(entry, enough=settled)
    status, detail = judge(entry, records)
    if status == "not found":
        if len(answered) >= 2 and any(a in BROAD for a in answered):
            return status, "no match in " + ", ".join(answered)
        # Crossref and arXiv alone miss whole venues: without a broad index, absence proves nothing
        return "unverified", "answered: %s; failed: %s" % (", ".join(answered) or "none",
                                                           "; ".join(refused) or "none")
    if status == "found" and cites_preprint(entry) and any(a in BROAD for a in answered):
        detail += "; no published version listed"
    if refused:
        detail += "  [not asked: %s]" % "; ".join(r.split(":")[0] for r in refused)
    return status, detail


def main():
    texsrc.utf8_output()
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("bib")
    ap.add_argument("--only", nargs="+", metavar="KEY", help="check only these keys")
    ap.add_argument("--cache", metavar="FILE",
                    help="keep the indexes' answers in this file and reuse them on later runs")
    ap.add_argument("--settled", metavar="FILE",
                    help="JSON of decisions already taken: {key: {topic: reason}}")
    args = ap.parse_args()
    try:
        with open(args.bib, encoding="utf-8", errors="replace") as fh:
            entries, _ = parse(fh.read())
        settled = load_settled(args.settled)
    except OSError as exc:
        print("error: cannot read %s: %s" % (exc.filename or args.bib, exc.strerror), file=sys.stderr)
        return 2
    except ValueError as exc:
        print("error: %s" % exc, file=sys.stderr)
        return 2
    if args.cache:
        use_cache(args.cache)
    if args.only:
        entries = [e for e in entries if e["key"] in set(args.only)]
    print("looking up %d entries at Crossref, Semantic Scholar and arXiv, and at OpenAlex when "
          "Semantic Scholar\ndoes not answer (titles and supplied identifiers are sent)\n" % len(entries))

    results = {}
    pending = list(entries)
    for attempt in range(PASSES):
        if attempt and pending:
            print("  ... %d entr%s unsettled; asking once more in %d s"
                  % (len(pending), "y" if len(pending) == 1 else "ies", COOL_DOWN), flush=True)
            time.sleep(COOL_DOWN)
            DOWN.clear()
        for e in pending:
            results[e["key"]] = decide(e)
        pending = [e for e in pending if results[e["key"]][0] == "unverified"]
        if not pending:
            break

    counts, failed, review = {}, False, 0
    for e in entries:
        status, detail = results[e["key"]]
        topic = TOPIC.get(status) or ("year" if "indexed under" in detail else "")
        reason = settled.get(e["key"], {}).get(topic)
        if reason:
            status, detail = "settled", "%s: %s" % (topic, reason)
        elif status == "published" or "indexed under" in detail:
            review += 1
        counts[status] = counts.get(status, 0) + 1
        failed = failed or status in ("not found", "year differs", "no title", "DOI differs")
        print("  %-13s %-28s %s" % (status, e["key"][:28], detail))

    print("\n" + "   ".join("%s: %d" % kv for kv in sorted(counts.items())))
    print("to review: %d (a published version exists, or the index has another year)" % review)
    if counts.get("not found"):
        print("not found means not indexed under this title: open each source before citing it.")
    if counts.get("unverified"):
        print("unverified: fewer than two indexes answered for these entries%s. Run again later; "
              "answers already received are kept when --cache is given."
              % (" (%s refused requests)" % ", ".join(sorted(DOWN)) if DOWN else ""))
    return 3 if counts.get("unverified") or not entries else int(failed)


if __name__ == "__main__":
    sys.exit(main())
