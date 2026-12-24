"""Validate and archive fresh-reader results. The host launches the readers."""
import argparse
import json
from pathlib import Path
import sys

from research_state import digest, save
import texsrc

ROLES = ("novelty", "methods", "experiments", "literature", "writing", "reproducibility")
FIELDS = ("session", "model", "version", "quote", "section", "reason")
AXES = ("naturalness", "clarity", "specificity")


def validate(text, answers, mode, size, used):
    if not isinstance(answers, list) or len(answers) != size or size < 3:
        raise ValueError(f"expected {size} responses")
    roles = set()
    sessions = set(used)
    for row in answers:
        if not isinstance(row, dict):
            raise ValueError("response must be an object")
        fields = FIELDS + (AXES if mode == "impressions" else
                           ("role", "strength", "action", "recommendation", "confidence"))
        for field in fields:
            if not isinstance(row.get(field), str) or not row[field].strip():
                raise ValueError("missing text field: " + field)
        session = row["session"].strip()
        if session in sessions:
            raise ValueError("duplicate or reused session " + session)
        sessions.add(session)
        if row["quote"] not in text:
            raise ValueError("quotation absent from snapshot: " + session)
        if mode == "impressions":
            if type(row.get("score")) is not int or row["score"] not in range(4):
                raise ValueError("score must be an integer 0 through 3")
        else:
            roles.add(row["role"])
    if mode == "specialists" and roles != set(ROLES):
        raise ValueError("need exactly one reviewer per role")
    return len({r["quote"].strip() for r in answers})


def record(path, paper, payload, mode, size):
    history = json.loads(path.read_text(encoding="utf8")) if path.exists() else []
    sha = digest(paper)
    if payload["sha256"] != sha:
        raise ValueError("responses refer to a different snapshot")
    if any(item["sha256"] == sha for item in history):
        raise ValueError("already reviewed this version, do not resample")
    rows = payload["responses"]
    used = {row["session"].strip() for item in history for row in item["responses"]}
    if history and size != len(history[0]["responses"]):
        raise ValueError("panel size changed")
    unique = validate(paper.read_text(encoding="utf-8-sig"), rows, mode, size, used)
    if not isinstance(payload.get("decision"), str) or not payload["decision"].strip():
        raise ValueError("missing editorial decision")
    result = "REVIEW_REQUIRED"
    if mode == "impressions":
        result = "PASS" if all(r["score"] == 3 for r in rows) else "REVISE"
    item = dict(sha256=sha, responses=rows, decision=payload["decision"], state=result,
                unique_quotes=unique, repeated_quotes=size-unique,
                distinct_models=len({(r["model"], r["version"]) for r in rows}))
    if mode == "impressions":
        item["score_range"] = [min(r["score"] for r in rows), max(r["score"] for r in rows)]
    history.append(item)
    save(path, history)
    lines = ["# " + mode.title(), ""]
    for i, entry in enumerate(history, 1):
        lines.extend([f"## Round {i} — {entry['state']}", "", entry["sha256"],
                      f"Distinct quotations {entry['unique_quotes']} / {size}",
                      f"Distinct model/version labels {entry['distinct_models']}", ""])
        for r in entry["responses"]:
            lines.append("- " + " · ".join(f"{k}={v}" for k, v in r.items()))
        lines.extend(["", entry["decision"], ""])
    path.with_suffix(".md").write_text("\n".join(lines), encoding="utf8")
    return result


def main():
    texsrc.utf8_output()
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("paper", type=Path, help="frozen UTF-8 text snapshot")
    ap.add_argument("--out", required=True, type=Path)
    ap.add_argument("--mode", choices=["impressions", "specialists"], default="impressions")
    ap.add_argument("--size", type=int, default=3)
    ap.add_argument("--responses", type=Path, help="omit to print an empty response form")
    args = ap.parse_args()
    size = 6 if args.mode == "specialists" else args.size
    if size < 3 or not args.paper.read_text(encoding="utf-8-sig").strip():
        ap.error("need at least three readers and a nonempty snapshot")
    path = args.out / (args.mode.upper() + ".json")
    if not args.responses:
        rows = []
        for i in range(size):
            row = dict.fromkeys(FIELDS, "")
            if args.mode == "impressions":
                row.update(dict.fromkeys(AXES, ""), score=None)
            else:
                row.update(role=ROLES[i], strength="", action="", recommendation="", confidence="")
            rows.append(row)
        print(json.dumps(dict(sha256=digest(args.paper), responses=rows, decision=""), indent=2))
        return 0
    payload = json.loads(args.responses.read_text(encoding="utf-8-sig"))
    state = record(path, args.paper, payload, args.mode, size)
    print(state)
    return int(state == "REVISE")


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (KeyError, TypeError, ValueError, OSError) as exc:
        print("INCOMPLETE:", exc, file=sys.stderr)
        sys.exit(3)
