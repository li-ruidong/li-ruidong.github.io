"""Build the CV, Activities and Teaching sections from editable JSON."""
from .common import esc, month, require, url


_ICONS = {
    "CV": (
        '<path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"></path>'
        '<polyline points="14 2 14 8 20 8"></polyline>'
        '<line x1="16" x2="8" y1="13" y2="13"></line><line x1="16" x2="8" y1="17" y2="17"></line>'
    ),
    "Activities": '<polyline points="22 12 18 12 15 21 9 3 6 12 2 12"></polyline>',
    "Teaching": (
        '<path d="M17 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2"></path>'
        '<circle cx="9" cy="7" r="4"></circle><path d="M23 21v-2a4 4 0 0 0-3-3.87"></path>'
        '<path d="M16 3.13a4 4 0 0 1 0 7.75"></path>'
    ),
}


def _header(title, label=None):
    section = title.lower() + "-title"
    top = '<div class="cv-top">\n' if title == "CV" else ""
    return (
        f'\n<section aria-labelledby="{section}" class="page-section">\n{top}'
        f'<h1 class="page-title" id="{section}">{esc(label or title)} <span aria-hidden="true">'
        '<svg fill="none" stroke="currentColor" stroke-linecap="round" stroke-linejoin="round" '
        f'viewBox="0 0 24 24">{_ICONS[title]}</svg></span></h1>\n'
    )


def _external(label, link):
    return f'<a href="{url(link)}" rel="noreferrer" target="_blank">{esc(label)}</a>'


def _date(value, *, label=True):
    text = month(value)
    if len(str(value)) == 4:
        return text
    aria = f' aria-label="{text}"' if label else ""
    return f'<time datetime="{value}"{aria}>{text}</time>'


def _event(row, profile, field):
    """An event ID shares one conference name with News and other records."""
    require(("event" in row) != (field in row), f"Specify either event or {field}: {row['title']}")
    if "event" in row:
        key = row["event"]
        require(key in profile["events"], f"Unknown event: {key}")
        return esc(profile["events"][key])
    return esc(row[field])


def _entry(date, title, body, detail=None, *, activity=False):
    classes = "entry-item activity-entry" if activity else "entry-item"
    meta = f'<strong class="entry-date">{date}</strong>'
    if detail is not None:
        attr = ' class="entry-location"' if activity else ""
        meta = f'<div class="entry-meta">{meta}<span{attr}>{esc(detail)}</span></div>'
    return (
        f'<article class="{classes}">{meta}<div class="entry-body">'
        f'<h3 class="entry-title">{esc(title)}</h3>{body}</div></article>'
    )


def _history(row, profile, *, education):
    """Historical entries keep the original institution and supervisor."""
    start, end = row["start"], row["end"]
    date = _date(start) + " – " + ("Present" if end == "Present" else _date(end))
    require(end == "Present" or str(start)[:len(str(end))] <= str(end),
            f"End date before start: {start} – {end}")
    if row.get("use_profile"):
        require(end == "Present", "Only a current position can use_profile")
        require(not {"title", "institution", "supervisor"}.intersection(row),
                "Remove use_profile before specifying separate position details")
        title, institution = profile["role"], profile["institution"]
        supervisor = {"name": profile["supervisor"], "url": profile["supervisor_url"]}
    else:
        title, institution = row["title"], row["institution"]
        supervisor = row.get("supervisor")
    body = f'<p class="entry-role">{esc(institution)}</p>'
    # Job duties lead into the supervisor. Degree distinctions follow the supervisor.
    note = f'<p class="entry-note">{esc(row["note"])}</p>' if row.get("note") else ""
    if not education:
        body += note
    if supervisor and supervisor["name"]:
        name = "Prof. " + supervisor["name"].removeprefix("Prof. ")
        label = _external(name, supervisor["url"]) if supervisor.get("url") else esc(name)
        body += f'<p class="entry-note">Supervisor: {label}</p>'
    if education:
        body += note
    if row.get("membership"):
        m = row["membership"]
        body += (f'<p class="entry-note"><abbr title="{esc(m["full_name"])}">'
                 f'{esc(m["abbreviation"])}</abbr> {esc(m["description"])}</p>')
    return _entry(date, title, body, row["location"])


def _awards(rows, profile):
    months = {}
    for row in rows:
        stamp = row["date"]
        require(isinstance(stamp, str) and len(stamp) == 7,
                f"Award date must be YYYY-MM: {row['title']}")
        months.setdefault(stamp, []).append(
            f'<article class="award-item"><h3 class="entry-title">{esc(row["title"])}</h3>'
            f'<p class="entry-note">{_event(row, profile, "issuer")}</p></article>'
        )
    visible, earlier = [], []
    shown = 0
    for stamp in sorted(months, reverse=True):
        date = _date(stamp)
        awards = months[stamp]
        label = f"award-date-{stamp}"
        group = (
            f'<div class="entry-item award-month" role="group" aria-labelledby="{label}">'
            f'<strong class="entry-date" id="{label}">{date}</strong>'
            f'<div class="entry-body">{"".join(awards)}</div></div>'
        )
        # Keep the month containing the fourth award intact.
        if shown < 4:
            visible.append(group)
            shown += len(awards)
        else:
            earlier.append(group)
    block = '<div class="entry-list">\n' + "\n".join(visible) + '\n</div>\n'
    if earlier:
        count = len(rows) - shown
        noun = "award" if count == 1 else "awards"
        block += (
            '<details class="more-awards"><summary>'
            f'<span class="closed-text">Show {count} earlier {noun}</span>'
            f'<span class="open-text">Hide earlier {noun}</span></summary>\n'
            '<div class="entry-list">' + "\n".join(earlier) + '\n</div></details>\n'
        )
    return block


