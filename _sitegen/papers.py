"""Generate the publication list and the BibTeX block from the same metadata."""
import json
import re
from itertools import groupby

from .common import esc, require, slug, url


def is_first(paper, profile):
    return paper["authors"][0].removesuffix("*") in ("@self", profile["name"])


def _validate(papers, profile):
    require(isinstance(papers, list) and papers, "Expected a list of publications")
    seen = {key: set() for key in ("id", "number", "doi", "bibkey")}
    for i, paper in enumerate(papers):
        require(isinstance(paper, dict), f"publications[{i}]: expected an object")
        pid = slug(paper.get("id"))
        for key in ("title", "journal", "doi", "abstract", "bibkey"):
            value = paper.get(key)
            require(isinstance(value, str) and value.strip(), f"{pid}: missing {key}")
        for key in ("volume", "issue", "pages", "pdf", "pdf_title", "highlight"):
            if key in paper:
                require(isinstance(paper[key], str) and paper[key].strip(), f"{pid}: invalid {key}")
        require(isinstance(paper.get("esi_highly_cited", False), bool), f"{pid}: invalid esi_highly_cited")
        year, number = paper.get("year"), paper.get("number")
        require(type(number) is int and number > 0, f"{pid}: expected a positive publication number")
        require(type(year) is int and 1000 <= year <= 2999, f"{pid}: invalid year")
        require(re.fullmatch(r"10\.\d{4,9}/[-._;()/:A-Za-z0-9]+", paper["doi"]),
                f"{pid}: expected a DOI without the https://doi.org/ prefix")
        require(re.fullmatch(r"[A-Za-z0-9:_.-]+", paper["bibkey"]), f"{pid}: invalid BibTeX key")
        for key, values in seen.items():
            value = paper[key].lower() if key == "doi" else paper[key]
            require(value not in values, f"{pid}: duplicate {key} {value}")
            values.add(value)
        require("issue" not in paper or "volume" in paper, f"{pid}: issue requires volume")
        require("pdf_title" not in paper or "pdf" in paper, f"{pid}: pdf_title requires pdf")
        if "pdf" in paper:
            require(paper["pdf"].startswith(("/assets/pdf/", "https://")),
                    f"{pid}: use /assets/pdf/... or an HTTPS link")
        authors = paper.get("authors")
        require(isinstance(authors, list) and authors, f"{pid}: missing authors")
        names = []
        for author in authors:
            require(isinstance(author, str), f"{pid}: invalid author")
            name = author.removesuffix("*")
            require(name.strip() == name and name and "*" not in name, f"{pid}: invalid author {author}")
            names.append(name)
        require(sum(name in ("@self", profile["name"]) for name in names) == 1,
                f"{pid}: use @self once in authors")
        overrides = paper.get("bib_names", {})
        require(isinstance(overrides, dict) and all(name in names and isinstance(v, str) and v.strip()
                for name, v in overrides.items()), f"{pid}: invalid bib_names")


def _authors(paper, profile):
    """Use a trailing * for correspondence. Allow publication-specific indexing names."""
    display, bib = [], []
    for raw in paper["authors"]:
        name = raw.removesuffix("*")
        mine = name in ("@self", profile["name"])
        full = profile["name"] if mine else name
        label = esc(full)
        if mine:
            label = f'<strong><u class="publication-author-self">{label}</u></strong>'
        if raw.endswith("*"):
            label += '<sup title="Corresponding author">*</sup>'
        display.append(label)
        given, _, family = full.rpartition(" ")
        default = f"{family}, {given}" if given else family
        bib.append(paper.get("bib_names", {}).get(name, default))
    if len(display) > 2:
        byline = ", ".join(display[:-1]) + ", and " + display[-1]
    else:
        byline = " and ".join(display)
    return byline, " and ".join(bib)


