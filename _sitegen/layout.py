"""Assemble the static pages from a single navigation, profile and footer."""
import hashlib
import json
import re
from pathlib import Path
from string import Template

from . import pages, papers, records
from .common import esc, require, url

ROOT = Path(__file__).resolve().parent.parent
TEMPLATES = ROOT / "_sitegen"
SECTIONS = ("about", "news", "cv", "research", "activities", "publications", "teaching", "resources")
PATHS = {key: ("/" if key == "about" else f"/{key}/") for key in SECTIONS}
SOCIAL = {"linkedin": "LinkedIn", "researchgate": "ResearchGate",
          "google-scholar": "Google Scholar", "github": "GitHub"}


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, f"Duplicate JSON key {key!r}")
        result[key] = value
    return result


def read_data(source):
    result = {}
    for key in ("profile", *SECTIONS):
        try:
            result[key] = json.loads((source / f"{key}.json").read_text(encoding="utf-8-sig"),
                                     object_pairs_hook=unique_object)
        except ValueError as exc:
            raise ValueError(f"{key}.json: {exc}") from exc
    return result


def asset(path):
    # Git for Windows may convert the same CSS/JS files to CRLF on checkout.
    source = (ROOT / "assets" / path).read_bytes().replace(b"\r\n", b"\n")
    version = hashlib.sha256(source).hexdigest()[:10]
    return f"/assets/{path}?v={version}"


def styles(page):
    names = ['academic-site.078846555c']
    if page in ('news', 'publications'):
        names.append('news-publications')
    names.append('academic-layout')
    if page in ('cv', 'news', 'teaching'):
        names.append('academic-records')
    if page == 'publications':
        names.append('scholar-metrics')
    if page == 'activities':
        names.append('activities')
    if page == 'resources':
        names.append('resources')
    if page == 'about':
        names.append('visitor-map')
    links = []
    for name in names:
        href = asset(f"css/{name}.css")
        if name.endswith("." + href.split("?v=")[1]):
            href = href.split("?", 1)[0]  # fingerprint already present in the filename
        if name == names[0]:
            # The main stylesheet includes the three Latin heading faces.
            links.append(f'<link rel="preload" href="{href}" as="style"/>')
        links.append(f'<link href="{href}" rel="stylesheet"/>')
    if page == "research":
        css = (TEMPLATES / "research.css").read_text(encoding="utf-8")
        links.append(f'<style>\n{css}</style>')
    return "\n".join(links)


def scripts(page, counter):
    links = [f'<script defer="" src="{asset("site.js")}"></script>']
    if counter:
        require(counter == "https://stats.li-ruidong.com", "Invalid visitor counter origin")
        links.append(f'<script defer src="{asset("visitor-map.js")}" data-counter="{counter}"></script>')
    extras = {"news": ["news"], "activities": ["activities"], "research": ["specimens"],
              "publications": ["publications", "scholar-metrics"]}
    for name in extras.get(page, []):
        links.append(f'<script defer src="{asset(name + ".js")}"></script>')
    return "\n".join(links)


def navigation(page, icons):
    rows = []
    for key in SECTIONS:
        active = ' class="active" aria-current="page"' if key == page else ''
        label = "CV" if key == "cv" else key.title()
        rows.append(f'<a href="{PATHS[key]}"{active}><span aria-hidden="true" '
                    f'class="nav-icon">{icons[key]}</span>{label}</a>')
    return "\n".join(rows)


def render(data):
    profile = data["profile"]
    for field in ("name", "role", "field", "institution", "email"):
        require(isinstance(profile[field], str) and profile[field].strip(), f"profile.json: {field} is empty")
    require(isinstance(profile["supervisor"], str), "supervisor must be a name or an empty string")
    require(not profile["supervisor"].startswith("Prof."), "Write the name without Prof. in supervisor")
    secondary = profile.get("secondary_email", "")
    require(isinstance(secondary, str), "Invalid secondary email")
    addresses = [profile["email"]] + ([secondary] if secondary else [])
    for address in addresses:
        require(re.fullmatch(r"[^\s@]+@[^\s@]+\.[^\s@]+", address), "Invalid profile email")
    require(secondary.casefold() != profile["email"].casefold(), "Duplicate profile email")
    contacts = [f'<a href="mailto:{esc(address)}" title="{label}">{esc(address)}</a>'
                for address, label in zip(addresses, ("Preferred email", "Alternative email"))]
    template = Template((TEMPLATES / "layout.html").read_text(encoding="utf-8"))
    icons = json.loads((TEMPLATES / "icons.json").read_text(encoding="utf-8"))
    name = esc(profile["name"])
    links = []
    for key, title in SOCIAL.items():
        link = profile["links"].get(key)
        if link:
            links.append(f'<a aria-label="{name} on {title}" class="{key}" href="{url(link)}" '
                         f'rel="noreferrer" target="_blank" title="{title}">{icons[key]}</a>')
    common = {field: esc(profile[field]) for field in ("name", "role", "field", "institution")}
    common.update(portrait=url(profile["portrait"]), links="\n".join(links), year=profile["copyright_year"])
    require(re.fullmatch(r"[12]\d{3}", str(common["year"])), "Invalid copyright_year")

    def section(label, fn, *args):
        try:
            return fn(*args)
        except (KeyError, IndexError, AttributeError, TypeError, ValueError) as exc:
            raise ValueError(f"{label}.json: {type(exc).__name__}: {exc}") from exc

    publications, bib = section("publications", papers.render, data["publications"], profile)
    main = {
        "about": section("about", pages.about, data["about"], profile, data["research"], icons, data["cv"]["education"]),
        "news": section("news", pages.news, data["news"], profile, data["publications"], icons),
        "cv": section("cv", records.cv, data["cv"], profile),
        "research": section("research", pages.research, data["research"], icons),
        "activities": section("activities", records.activities, data["activities"], profile),
        "publications": publications,
        "teaching": section("teaching", records.teaching, data["teaching"], profile),
        "resources": section("resources", pages.resources, data["resources"], data["research"], icons),
    }
    result = {}
    for key, content in main.items():
        title = {"cv": "CV", "teaching": "Teaching &amp; Supervision"}.get(key, key.title())
        description = ""
        if key == 'about':
            info = pages.rich(data["about"]["description"], profile, plain=True)
            description = f'<meta content="{info}" name="description"/>\n'
        elif key == "resources":
            info = esc(data["resources"]["dem4geo"]["description"])
            description = f'<meta name="description" content="DEM4Geo. {info}"/>\n'
        filename = PATHS[key].lstrip('/') + "index.html"
        result[filename] = template.substitute(
            **common, title=name if key == "about" else f"{title} | {name}",
            contact_links="<br/>\n".join(contacts),
            page=key, description=description, styles=styles(key), navigation=navigation(key, icons),
            main=content, extra=bib if key == "publications" else "\n", scripts=scripts(key, data["about"].get("counter"))
        ).rstrip() + "\n"
    return result
