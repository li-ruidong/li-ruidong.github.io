"""Research figures with live text, original images and individually animated panels."""
from .common import esc, require, slug, url

BASE = "/assets/img/research"


def animation(kind, name, alt=""):
    path = f"{BASE}/{kind}/{slug(name)}"
    if kind == "testing":
        # Wait for all five pressure columns before showing the first specimen state.
        return (f'<img src="{path}.webp" data-gif="{path}.gif" alt="{esc(alt)}" '
                'loading="lazy" decoding="async"/>')
    return (f'<picture><source media="(prefers-reduced-motion: reduce)" srcset="{path}.webp"/>'
            f'<img src="{path}.gif" alt="{esc(alt)}" loading="lazy" decoding="async"/></picture>')


def annotated_image(kind):
    # Positions are fractions of the original photograph or application screenshot.
    if kind == "testing":
        file, title = "scanner.jpeg", "Miniature triaxial cell inside an X-ray scanner"
        labels = [("X-ray source", .115, .30), ("Loading actuator", .353, .192),
                  ("Flat-panel detector", .75, .35), ("Pressure line", .112, .884),
                  ("Triaxial cell", .365, .68), ("Rotation stage", .551, .905)]
    else:
        file, title = "interface.png", "DEM4Geo showing a hollow cylinder torsion test"
        labels = [("Main toolbar", .115, .065), ("Playback controls", .478, .177),
                  ("Display settings", .863, .141), ("Stage monitoring", .103, .869),
                  ("Model view", .461, .79), ("Displacement scale", .658, .809)]
    parts = [f'<div class="instrument"><img alt="{title}" src="{BASE}/{kind}/{file}" '
             'loading="lazy" decoding="async"/>',
             '<svg viewBox="0 0 600 407" xmlns="http://www.w3.org/2000/svg" '
             'text-anchor="middle">']
    if kind == "dem4geo":
        parts += ['<rect x="552" y="181" width="43" height="9" fill="#f2f7fb"/>',
                  '<text x="593" y="188" text-anchor="end" fill="#006d9f" '
                  'font-size="4.6" font-weight="400">103,786 particles</text>']
    for i, (label, u, v) in enumerate(labels):
        x, y = 600 * u, 44 + 319 * v
        start, baseline = (28, 19) if i < 3 else (379, 402)
        parts += [f'<line x1="{x:g}" x2="{x:g}" y1="{start}" y2="{y:g}" stroke="#607991"/>',
                  f'<circle cx="{x:g}" cy="{y:g}" r="2.6" fill="#003afa"/>',
                  f'<text x="{x:g}" y="{baseline}">{label}</text>']
    parts.append("</svg></div>")
    return "".join(parts)


def breakage():
    parts = ['<div class="breakage"><h4>Three modes of particle breakage in coral sand</h4>',
             '<div>Each pair shows the same particle before and after breakage.</div>',
             '<div class="particle-pairs">']
    for mode in ("Chipping", "Splitting", "Fragmentation"):
        parts.append(f'<div><strong>{mode}</strong>')
        for stage in ("Before", "After"):
            stem = f"{BASE}/tracking/{mode.lower()}-{stage.lower()}"
            parts += [f'<div><img src="{stem}-slice.png" alt="X-ray slice" loading="lazy"/>',
                      f'<img src="{stem}-particle.png" alt="Particle reconstruction" loading="lazy"/>',
                      f'{stage}</div>']
        parts.append('</div>')
    parts.append('</div><div class="figure-note">The colours distinguish fragments '
                 'of the same parent particle.</div></div>')
    return "".join(parts)


def specimen_table(data):
    parts = ['<table class="specimens"><thead><tr><th scope="col">Confining pressure'
             '<small>in kilopascals</small></th>']
    for pressure in data["pressures"]:
        parts.append(f'<th scope="col">{int(pressure)}</th>')
    parts.append('</tr></thead><tbody>')
    for name, label, *scale in data["rows"]:
        parts.append(f'<tr><th scope="row">{esc(label)}')
        if scale:
            ticks = "".join(f'<span>{esc(t)}</span>' for t in scale[0])
            parts.append(f'<img src="{BASE}/testing/strain-scale.png" alt=""/>'
                         f'<small>{ticks}</small>')
        parts.append('</th>')
        for pressure in data["pressures"]:
            parts.append('<td>' + animation("testing", f"{name}-{int(pressure)}",
                                            f"{label} at {pressure} kilopascals") + '</td>')
        parts.append('</tr>')
    parts.append('</tbody></table>')
    return "".join(parts)


def gallery(data):
    parts = ['<div class="example-grid">']
    for name, title, caption in data["examples"]:
        parts.append(f'<div>{animation(data["kind"], name)}<strong>{esc(title)}</strong>'
                     f'<small>{esc(caption)}</small></div>')
    parts.append('</div>')
    return "".join(parts)


def robotics_scene(item):
    photo = slug(item["photo"])
    require(item["alt"].strip() and item["credit"].strip(), "Missing photo alt or credit")
    return (f'<div class="field-view"><div class="photo">'
            f'<img src="{BASE}/robotics/{photo}.jpg" alt="{esc(item["alt"])}" '
            'loading="lazy" decoding="async"/></div>'
            f'<strong>{esc(item["title"])}</strong>'
            f'<div class="task-question">{esc(item["question"])}</div>'
            f'<a href="{url(item["source"])}" title="{esc(item["alt"])}">'
            f'{esc(item["credit"])}</a></div>')


def figure(data):
    kind = data["kind"]
    require(kind in ("testing", "tracking", "dem4geo", "robotics"), "Unknown research figure")
    question = "<br>".join(esc(line) for line in data["question"].splitlines())
    parts = [f'<figure class="research-figure {kind}">',
             '<div class="figure-layout"><div class="figure-half">',
             f'<h3>{question}</h3>',
             f'<div class="figure-summary">{esc(data["summary"])}</div>']
    if kind == "testing":
        parts += [annotated_image(kind), '<div class="figure-note">Nikon XT H 225 ST scanner '
                  'with a miniature triaxial loading system</div>']
        right = specimen_table(data)
    elif kind == "tracking":
        parts.append(breakage())
        right = gallery(data)
    elif kind == "robotics":
        hero, *examples = data["scenes"]
        parts.append(robotics_scene(hero))
        right = '<div class="tasks">' + "\n".join(map(robotics_scene, examples)) + '</div>'
    else:
        parts += [f'<img class="dem-logo" src="{BASE}/dem4geo/logo.svg" alt="DEM4Geo"/>',
                  annotated_image(kind)]
        right = gallery(data)
    parts += ['</div><div class="figure-half">', right, '</div></div></figure>']
    return "\n".join(parts)
