"""Track manuscript dependencies, evidence, citations and review milestones."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import sys
from tempfile import NamedTemporaryFile

import texsrc
from cite_contexts import contexts
from check_citations import parse

STAGES = ("design", "novelty", "evidence", "draft", "checks", "citations",
          "specialists", "impressions", "handover")
OPTIONAL = ("design", "novelty", "specialists", "impressions")   # stages a job may not have


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def save(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile("w", encoding="utf8", dir=path.parent, delete=False) as f:
        json.dump(data, f, indent=2, ensure_ascii=False, allow_nan=False)
        f.write("\n")
    os.replace(f.name, path)


def inventory(paper, bib, extras):
    paths = [paper, *extras]
    refs = []
    if bib:
        paths.append(bib)
    if paper.suffix.lower() == ".tex":
        source = texsrc.load(str(paper))
        if source.missing:
            raise ValueError("unresolved inputs: " + str(source.missing))
        paths.extend(paper.parent / n for n in source.files)
        entries = parse(bib.read_text(encoding="utf8"))[0] if bib else []
        fields = {e["key"]: e["fields"] for e in entries}
        for key, items in contexts(source).items():
            for where, sentence in items:
                info = fields.get(key, {})
                refs.append(dict(key=key, where=where, sentence=sentence, title=info.get("title", ""),
                                 doi=info.get("doi", ""), source="", locator="", support="pending"))
    files = {os.path.relpath(p, paper.parent): digest(p) for p in paths}
    return files, refs


def validate(data, root):
    pending = []
    seen = set()
    for claim in data["claims"]:
        key = claim["id"]
        if not isinstance(key, str) or not key.strip() or key in seen:
            raise ValueError("missing or duplicate claim id")
        seen.add(key)
        if claim.get("value") is None or claim["value"] == "" or not all(
                claim.get(k) for k in ("metric", "source", "locator", "conditions", "used_in")):
            raise ValueError("incomplete evidence row: " + key)
        if not isinstance(claim["used_in"], list):
            raise ValueError("used_in must be a list")
        path = root / claim["source"]
        if not path.is_file() or digest(path) != str(claim.get("sha256")).lower():
            pending.append(f"{key}: missing or changed source, recheck {claim['used_in']}")
        if claim.get("status") not in ("verified", "stated"):
            pending.append(key + ": verify evidence")
    for ref in data["citations"]:
        if not ref.get("locator") or not ref.get("source") or ref.get("support") != "supported":
            pending.append(f"{ref['key']} at {ref['where']}: inspect source")
    return pending


def main():
    texsrc.utf8_output()
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("paper", type=Path)
    ap.add_argument("--bib", type=Path)
    ap.add_argument("--track", nargs="+", type=Path, default=[])
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--done", choices=STAGES, nargs="+", default=[])
    ap.add_argument("--skip", choices=OPTIONAL, nargs="+", default=[],
                    help="stages this job does not have; needs --reason")
    ap.add_argument("--reason", default="", help="why the skipped stages do not apply")
    args = ap.parse_args()
    if args.skip and not args.reason.strip():
        raise ValueError("--skip needs --reason")
    files, refs = inventory(args.paper, args.bib, args.track)
    ledger = args.out / "ledger.json"
    state = args.out / "progress.json"
    data = json.loads(ledger.read_text(encoding="utf8")) if ledger.exists() else dict(claims=[], citations=refs)
    previous = json.loads(state.read_text(encoding="utf8")) if state.exists() else {}
    if previous and previous["paper"] != args.paper.name:
        raise ValueError("use a separate output directory for each paper")
    if args.paper.suffix.lower() == ".tex":
        # Retain audit decisions only for the same citation and surrounding text.
        for row in refs:
            for old in data["citations"]:
                if all(old.get(k) == row[k] for k in ("key", "where", "sentence", "title", "doi")):
                    row.update(old)
                    break
        data["citations"] = refs
    pending = validate(data, args.paper.parent)
    if not data["claims"]:
        pending.append("empty evidence ledger")
    for claim in data["claims"]:
        source_path = args.paper.parent / claim["source"]
        files["evidence:" + claim["id"]] = digest(source_path) if source_path.is_file() else None
    files["ledger.json (review)"] = hashlib.sha256(json.dumps(data, sort_keys=True).encode()).hexdigest()
    old = previous.get("files", {})
    changed = sorted(k for k in files.keys() | old.keys() if old.get(k) != files.get(k))
    done = set(previous.get("done", []))
    if changed:
        done.clear()
    if pending:
        done.difference_update(("handover", "evidence", "citations"))
    requested = set(args.done)
    if pending and requested.intersection(("handover", "evidence", "citations")):
        raise ValueError("resolve pending evidence and citations before marking these complete")
    done.update(requested)
    # a skipped stage is a fact about the job, not about a version: it survives changes
    skipped = {s: r for s, r in previous.get("skipped", {}).items() if s not in done}
    skipped.update({s: args.reason.strip() for s in args.skip if s not in done})
    remaining = [s for s in STAGES if s not in done and s not in skipped]
    progress = dict(paper=args.paper.name, files=files, changed=changed, done=sorted(done),
                    skipped=skipped, remaining=remaining, pending=pending)
    save(ledger, data)
    save(state, progress)
    print(json.dumps(dict(changed=changed, remaining=remaining, skipped=skipped, pending=pending), ensure_ascii=False))
    return 3 if pending else 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, ValueError, KeyError, TypeError) as exc:
        print("error:", exc, file=sys.stderr)
        sys.exit(2)
