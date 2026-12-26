"""About, research, resources and news. Keep content references separate from HTML."""
import re
from itertools import groupby

from . import figures, visitor
from .common import esc, month, require, slug, url
from .papers import is_first


def rich(text, profile, *, plain=False, education=()):
    """Allow emphasis and explicitly named fields, never evaluate data as HTML."""
    require(isinstance(text, str) and text.strip(), 'Empty text')
    fields = {k: esc(profile[k]) for k in ("name", "role", "field", "institution", "supervisor")}
    if not plain:
        fields["institution"] = '<span class="school-name">' + fields["institution"] + '</span>'
        if fields["supervisor"] and profile.get("supervisor_url"):
            fields["supervisor"] = (f'<a href="{url(profile["supervisor_url"])}" rel="noreferrer" '
                                    f'target="_blank">{fields["supervisor"]}</a>')
        fields["collaboration"] = (", working with Prof. " + fields["supervisor"]
                                    if fields["supervisor"] else "")
        article = "an" if profile["role"][0].lower() in "aeiou" else "a"
        fields["position"] = article + " " + fields["role"]
        if "{doctorate}" in text:
            fields["doctorate"] = doctorate(education, profile)
    for key, value in profile["events"].items():
        fields["events." + key] = esc(value)
    for key, value in profile["schools"].items():
        fields["schools." + key] = '<span class="school-name">' + esc(value) + '</span>'

    def replace(match):
        key = match[1]
        require(key in fields, f"Unknown field: {key}")
        return fields[key]

    text = esc(text)
    if not plain:
        text = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", text)
        text = re.sub(r"\*([^*]+)\*", r"<em>\1</em>", text)
    return re.sub(r"\{([\w.-]+)\}", replace, text)


def doctorate(education, profile):
    """A new job must never silently change the Ph.D. institution or supervisor."""
    degrees = [row for row in education if row.get("id") == "phd"]
    require(len(degrees) == 1, "Use one id=phd record in cv.json for {doctorate}")
    degree = degrees[0]
    text = esc(degree["title"])
    if degree["institution"] != profile["institution"]:
        text += " at " + esc(degree["institution"])
    name = degree.get("supervisor", {}).get("name")
    if name:
        if name == profile["supervisor"]:
            text += " under his supervision"
        else:
            text += " under the supervision of Prof. " + esc(name)
    return text


def heading(key, icons):
    # Navigation and page headers use the same line art with different stroke widths.
    svg = icons.get(key + "-title", icons[key]).replace('aria-hidden="true" ', '').replace('focusable="false" ', '')
    svg = svg.replace(' stroke-width="1.8"', '')
    return f'<h1 class="page-title" id="{key}-title">{key.title()} <span aria-hidden="true">{svg}</span></h1>'


def about(data, profile, research_data, icons, education):
    rows = ['\n<section class="page-section" aria-labelledby="about-title">',
            heading("about", icons), '<div class="prose">']
    require(isinstance(data["paragraphs"], list) and data["paragraphs"], "Missing About paragraphs")
    rows.extend(f'<p>{rich(p, profile, education=education)}</p>' for p in data["paragraphs"])
    rows += ['</div>', '<section class="interest-block">', '<h2>Research Interests</h2>',
             '<ul class="topics">']
    for item in research_data["topics"]:
        icon = icons[item["icon"]]
        rows.append(f'  <li><a href="/research/#{slug(item["id"])}">{icon}'
                    f'<span>{esc(item["title"])}</span></a></li>')
    rows.extend(["</ul>", "</section>"])
    if data.get("counter"):
        rows.append(visitor.render())
    return "\n".join(rows) + "\n</section>\n"


