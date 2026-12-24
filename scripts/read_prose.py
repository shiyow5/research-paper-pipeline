"""Read plain text or the main body of a DOCX without executing embedded content."""
import json
from xml.etree import ElementTree as ET
from zipfile import ZipFile, BadZipFile



def extract(path):
    if path.suffix.lower() == ".txt":
        return path.read_text(encoding="utf-8-sig")
    with ZipFile(path) as archive:
        info = archive.getinfo("word/document.xml")
        if info.file_size > 32 * 1024 * 1024:
            raise ValueError("DOCX body exceeds 32 MiB")
        xml = archive.read(info).decode("utf-8-sig")
    if "<!DOCTYPE" in xml:
        raise ValueError("unexpected DTD in DOCX")
    root = ET.fromstring(xml)
    w = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
    body = root.find(w + "body")
    if body is None:
        raise ValueError("missing Word body or unsupported namespace")
    lines = []
    for paragraph in body.iter(w + "p"):
        lines.append("".join((node.text or "") if node.tag == w + "t" else " "
                             for node in paragraph.iter() if node.tag in (w+"t", w+"tab", w+"br")))
    return "\n".join(lines)


def review(path, out):
    skipped = ["layout, PDF, equations, citations and anonymity",
               "Word headers, footnotes, comments, graphics and revision history"]
    try:
        text = extract(path)
        if not text.strip():
            raise ValueError("no readable body text")
        if path.resolve() == (out / "manuscript.txt").resolve():
            raise ValueError("choose an output directory separate from the input")
    except (OSError, BadZipFile, ET.ParseError, KeyError, RuntimeError, ValueError) as exc:
        result = dict(exit_code=2, state="ERROR", error=str(exc), skipped=skipped)
    else:
        (out / "manuscript.txt").write_text(text, encoding="utf8")
        result = dict(exit_code=0, state="PASS", scope="text extracted for reading", skipped=skipped,
                      characters=len(text))
    (out / "summary.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf8")
    print(result["state"], result.get("error", "body text written to manuscript.txt for the audits"))
    print("Skipped:", *skipped)
    return result["exit_code"]