def _abstract(paper):
    """Only allow simple paired notation tags in otherwise plain text."""
    stack, parts = [], []
    for token in re.split(r"(</?(?:sub|sup|i)>)", paper["abstract"]):
        if token in ("<sub>", "<sup>", "<i>"):
            stack.append(token)
        elif token in ("</sub>", "</sup>", "</i>"):
            require(stack and stack.pop() == token.replace("/", ""),
                    f"{paper['id']}: mismatched {token}")
        else:
            token = esc(token)
        parts.append(token)
    require(not stack, f"{paper['id']}: unclosed abstract tag")
    return "".join(parts)


def _tex(text):
    chars = {"μ": r"$\mu$", "µ": r"$\mu$", "–": "--", "—": "---",
             "\\": r"\textbackslash{}", "~": r"\textasciitilde{}", "^": r"\textasciicircum{}"}
    chars.update({c: "\\" + c for c in "&%$#_{}"})
    return text.translate(str.maketrans(chars))


def _bibtex(paper, authors):
    fields = {
        "author": _tex(authors),
        "title": "{" + _tex(paper["title"]) + "}",
        "journal": _tex(paper["journal"]),
        "year": paper["year"],
    }
    for field, key in (("volume", "volume"), ("number", "issue"), ("pages", "pages")):
        if key in paper:
            fields[field] = _tex(paper[key])
    fields["doi"] = paper["doi"].lower()
    lines = ",\n".join(f"  {key} = {{{value}}}" for key, value in fields.items())
    return "@article{" + paper["bibkey"] + ",\n" + lines + "\n}"


def _article(paper, authors):
    pid = paper["id"]
    source = f'<span class="publication-venue">{esc(paper["journal"])}</span>'
    if "volume" in paper:
        source += ", " + esc(paper["volume"])
    if "issue" in paper:
        source += f'({esc(paper["issue"])})'
    if "pages" in paper:
        source += ", " + esc(paper["pages"])
    pdf = highlight = ""
    if "pdf" in paper:
        title = (f' title="{esc(paper["pdf_title"])}" aria-label="PDF: {esc(paper["pdf_title"])}"'
                 if "pdf_title" in paper else "")
        rel = ' rel="noreferrer"' if paper["pdf"].startswith("https://") else ""
        pdf = f'<a href="{url(paper["pdf"])}"{rel} target="_blank"{title}>PDF</a>\n'
    notes = [paper["highlight"]] if "highlight" in paper else []
    esi = paper.get("esi_highly_cited", False)
    if esi:
        notes.insert(0, "ESI Highly Cited Paper")
    for note in notes:
        highlight += ('<p class="publication-highlight"><span aria-hidden="true">&#9734;</span> '
                      + esc(note) + "</p>\n")
    flag = ' data-esi="true"' if esi else ""
    stop = '<span class="citation-stop">.</span>'
    return f'''<article class="publication-row" id="{pid}"{flag}>
<div class="publication-number">{paper["number"]}.</div>
<div class="publication-copy">
<p class="publication-citation">
  <span class="publication-authors">{authors}{stop}</span>
  <span class="publication-title">{esc(paper["title"])}{stop}</span>
  <span class="publication-source">{source}{stop}</span></p>
<div class="resource-links"><button aria-controls="{pid}-abstract" aria-expanded="false" class="abstract-toggle" hidden="" type="button">Abstract</button>{pdf}<a href="https://doi.org/{esc(paper["doi"])}" rel="noreferrer" target="_blank">DOI</a></div>
{highlight}<details class="publication-abstract" id="{pid}-abstract"><summary class="abstract-fallback">Abstract</summary><p>{_abstract(paper)}</p></details>
</div>
</article>
'''