def resources(data, research, icons):
    software = data["dem4geo"]
    base = f"{figures.BASE}/dem4geo"
    target = slug(software["related_topic"])
    topics = {item["id"]: item["title"] for item in research["topics"]}
    require(target in topics, "Unknown research link for DEM4Geo")
    months = software["trial_months"]
    require(type(months) is int and months > 0, "Invalid trial duration")
    screenshot = figures.photo("dem4geo", "interface.png", "DEM4Geo showing a hollow cylinder torsion test",
                               (1408, 3840), "(max-width: 760px) 94vw, 460px")

    def icon(path):
        return f'<svg viewBox="0 0 24 24" aria-hidden="true"><path d="{path}"/></svg>'

    monitor = icon("M4 4h16q2 0 2 2v10q0 2-2 2H4q-2 0-2-2V6q0-2 2-2zM12 18v3m-5 0h10")
    calendar = icon("M5 5h14q2 0 2 2v12q0 2-2 2H5q-2 0-2-2V7q0-2 2-2zM7 2v6m10-6v6M3 10h18m-13 5h3")
    clock = icon("M22 12a10 10 0 1 1-20 0 10 10 0 0 1 20 0zM12 6v6l4 2")
    book = icon("M2 4h6q4 0 4 4 0-4 4-4h6v15h-6q-4 0-4 3 0-3-4-3H2zM12 8v14")
    message = icon("M5 3h14a2 2 0 0 1 2 2v10a2 2 0 0 1-2 2H9l-6 4V5a2 2 0 0 1 2-2zM8 9h8m-8 4h4")
    rows = ['\n<section aria-labelledby="resources-title" class="page-section">',
            heading("resources", icons),
            '<section id="dem4geo" aria-labelledby="software-heading">',
            '<h2 class="section-heading" id="software-heading">Software</h2>',
            '<div class="software-hero">',
            f'<figure class="software-view">{screenshot}',
            f'<figcaption>{esc(software["screenshot_caption"])}</figcaption></figure>',
            '<div class="software-info">',
            f'<h3><img src="{base}/logo.svg" alt="DEM4Geo"/></h3>',
            f'<p class="software-description">{esc(software["description"])}</p>',
            f'<p class="software-meta"><span>{monitor}{esc(software["platform"])}</span>'
            f'<span>{calendar}{months}-month trial</span></p>',
            f'<span class="software-status">{esc(software["status"])}{clock}</span>',
            '<div class="software-actions">',
            f'<details><summary>{book}Documentation</summary><dl>']
    for title, text in software["guide"]:
        rows.append(f'<dt>{esc(title)}</dt><dd>{esc(text)}</dd>')
    rows += ['</dl></details>',
             f'<span class="software-feedback">{message}Feedback <small>(coming soon)</small></span>',
             '</div></div></div></section>',
             '<section class="software-examples" aria-labelledby="simulation-heading">',
             '<h2 class="section-heading" id="simulation-heading">Simulation examples</h2>',
             '<div class="simulation-grid">']
    for name, caption in software["examples"]:
        key = slug(name)
        rows.append(f'<figure><picture><source media="(prefers-reduced-motion: reduce)" '
                    f'srcset="{base}/{key}.webp"/>'
                    f'<source type="image/webp" srcset="{base}/compact/{key}.webp"/>'
                    f'<img src="{base}/{key}.gif" alt="" loading="lazy" decoding="async"/>'
                    f'</picture><figcaption>{esc(caption)}</figcaption></figure>')
    rows += ['</div></section>',
             f'<p class="related-research"><a href="/research/#{target}">Related research '
             f'<span aria-hidden="true">→</span> {esc(topics[target])}</a></p>', '</section>']
    return "\n".join(rows)