def _funding(row):
    body = (
        f'<p class="funding-attribution entry-note"><span>{esc(row["role"])}</span>'
        f'<span aria-hidden="true">·</span><em>{esc(row["agency"])}</em></p>'
    )
    return _entry(_date(row["date"]), row["title"], body, row["amount"])


def cv(data, profile):
    result = _header("CV") + (
        f'<a download="" href="{url(profile["cv_pdf"])}" class="cv-link" aria-label="Download CV (PDF)">'
        'Download CV <span>PDF</span><svg width="17" height="17" viewBox="0 0 24 24" fill="none" '
        'stroke="currentColor" stroke-width="1.65" stroke-linecap="round" stroke-linejoin="round" '
        'aria-hidden="true"><path d="M12 3v12m-5-5 5 5 5-5M4 15v5h16v-5"></path></svg></a></div>\n'
    )
    # Preserve existing fragment links even though work now precedes education.
    for number, key, heading in ((2, "work", "Work Experience"), (1, "education", "Education"),
                                 (3, "awards", "Awards & Honors"), (4, "funding", "Grants & Funding")):
        result += (
            f'<section aria-labelledby="cv-section-{number}" class="content-section" data-section="{key}">'
            f'<h2 class="section-heading" id="cv-section-{number}">{esc(heading)}</h2>\n'
        )
        if key == "awards":
            result += _awards(data[key], profile)
        else:
            result += '<div class="entry-list">\n'
            for row in data[key]:
                result += (_funding(row) if key == "funding" else _history(row, profile, education=key == "education")) + "\n"
            result += '</div>\n'
        result += '</section>' + ('' if key == 'funding' else '\n')
    return result + '</section>\n'


def _presentation(row, profile):
    body = f'<p class="entry-note">{_event(row, profile, "venue")}</p>'
    if row.get("links"):
        links = []
        for label, link in row["links"].items():
            if link.startswith("/assets/") and link.lower().endswith(".pdf"):
                links.append(f'<a href="{url(link)}" download="">{esc(label)}</a>')
            else:
                links.append(_external(label, link))
        body += '<div class="resource-links">' + "\n".join(links) + '</div>'
    return _entry(_date(row["date"], label=False), row["title"], body, row["location"], activity=True)


def activities(data, profile):
    result = _header("Activities")
    for number, key, anchor, heading in (
        (1, "talks", "oral-presentations", "Oral Presentations"),
        (2, "posters", "posters", "Posters"),
        (3, "reviews", "journal-reviewer", "Journal Reviewer"),
    ):
        result += (
            f'<section id="{anchor}" aria-labelledby="activities-section-{number}" class="content-section">'
            f'<h2 class="section-heading" id="activities-section-{number}">{heading}</h2>\n'
        )
        if key == "reviews":
            result += '<ol class="review-list" role="list">\n'
            seen = set()
            for journal in sorted(data[key], key=str.casefold):
                norm = " ".join(journal.casefold().split())
                require(norm and norm not in seen, f"Empty or duplicate review journal: {journal}")
                seen.add(norm)
                result += f'<li class="review-item">{esc(journal)}</li>\n'
            result += '</ol>\n'
        else:
            result += '<div class="entry-list">\n'
            for row in data[key]:
                result += _presentation(row, profile) + '\n'
            result += '</div>\n'
        result += '</section>'
    return result + '</section>\n'


def _class_record(row):
    code = f' <span class="course-code">{esc(row["code"])}</span>' if row.get("code") else ""
    role = esc(row["role"])
    kind = ""
    if row.get("students"):
        require(isinstance(row["students"], list), "students must be an array of names")
        kind = " supervision-entry"
        code = f'<span class="supervision-role">{role}</span>'
        names = "".join(f'<li>{esc(name)}</li>' for name in row["students"])
        body = f'<ul class="student-names">{names}</ul>'
        if row.get("supervisor"):
            name = esc(row["supervisor"].removeprefix("Prof. "))
            body += f'<p class="entry-note">Supervisor: Prof. {name}</p>'
    else:
        body = f'<p class="duty">{role}</p>'
    return (
        f'<article class="entry-item{kind}">\n'
        f'  <div class="entry-meta"><span class="entry-date">{esc(row["years"])}</span>{code}</div>\n'
        '  <div class="entry-body">\n'
        f'    <h3 class="entry-title">{esc(row["title"])}</h3>\n'
        f'    {body}\n'
        '  </div>\n</article>\n'
    )


def teaching(data, profile):
    result = _header("Teaching", "Teaching & Supervision") + f'<p class="page-intro">{esc(data["institution"])}</p>\n'
    for number, key, heading in ((2, "supervision", "Student Supervision"), (1, "courses", "Courses")):
        result += (
            f'<section aria-labelledby="teaching-section-{number}" class="content-section">\n'
            f'<h2 class="section-heading" id="teaching-section-{number}">{heading}</h2>\n'
        )
        result += "".join(_class_record(row) for row in data[key])
        result += '</section>\n'
    return result + '</section>\n'