def render(papers, profile):
    _validate(papers, profile)
    rows, records = [_HEADER], {}
    ordered = sorted(papers, key=lambda p: (p["year"], p["number"]), reverse=True)
    # Catch an early online date that puts a new number below an older one.
    for prev, curr in zip(ordered, ordered[1:]):
        require(prev["number"] > curr["number"],
                f"Publication order conflict: {curr['number']} ({curr['year']}) would follow "
                f"{prev['number']} ({prev['year']}). Verify the issue year and numbering "
                "against the CV before publishing.")
    for year, articles in groupby(ordered, key=lambda p: p["year"]):
        rows.append(f'<section aria-labelledby="journal-year-{year}" class="publication-year-group">'
                    f'<div class="year-line"><h3 class="publication-year" id="journal-year-{year}">'
                    f'{year}</h3></div><div class="publication-entries">\n')
        for paper in articles:
            byline, bib_authors = _authors(paper, profile)
            rows.append(_article(paper, byline))
            records[paper["doi"].lower()] = _bibtex(paper, bib_authors)
        rows.append("</div></section>\n")
    rows.append(_END)
    # Keep the embedded JSON safe inside a script element and for Liquid templates.
    payload = json.dumps(records, ensure_ascii=False, indent=2).replace("<", r"\u003c")
    payload = payload.replace("{{", r"\u007b\u007b").replace("}}", r"\u007d\u007d")
    return "".join(rows), _DIALOG + payload + "\n</script>\n"


_HEADER = '''
<section aria-labelledby="publications-title" class="page-section">
<div class="publication-heading">
<h1 class="page-title" id="publications-title">Publications <span aria-hidden="true"><svg fill="none" stroke="currentColor" stroke-linecap="round" stroke-linejoin="round" viewBox="0 0 24 24"><path d="M2 3h6a4 4 0 0 1 4 4v14a3 3 0 0 0-3-3H2z"></path><path d="M22 3h-6a4 4 0 0 0-4 4v14a3 3 0 0 1 3-3h7z"></path></svg></span></h1>
<div class="layoutchoice" role="group" aria-label="Publication layout" hidden>
  <button type="button" data-layout="list" aria-label="Detailed layout" title="Detailed layout" aria-pressed="true"><span class="listicon" aria-hidden="true"></span></button>
  <button type="button" data-layout="compact" aria-label="Compact citations" title="Compact citations" aria-pressed="false"><span class="compacticon" aria-hidden="true"></span></button>
</div>
</div>
<div class="pub-filters" hidden>
  <div class="authors-filter" role="group" aria-label="Filter papers">
    <button type="button" data-role="all" aria-pressed="true">All papers <span></span></button>
    <button type="button" data-role="first" aria-pressed="false">First author <span></span></button>
    <button type="button" data-role="esi" aria-pressed="false">ESI Highly Cited <span></span></button>
  </div>
  <div class="tools">
    <label class="chooseyear"><select id="pub-year" aria-label="Publication year"><option value="">All years</option></select><span class="down" aria-hidden="true"></span></label>
    <label class="chooseyear ordering"><select id="pub-sort" aria-label="Sort papers"><option value="newest">Newest first</option><option value="oldest">Oldest first</option><option value="most" data-metric disabled>Most cited</option><option value="least" data-metric disabled>Least cited</option></select><span class="down" aria-hidden="true"></span></label>
    <label class="lookup"><span aria-hidden="true" class="magnifier"></span><input aria-label="Search papers by title, author, journal or DOI" id="query" type="search" autocomplete="off" placeholder="Search papers"/></label>
  </div>
</div>
<div id="filter-note" hidden><span id="filter-status" role="status" aria-live="polite"></span><button type="button" id="resetfilters">Clear filters</button></div>
<section aria-labelledby="publications-section-1" class="content-section"><h2 class="section-heading" id="publications-section-1">Papers by year</h2>
<div class="publication-list">
'''

_END = '''</div>
</section><p class="author-key"><sup>*</sup> Corresponding author</p>
</section>
'''

_DIALOG = '''
<span class="bibtex-live" id="bibtex-feedback" role="status" aria-live="polite"></span>
<dialog id="bibtex-dialog" aria-labelledby="bibtex-heading">
  <form method="dialog"><h2 id="bibtex-heading">BibTeX</h2><button type="submit">Close</button></form>
  <p id="bibtex-help">Select and copy this entry to your reference manager.</p>
  <textarea readonly aria-label="BibTeX entry" aria-describedby="bibtex-help" spellcheck="false"></textarea>
</dialog>
<script type="application/json" id="publication-bibtex">
'''
