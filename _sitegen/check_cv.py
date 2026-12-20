"""Compare the editable public CV and its PDF with the current website data."""
import argparse
import json
import re
from pathlib import Path
from xml.etree import ElementTree
from zipfile import ZipFile

from .common import require
from .layout import ROOT
from .papers import is_first


def data(name):
    return json.loads((ROOT / "_content" / (name + ".json")).read_text(encoding="utf-8"))


def word_text(path):
    with ZipFile(path) as docx:
        root = ElementTree.fromstring(docx.read("word/document.xml"))
    w = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
    return "\n".join("".join(t.text or "" for t in p.iter(w + "t")) for p in root.iter(w + "p"))


def check_text(source, text, profile, papers, degree):
    def check(condition, reason):
        require(condition, f"{source}: {reason}")

    normal = " ".join(text.split())
    check(profile["email"] in normal and normal.count("@") == 1, "check public contact details")
    start = normal.find(degree["title"])
    check(start >= 0, "missing M.Sc. entry")
    row = normal[start:].split("B.E. in", 1)[0]
    supervisor = "Supervisor: Prof. " + degree["supervisor"]["name"]
    check(0 <= row.find(supervisor) < row.find(degree["note"]),
          "the M.Sc. supervisor must precede the graduation note")

    first = sum(is_first(p, profile) for p in papers)
    count = f"{len(papers)} selected journal articles, including {first} as first author"
    check(count in normal, "check total articles and first-author count")
    body = text.split("selected journal articles", 1)[1]
    # Word has the number in a separate table cell. The PDF uses a single line.
    tokens = list(re.finditer(r"(?m)^[ \t]*(?:(\d{4})[ \t_]*$|(\d{1,4})\.\s+)", body))
    year, index = None, 0
    for pos, token in enumerate(tokens):
        if token[1]:
            year = int(token[1])
            continue
        check(index < len(papers), "unexpected publication row")
        p = papers[index]
        index += 1
        number = p["number"]
        check(int(token[2]) == number, f"expected {number}, found {token[2]}")
        check(year == p["year"], f"check year heading above paper {number}")
        end = tokens[pos+1].start() if pos+1 < len(tokens) else len(body)
        entry = re.sub(r"\s+", "", body[token.end():end]).casefold()
        check(f"({year})." in entry, f"check year in citation {number}")
        check("doi:" + p["doi"].casefold() in entry, f"check DOI for paper {number}")
    check(index == len(papers), "missing publication rows")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("docx", type=Path, help="Local public Word CV outside this repository")
    args = parser.parse_args()
    try:
        from pypdf import PdfReader
    except ImportError:
        parser.error("The CV check requires pypdf. Run python -m pip install pypdf.")
    profile = data("profile")
    degree = next(r for r in data("cv")["education"] if r["title"].startswith("M.Sc."))
    papers = sorted(data("publications"), key=lambda r: -r["number"])
    pdf = ROOT / profile["cv_pdf"].lstrip("/")
    reader = PdfReader(pdf)
    check_text(args.docx.name, word_text(args.docx), profile, papers, degree)
    check_text(pdf.name, "\n".join(p.extract_text() for p in reader.pages), profile, papers, degree)
    links = {str(a.get_object().get("/A", {}).get("/URI", "")).casefold()
             for page in reader.pages for a in (page.annotations or [])}
    for p in papers:
        require("https://doi.org/" + p["doi"].casefold() in links, f"PDF link missing for {p['doi']}")
    print(f"OK: Word and PDF, {len(reader.pages)} pages, {len(papers)} papers, M.Sc. supervisor and contact.")


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError) as exc:
        raise SystemExit(str(exc))
