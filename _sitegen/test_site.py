"""Run with python -B -m unittest _sitegen.test_site. All test edits stay in memory."""
import base64
import json
import re
import runpy
import unittest
from copy import deepcopy

from build import ROOT, read_data, render, validate
from .common import month, url


class SiteTests(unittest.TestCase):
    def setUp(self):
        self.data = read_data(ROOT / "_content")

    def test_sitewide_counter_about_only_map(self):
        self.data["about"]["counter"] = "https://stats.li-ruidong.com"
        pages = render(self.data)
        validate(pages)
        for key, page in pages.items():
            self.assertEqual(page.count('data-counter='), 1)
            self.assertEqual('id="visitor-map"' in page, key == "index.html")
            self.assertEqual('id="visitor-snapshot"' in page, key == "index.html")
            self.assertEqual('id="visitor-geometry"' in page, key == "index.html")
        about = pages["index.html"]
        self.assertLess(about.index("Research Interests"), about.index('id="visitor-map"'))
        self.assertLess(about.index('id="visitor-map"'), about.index('<footer'))
        self.data["about"].pop("counter")
        self.assertNotIn("data-counter=", "".join(render(self.data).values()))

    def test_local_heading_fonts(self):
        pages = render(self.data)
        for page in pages.values():
            head = page.split("</head>", 1)[0]
            href = re.search(r'<link href="(/assets/css/academic-site\.\w+\.css)" rel="stylesheet"', head)[1]
            preload = f'<link rel="preload" href="{href}" as="style"/>'
            self.assertLess(head.index(preload), head.index('rel="stylesheet"'))
        css = (ROOT / href[1:]).read_text(encoding="utf-8")
        self.assertNotIn("fonts.googleapis.com", css)
        self.assertNotIn("fonts.gstatic.com", css)
        for face in ("700-italic", "600-italic", "600-normal"):
            folder = ROOT / "assets/fonts/zilla-slab/v12"
            latin = (folder / f"latin-{face}.woff2").read_bytes()
            self.assertEqual(latin[:4], b"wOF2")
            encoded = base64.b64encode(latin).decode("ascii")
            self.assertIn(f'data:font/woff2;base64,{encoded}"', css)
            extended = folder / f"latin-ext-{face}.woff2"
            self.assertIn("/" + extended.relative_to(ROOT).as_posix(), css)
            self.assertEqual(extended.read_bytes()[:4], b"wOF2")

    def test_contact_emails(self):
        profile = self.data["profile"]
        profile.update(email="main@example.org", secondary_email="also@example.org")
        for page in render(self.data).values():
            self.assertEqual(page.count('href="mailto:main@example.org"'), 1)
            self.assertEqual(page.count('href="mailto:also@example.org"'), 1)
            self.assertLess(page.index('mailto:main@'), page.index('mailto:also@'))
        del profile["secondary_email"]
        self.assertNotIn('also@example.org', render(self.data)["index.html"])
        for invalid in ("not an email", "MAIN@example.org"):
            profile["secondary_email"] = invalid
            with self.assertRaises(ValueError):
                render(self.data)

    def test_job_change_is_not_retroactive(self):
        profile = self.data["profile"]
        education = self.data["cv"]["education"]
        degree = next(r for r in education if r.get("id") == "phd")
        profile.update(institution="Example University", role="Assistant Professor",
                       email="test@example.org", supervisor="", supervisor_url="")
        pages = render(self.data)
        self.assertEqual(len(pages), 8)
        for page in pages.values():
            self.assertIn("Example University", page)
            self.assertIn("mailto:test@example.org", page)
        self.assertIn(degree["institution"], pages["cv/index.html"])
        if "{doctorate}" in str(self.data["about"]["paragraphs"]):
            self.assertIn(degree["institution"], pages["index.html"])
            if degree.get("supervisor"):
                self.assertIn(degree["supervisor"]["name"], pages["index.html"])

    def test_research_links(self):
        topic = self.data["research"]["topics"][0]
        topic["title"] = "Test & verify"
        pages = render(self.data)
        validate(pages)
        self.assertIn("Test &amp; verify", pages["research/index.html"])
        self.assertIn("Test &amp; verify", pages["index.html"])
        self.assertIn('/research/#' + topic["id"], pages["index.html"])

    def test_research_figure_without_controls(self):
        pages = render(self.data)
        validate(pages)
        page = pages["research/index.html"]
        self.assertEqual(page.count('<figure class="research-figure '), 4)
        clips = re.findall(r'data-motion="([^"]+)"', page)
        self.assertEqual(len(clips), 38)
        self.assertEqual(len(set(clips)), 38)
        self.assertEqual(sum("/testing/" in clip for clip in clips), 20)
        self.assertEqual(sum("/dem4geo/compact/" in clip for clip in clips), 9)
        for clip in clips:
            if "/compact/" in clip:
                self.assertIn("/dem4geo/compact/", clip)
                clip = clip.replace("/compact/", "/motion/")
                self.assertTrue((ROOT / clip[1:]).is_file())
            self.assertIn(f'src="{clip.replace("/motion/", "/first/")}"', page)
            original = clip.replace("/motion/", "/").removesuffix(".webp")
            self.assertTrue((ROOT / (original[1:] + ".gif")).is_file())
            self.assertIn(f'srcset="{original}.webp"', page)
        self.assertIn('media="(prefers-reduced-motion: reduce)"', page)
        self.assertIn("/assets/specimens.js?", page)
        self.assertNotIn("/assets/specimens.js?", pages["index.html"])
        self.assertNotIn("/assets/tracking.js", page)
        for sample in ("lentils", "fujian-sand", "coral-sand"):
            stem = f"/assets/img/research/tracking/{sample}-aligned"
            self.assertIn(f'srcset="{stem}.gif"', page)
            self.assertIn(f'data-motion="/assets/img/research/tracking/motion/{sample}-aligned.webp"', page)
            self.assertIn(f'srcset="{stem}.webp"', page)
        self.assertNotIn('.pptx', page)
        for item in self.data["research"]["topics"]:
            question = item["figure"]["question"].replace("\n", "<br>")
            self.assertIn('<h3>' + question + '</h3>', page)
        for panel in page.split('<figure class="research-figure ')[1:]:
            figure = panel.split('</figure>', 1)[0]
            self.assertNotIn("<button", figure)
            if figure.startswith('dem4geo"'):
                self.assertEqual(re.findall(r'<a href="([^"]+)"', figure), ["/resources/#dem4geo"])
                self.assertNotIn('<a ', figure.split('<div class="example-grid">')[1])
            elif not figure.startswith('robotics"'):
                self.assertNotIn("<a ", figure)

    def test_resources_has_static_screenshot_and_looping_examples(self):
        pages = render(self.data)
        validate(pages)
        for page in pages.values():
            self.assertIn('href="/resources/"', page)
        page = pages["resources/index.html"]
        self.assertIn('href="/resources/" class="active" aria-current="page"', page)
        main = page.split('<main ', 1)[1].split('</main>', 1)[0]
        self.assertIn('id="dem4geo"', main)
        self.assertIn('href="/research/#computational-mechanics"', main)
        self.assertIn('6-month trial', main)
        self.assertIn('Trial coming soon', main)
        self.assertEqual(main.count('<figure'), 5)
        self.assertEqual(main.count('.gif"'), 4)
        self.assertEqual(main.count('/dem4geo/compact/'), 4)
        self.assertIn('/dem4geo/interface.png', main)
        self.assertNotRegex(main, r'<button|<form|<dialog|onclick|tabindex|download=')
        self.assertNotIn('<a ', main.split('<p class="related-research">')[0])

    def test_robotics_photographs_keep_their_credits(self):
        scenes = self.data["research"]["topics"][3]["figure"]["scenes"]
        self.assertEqual(len(scenes), 5)
        page = render(self.data)["research/index.html"]
        for scene in scenes:
            self.assertIn('/robotics/' + scene["photo"] + '.jpg', page)
            self.assertIn('href="' + scene["source"].replace("&", "&amp;") + '"', page)
            self.assertIn('>' + scene["credit"] + '</a>', page)
        scenes[0]["credit"] = ""
        with self.assertRaises(ValueError):
            render(self.data)

    def test_research_plain_illustration(self):
        topic = self.data["research"]["topics"][0]
        topic.pop("figure")
        topic.update(image="/assets/img/research/testing/scanner.jpeg", alt="Pressure & strain")
        self.assertIn('alt="Pressure &amp; strain"', render(self.data)["research/index.html"])
        topic["alt"] = ""
        with self.assertRaises(ValueError):
            render(self.data)

    def test_degree_supervisor_precedes_distinction(self):
        rows = self.data["cv"]["education"]
        master = next(r for r in rows if r["title"].startswith("M.Sc."))
        page = render(self.data)["cv/index.html"]
        entry = page.split(master["title"] + "</h3>", 1)[1].split("</article>", 1)[0]
        self.assertLess(entry.index("Supervisor: "), entry.index(master["note"]))
        self.assertLess(entry.index("Prof. " + master["supervisor"]["name"]), entry.index(master["note"]))

    def test_publication_order_and_bibtex_year(self):
        papers = self.data["publications"]
        newest = max(papers, key=lambda row: row["number"])
        page = render(self.data)["publications/index.html"]
        bib = json.loads(page.split('id="publication-bibtex">', 1)[1].split("</script>", 1)[0])
        order = sorted(papers, key=lambda row: -row["number"])
        positions = []
        for row in order:
            pos = page.index(f'id="{row["id"]}"')
            positions.append(pos)
            start = page.rindex('id="journal-year-', 0, pos)
            self.assertTrue(page.startswith(f'id="journal-year-{row["year"]}"', start))
            self.assertIn("year = {" + str(row["year"]) + "}", bib[row["doi"].lower()])
        self.assertEqual(positions, sorted(positions))
        newest["year"] = order[1]["year"] - 1
        with self.assertRaisesRegex(ValueError, "Publication order conflict"):
            render(self.data)

    def test_esi_filter(self):
        papers = self.data["publications"]
        for paper in papers:
            paper.pop("esi_highly_cited", None)
        papers[0]["highlight"] = "Journal Top 10"
        papers[1]["esi_highly_cited"] = True
        page = render(self.data)["publications/index.html"]
        self.assertIn('data-role="esi"', page)
        self.assertEqual(page.count('data-esi="true"'), 1)
        self.assertIn('id="' + papers[1]["id"] + '" data-esi="true"', page)
        self.assertEqual(page.count("ESI Highly Cited Paper"), 1)
        self.assertIn("Journal Top 10", page)
        papers[1]["esi_highly_cited"] = "false"
        with self.assertRaises(ValueError):
            render(self.data)

    def test_new_paper_and_news(self):
        papers = self.data["publications"]
        papers.append(dict(id="test-new-paper", number=max(p["number"] for p in papers)+1,
                           year=2099, title="A test title", authors=["@self", "A. Example*"],
                           journal="Example Journal", doi="10.0000/example-test", bibkey="ExampleTest",
                           abstract="Test <sup>2</sup> & <test>"))
        self.data["news"].append(dict(id="test-news", date="2099-04", paper="test-new-paper", topic="a test"))
        pages = render(self.data)
        validate(pages)
        self.assertIn('/publications/#test-new-paper', pages["news/index.html"])
        self.assertIn("Example Journal", pages["news/index.html"])
        html = pages["publications/index.html"]
        self.assertIn("Test <sup>2</sup> &amp; &lt;test&gt;", html)
        bib = json.loads(html.split('id="publication-bibtex">', 1)[1].split("</script>", 1)[0])
        titles = runpy.run_path(str(ROOT / ".github/scripts/scholar.py"))["titles"](html)
        self.assertEqual(set(titles), set(bib))
        self.assertIn("@article{ExampleTest", bib["10.0000/example-test"])
        papers[-1]["authors"].reverse()
        with self.assertRaisesRegex(ValueError, "first-author"):
            render(self.data)

    def test_teaching_only_supervision_and_conference_names(self):
        self.data["teaching"]["supervision"].append(dict(
            years="2099", title="Ph.D. Research", role="Co-supervisor",
            students=["Test Student"], supervisor="Example Person"))
        event = "Example Academic Conference"
        self.data["profile"]["events"]["dem10"] = event
        pages = render(self.data)
        for text in ("Student Supervision", "Test Student", "Prof. Example Person"):
            self.assertIn(text, pages["teaching/index.html"])
            self.assertNotIn(text, pages["cv/index.html"])
        for page in ("news", "cv", "activities"):
            self.assertNotIn("<em>" + event + "</em>", pages[page + "/index.html"])
        self.assertNotIn('class="publication-number">J', pages["publications/index.html"])

    def test_invalid_inputs(self):
        for stamp in ("2027-00", "2027-13", "2027.02"):
            with self.assertRaises(ValueError):
                month(stamp)
        with self.assertRaises(ValueError):
            url("javascript:example")
        with self.assertRaisesRegex(ValueError, "Missing asset"):
            validate({"index.html": '<img src="/assets/missing-test-file.png">'})
        with self.assertRaisesRegex(ValueError, "missing link target"):
            validate({"index.html": '<a href="/#missing">test</a>'})
        papers = self.data["publications"]
        papers.append(deepcopy(papers[0]))
        with self.assertRaisesRegex(ValueError, "duplicate"):
            render(self.data)

    def test_award_months_and_fold(self):
        # Separate rows for the same month can be out of order in the source.
        self.data["cv"]["awards"] = [
            dict(date="2021-05", title="Outstanding Graduate", issuer="Hunan Province"),
            dict(date="2022-04", title="Scholarship", issuer="University"),
            dict(date="2018-11", title="First Class", issuer="University"),
            dict(date="2022-08", title="Dissertation", issuer="University"),
            dict(date="2021-05", title="Outstanding Graduate", issuer="Central South University"),
            dict(date="2018-12", title="Outstanding Student", issuer="University"),
            dict(date="2018-11", title="Second award", issuer="University"),
            dict(date="2025-07", title="Poster", event="dem10"),
        ]
        page = render(self.data)["cv/index.html"]
        section = page.split('data-section="awards">', 1)[1].split("</section>", 1)[0]
        shown, hidden = section.split('<details class="more-awards">')
        self.assertEqual(shown.count('class="award-item"'), 5)
        self.assertEqual(shown.count('datetime="2021-05"'), 1)
        self.assertEqual(shown.count("Outstanding Graduate"), 2)
        self.assertLess(shown.index("Hunan Province"), shown.index("Central South University"))
        self.assertLess(shown.index("Jul 2025"), shown.index("Aug 2022"))
        self.assertIn(self.data["profile"]["events"]["dem10"], shown)
        self.assertIn("Show 3 earlier awards", hidden)
        self.assertLess(hidden.index("Dec 2018"), hidden.index("Nov 2018"))
        self.assertEqual(hidden.count('datetime="2018-11"'), 1)
        self.assertEqual(hidden.count('class="award-item"'), 3)

    def test_awards_require_month_and_keep_groups_together(self):
        rows = [dict(date="2024-12", title=f"Award {n}", issuer="University") for n in range(5)]
        self.data["cv"]["awards"] = rows
        self.assertNotIn('<details class="more-awards">', render(self.data)["cv/index.html"])
        rows.append(dict(date="2024-10", title="Earlier", issuer="University"))
        self.assertIn("Show 1 earlier award</span>", render(self.data)["cv/index.html"])
        for stamp in ("2018", "2018-00", "2018-13", "2018.12", 2018):
            rows[0]["date"] = stamp
            with self.assertRaises(ValueError):
                render(self.data)

    def test_records(self):
        awards = self.data["cv"]["awards"]
        awards.append(dict(date="2099-01", title="Test award", issuer="Example"))
        self.data["activities"]["reviews"].append("Example test journal")
        self.data["teaching"]["supervision"].append(dict(
            years="2099", title="Test project", role="Supervisor", students=["Student A"]))
        out = render(self.data)
        self.assertIn("Test award", out["cv/index.html"].split('<details class="more-awards">')[0])
        self.assertEqual(out["cv/index.html"].count('class="award-item"'), len(awards))
        self.assertIn("Student A", out["teaching/index.html"])
        self.assertIn("Example test journal", out["activities/index.html"])
        self.data["activities"]["reviews"].append("Example test journal")
        with self.assertRaisesRegex(ValueError, "duplicate"):
            render(self.data)
