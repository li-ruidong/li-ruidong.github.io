"""Build a minimal public JSON snapshot. Run from the website root, never in a browser."""
import json
import os
import re
import sys
import tempfile
import unicodedata
from collections import Counter, defaultdict
from datetime import datetime, timezone, timedelta
from html import unescape
from pathlib import Path
from urllib.parse import urlencode, urlsplit
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError

PROFILE = "FwgutEcAAAAJ"
OUTPUT = Path("scholar.json")
PAGE = Path("publications/index.html")

def norm(title):
    txt = unicodedata.normalize("NFKD", unescape(title)).casefold()
    return "".join(c for c in txt if c.isalnum())

def valid_id(key):
    return isinstance(key,str) and re.fullmatch(re.escape(PROFILE)+r":[\w-]+",key,re.ASCII)

def integer(x):
    return type(x) is int and x >= 0

def titles(source):
    papers = {}
    for block in re.finditer(r'<article\b([^>]*)>(.*?)</article>',source,re.S):
        rid = re.search(r'\bid="([\w-]+)"',block[1])
        doi = re.search(r'href="https://doi\.org/([^"]+)"',block[2],re.I)
        title = re.search(r'class="publication-title"[^>]*>(.*?)</span>',block[2],re.S)
        if not (title and doi and rid):
            raise ValueError("publication markup changed")
        key = unescape(doi[1]).lower()
        if key in papers:
            raise ValueError("repeated DOI")
        papers[key] = norm(re.sub(r'<[^>]*>', '', title[1]))
    if not papers or not all(papers.values()):
        raise ValueError("no titles")
    return papers

def fetch_page(start):
    fields = dict(engine="google_scholar_author", author_id=PROFILE, hl="en",
                  num=100, start=start, api_key=os.environ["SERPAPI_KEY"])
    request = Request("https://serpapi.com/search.json?"+urlencode(fields),
                      headers={"Accept":"application/json","User-Agent":"ScholarStats/1.0"})
    with urlopen(request,timeout=40) as response:
        return json.load(response)

def annual_citations(graph):
    """Read only the author's annual series. An absent count is never a zero."""
    if not isinstance(graph, list) or not graph:
        return []
    years = {}
    for point in graph:
        if not isinstance(point, dict):
            return []
        label = str(point.get("year", "")).strip()
        value = str(point.get("citations", "")).strip()
        if not re.fullmatch(r"[12][0-9]{3}", label) or int(label) in years:
            return []
        if not re.fullmatch(r"(?:[0-9]{1,3}(?:,[0-9]{3})+|[0-9]{1,12})", value):
            return []
        years[int(label)] = int(value.replace(",", ""))
    return [{"year": y, "citations": years[y]} for y in sorted(years)]

def fetch_all(get_page):
    all_items = []
    meta = {}
    for start in range(0,500,100):
        result = get_page(start)
        if (result.get("error") or result.get("search_metadata",{}).get("status") != "Success"
            or result.get("search_parameters",{}).get("author_id") != PROFILE):
            raise ValueError("request failed or wrong author")
        if not start:
            for entry in result["cited_by"]["table"]:
                for name in ("citations","h_index"):
                    if name in entry:
                        meta[name] = entry[name]["all"]
            if not all(integer(meta.get(k)) for k in ("citations","h_index")):
                raise ValueError("missing profile metrics")
            if meta["citations"] < meta["h_index"] ** 2:
                raise ValueError("inconsistent profile")
            meta["yearly"] = annual_citations(result["cited_by"].get("graph"))
        chunk = result["articles"]
        if not isinstance(chunk,list) or not chunk:
            raise ValueError("empty article response")
        for item in chunk:
            if not isinstance(item,dict) or not item.get("title") or not item.get("citation_id"):
                continue
            if not valid_id(item["citation_id"]):
                raise ValueError("wrong profile in article")
            all_items.append(item)
        more = result.get("serpapi_pagination") or result.get("pagination") or {}
        if not (more.get("next") or more.get("next_link")):
            return meta,all_items
        if len(chunk)!=100:
            raise ValueError("incomplete page")
    raise ValueError("pagination limit")

def build(source,old,get_page,stamp):
    if old and old.get("profile")!=PROFILE:
        raise ValueError("wrong cached profile")
    papers = titles(source)
    old_papers = old.get("papers",{})
    meta,items = fetch_all(get_page)
    if old.get("citations",0)>0 and meta["citations"]==0:
        raise ValueError("unexpected all-zero response")
    if old.get("h_index",0)>0 and meta["h_index"]==0:
        raise ValueError("unexpected h-index reset")
    if meta["yearly"] and (meta["citations"] == 0 or any(p["citations"] for p in meta["yearly"])):
        meta["yearly_date"] = stamp
    else:
        meta["yearly"] = annual_citations(old.get("yearly"))
        meta["yearly_date"] = old.get("yearly_date", old.get("date")) if meta["yearly"] else None
    lookup = defaultdict(list)
    by_id = {}
    for item in items:
        cid = item["citation_id"]
        if cid in by_id:
            raise ValueError("duplicate record ID")
        by_id[cid] = item
        lookup[norm(item["title"])].append(item)
    multiplicity = Counter(papers.values())
    matched = {}
    known = set()
    fresh = 0
    for doi,title in papers.items():
        prev = old_papers.get(doi,{})
        item = by_id.get(prev.get("id"))
        if not item and len(lookup[title])==1 and multiplicity[title]==1:
            item = lookup[title][0]
        cited = (item.get("cited_by") or {}).get("value") if item else None
        if integer(cited) and cited <= meta["citations"]:
            selected = {"id":item["citation_id"],"count":cited,"date":stamp}
            fresh += 1
        elif valid_id(prev.get("id")) and integer(prev.get("count")):
            selected = {"id":prev["id"],"count":prev["count"],"date":prev["date"]}
        else:
            continue
        if selected["id"] in known:
            raise ValueError("ambiguous cross-match")
        known.add(selected["id"])
        matched[doi] = selected
    if not fresh:
        raise ValueError("no verifiable matches")
    return dict(profile=PROFILE,source="Google Scholar",date=stamp,**meta,papers=matched)

def save(path,data):
    buf = (json.dumps(data,ensure_ascii=False,sort_keys=True,indent=2)+"\n").encode()
    with tempfile.NamedTemporaryFile(dir=path.parent,delete=False) as tmp:
        tmp.write(buf)
    os.replace(tmp.name,path)

def run():
    if not os.environ.get("SERPAPI_KEY"):
        print("Missing SERPAPI_KEY. No data changed.",file=sys.stderr)
        return 2
    try:
        old = json.loads(OUTPUT.read_text('utf-8')) if OUTPUT.is_file() else {}
        source = PAGE.read_text("utf-8")
        fresh = build(source,old,fetch_page,datetime.now(timezone(timedelta(hours=8))).date().isoformat())
        save(OUTPUT,fresh)
        print("Matched records:", len(fresh["papers"]), "Annual data points:", len(fresh["yearly"]))
        return 0
    except Exception as error:
        # Never log the provider URL or response body: either can contain secrets.
        print("Refresh rejected:",type(error).__name__,". Kept the previous snapshot.",file=sys.stderr)
        return 1

if __name__ == "__main__":
    raise SystemExit(run())