def research(data, icons):
    rows = ['\n<section aria-labelledby="research-title" class="page-section">',
            heading("research", icons), f'<p class="page-intro">{esc(data["intro"])}</p>',
            '<div class="research-list">']
    require(isinstance(data["topics"], list) and data["topics"], "Missing research topics")
    for index, item in enumerate(data["topics"], 1):
        key = slug(item["id"])
        require(item["title"].strip() and item["description"].strip(), f"{key}: missing content")
        rows += [f'<article class="research-project" id="{key}">',
                 f'  <h2><span class="topic-number" aria-hidden="true">{index:02d}</span> '
                 f'<span class="topic-title">{esc(item["title"])}</span></h2>',
                 f'  <p>{esc(item["description"])}</p>']
        if "figure" in item:
            rows.append(figures.figure(item["figure"]))
        elif item.get("image"):
            require(item.get("alt", "").strip(), f'{key}: an image needs alt text')
            rows.append(f'  <img src="{url(item["image"])}" alt="{esc(item["alt"])}" loading="lazy"/>')
        rows.append('</article>')
    return "\n".join(rows) + "\n</div>\n</section>\n"


def news_item(item, profile, by_id):
    stamp = item['date']
    date = month(stamp)
    require(len(stamp) == 7, f"News needs a month: {stamp}")
    key = slug(item["id"])
    modes = [k for k in ('text', 'paper', 'doi') if k in item]
    require(len(modes) == 1, f"{key}: choose exactly one of text, paper or doi")
    kind = modes[0]
    classes = "news-item"
    if kind == "text":
        classes += " news-item--milestone"
        content = rich(item['text'], profile)
    else:
        if kind == "paper":
            pid = slug(item['paper'])
            require(pid in by_id, f"{key}: unknown publication {pid}")
            paper = by_id[pid]
            require(is_first(paper, profile), f"{key}: News only lists first-author papers")
            link = f'href="/publications/#{pid}"'
            venue = esc(paper["journal"])
        else:
            # Conference proceedings without an entry on the journals-only page.
            require(re.fullmatch(r'10\.\d{4,9}/[-._;()/:A-Za-z0-9]+', item['doi']), f"{key}: invalid DOI")
            link = f'href="https://doi.org/{esc(item["doi"])}" target="_blank" rel="noreferrer"'
            venue = esc(item['proceedings'])
        require(item['topic'].strip(), f"{key}: missing topic")
        where = f'in <em>{venue}</em>' if kind == 'paper' else f'in the <em>{venue}</em>'
        content = f'My paper on <a {link}>{esc(item["topic"])}</a> was published {where}.'
    note = esc(item.get("note", date))
    labels = (f'title="{note}" aria-label="{date}"' if "note" in item
              else f'aria-label="{date}" title="{note}"')
    return (f'<article class="{classes}" id="{key}">\n'
            f'<div class="news-date"><time datetime="{stamp}" {labels}>{date[:3]}</time></div>\n'
            f'<p>{content}</p>\n</article>')


def news(entries, profile, papers, icons):
    by_id = {p["id"]: p for p in papers}
    rows = ['\n<section aria-labelledby="news-title" class="page-section">', heading("news", icons)]
    total = len(entries)
    milestones = sum("text" in item for item in entries)
    filters = [("all", "All news", total), ("milestone", "Milestones", milestones),
               ("paper", "Publications", total - milestones)]
    buttons = "\n".join(f'<button type="button" data-kind="{key}" aria-pressed="{str(key=="all").lower()}">'
                        f'{label} <span>{count}</span></button>' for key, label, count in filters)
    rows.append(f'<div class="feed-filter" role="group" aria-label="Filter news" hidden="">{buttons}</div>')
    ordered = sorted(entries, key=lambda item: item['date'], reverse=True)
    for year, items in groupby(ordered, lambda item: item['date'][:4]):
        require(re.fullmatch(r'[12]\d{3}', year), f"Invalid news year {year}")
        rows.extend([f'<section class="news-year" aria-labelledby="news-year-{year}">',
                     f'<h2 class="section-heading" id="news-year-{year}">{year}</h2>',
                     '<div class="news-list">'])
        rows.extend(news_item(item, profile, by_id) for item in items)
        rows += ['</div>', '</section>']
    return "\n".join(rows) + "\n</section>\n"
