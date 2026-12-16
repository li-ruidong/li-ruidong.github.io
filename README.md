# Ruidong Li's academic website

[Live site](https://li-ruidong.com/) | [Repository](https://github.com/li-ruidong/li-ruidong.github.io) | [Content files](_content/) | [GitHub Actions](https://github.com/li-ruidong/li-ruidong.github.io/actions)

**Edit the JSON files in `_content/`, add any attachments to `assets/`, then rebuild and publish the site.** A build turns the data into seven static HTML pages. Editing JSON alone on GitHub leaves the live pages unchanged. The Google Scholar workflow updates citation counts separately.

This repository is public. Keep credentials and unpublished personal information out of it. Upload only files you have permission to share.

## 1. Make and publish an update

Start with the latest `main` branch. In a Git checkout, run `git status` and save any outstanding work before running `git pull --ff-only` on `main`. If you downloaded a ZIP, extract the entire archive first.

1. Find the relevant file in the [content map](#2-content-map). Copy a similar entry and edit its values in a UTF-8 text editor.
2. Open a terminal in the directory containing `build.py`. The build uses Python 3.10 or later and the standard library. On Windows, double-clicking `update.cmd` also runs the build.
3. Preview your edits, then build and check the pages using the commands below.

| Task | Windows PowerShell | macOS or Linux |
|---|---|---|
| Preview without writing HTML | `.\update.cmd --preview` | `python3 build.py --preview` |
| Write changed HTML pages | `.\update.cmd` | `python3 build.py` |
| Check that HTML matches the data | `.\update.cmd --check` | `python3 build.py --check` |

Open [the local preview](http://127.0.0.1:8000/) while the server is running. Stop it with `Ctrl+C` and restart it after editing JSON. If port 8000 is busy, add `--port 8080` and open [port 8080](http://127.0.0.1:8080/). Opening HTML files directly can break paths that start with `/`. The preview requires no API key. Web fonts and citation data may need an internet connection.

A successful check reports `0 changed`. Review the changed files in Git or GitHub Desktop. Commit the edited data, all affected HTML pages and any new or replaced assets together. Replacing a PDF under the same filename may leave the HTML unchanged. Include the PDF in the commit even in that case.

For a new paper and its news entry, the PowerShell commands below illustrate the full build and publishing sequence. Substitute the actual PDF filename and omit any unchanged paths.

```powershell
.\update.cmd
.\update.cmd --check
git status --short
git diff --stat
git add -- _content/publications.json _content/news.json publications/index.html news/index.html assets/pdf/2027_cg1.pdf
git diff --cached --stat
git commit -m "Add a publication and its news entry"
git push origin main
```

If you work from a ZIP, use **Add file > Upload files** in the GitHub repository. Preserve each path relative to the repository root. Check the staged file paths so the outer ZIP folder does not become an extra directory.

After GitHub Pages deploys the commit, open the [live site](https://li-ruidong.com/). Check desktop and mobile layouts, follow the affected links and open any new downloads.

## 2. Content map

| File | What to edit | Where it appears |
|---|---|---|
| [profile.json](_content/profile.json) | Name, role, field, institution, supervisor, email, portrait, profile links, CV path and shared names | All seven pages, including the About introduction and current CV position |
| [about.json](_content/about.json) | Biography and search description | About |
| [research.json](_content/research.json) | Research topics, order, descriptions and optional images | Research and the linked list of topics on About |
| [publications.json](_content/publications.json) | Papers, authors, abstracts, DOIs, PDFs and BibTeX metadata | Publications and journal names in linked news entries |
| [news.json](_content/news.json) | Milestones and selected first-author papers | News |
| [cv.json](_content/cv.json) | Employment, education, awards and funding | Web CV and the doctorate sentence on About |
| [activities.json](_content/activities.json) | Talks, posters and journals reviewed for | Activities |
| [teaching.json](_content/teaching.json) | Courses, projects and students | Teaching |

The root `index.html` and the six section-level `index.html` files are generated. The next build can overwrite direct edits. **Keep existing IDs stable** when renaming entries so bookmarks and links continue to work.

JSON requires straight double quotes around keys and strings. Separate records with commas and omit the comma after the last record. Use `"2027-03"` for a month and `"2027"` where only a year is known. Publication years and J numbers are integers.

## 3. Add a journal article

Add one object to the array in `publications.json`. Replace the sample values with details from the published paper.

```json
{
  "id": "example-particle-tracking",
  "number": 20,
  "year": 2027,
  "title": "Example article title",
  "authors": ["@self", "Example Author*", "Second Author"],
  "journal": "Example Journal",
  "volume": "12",
  "issue": "3",
  "pages": "100123",
  "doi": "10.0000/example.2027.100123",
  "pdf": "/assets/pdf/2027_cg1.pdf",
  "bibkey": "Li2027Tracking",
  "abstract": "Replace with the original English abstract."
}
```

- **Identity and order.** Use a unique `id` beginning with a letter or digit. Letters, digits, hyphens and underscores are allowed. The example links to `/publications/#example-particle-tracking`. Assign the next unused `number` and leave earlier numbers unchanged. The site displays a number followed by a period and sorts by year, then by publication number, both descending.
- **Year and source.** Use the journal issue year. Paper 19 appears under 2027 even though its PDF filename begins with 2026. Supply the bare DOI without the URL prefix. Enter the volume, issue, page range or article number as strings. Omit unavailable optional fields. An issue requires a volume.
- **Authors.** Preserve the published order. Use `@self` exactly once for Ruidong Li, whose name appears in bold with an underline. Append `*` to each corresponding author, including `@self*` when applicable. The first entry determines first authorship.
- **Full text.** Put a shareable PDF in [assets/pdf/](assets/pdf/). Use the year, journal abbreviation and sequence number, such as `2027_cg1.pdf` or `2027_cg2.pdf`. Check that the name is unused. An official HTTPS full-text URL also works. If no PDF is available, omit both `pdf` and `pdf_title`.
- **Abstract.** Paste the original English abstract into `abstract`. Readers can expand it on the page. Paired `<sub>`, `<sup>` and `<i>` tags support scientific notation. Omit other webpage markup.
- **BibTeX.** Choose a unique `bibkey`. The generator uses the article metadata for BibTeX. For a compound surname or a different indexed spelling, use an override such as `"bib_names": {"@self": "Li, Rui-Dong"}`. This changes only the citation export. Use the optional `highlight` field for a short note on the page.
- **ESI Highly Cited Papers.** Set `"esi_highly_cited": true` on a paper after confirming its ESI designation. This adds the star and includes the paper in the ESI filter. Omit the field to remove that designation. Other journal honors use `highlight` and do not count toward the ESI total. Google Scholar citation counts do not determine ESI status.

The publication list supplies the filter counts and year options. Add a news entry separately if you want to feature a first-author paper.

## 4. Add news and reuse conference names

Add an object to `news.json` with a unique `id`, a `date` and exactly one of `text`, `paper` or `doi`. News appears in reverse chronological order. Entries from the same month keep their order in the file. The site updates the timeline and filter counts automatically. The optional `note` field adds a date tooltip.

### Milestones

Use `**text**` for emphasis in the highlight color and `*text*` for italics. This example uses the existing conference and award details. Update that record in place to avoid a duplicate.

```json
{
  "id": "news-2025",
  "date": "2025-07",
  "text": "I received the **Best Poster Award** at the {events.dem10}.",
  "note": "Award: July 2025"
}
```

Store the full conference name without a parenthetical abbreviation in `profile.json` under `events`. The reference `{events.dem10}` in News and `"event": "dem10"` in CV and Activities use that same name. Historical school references such as `{schools.polyu}` remain independent of the current affiliation.

### First-author journal articles

Set `paper` to the publication ID and write `topic` as a short phrase that follows "My paper on". The site supplies the journal name and article link. Use the announcement month, which can differ from the issue date.

```json
{
  "id": "news-example-tracking",
  "date": "2027-03",
  "paper": "example-particle-tracking",
  "topic": "particle tracking in granular materials"
}
```

### Conference proceedings

The Publications page lists journal articles. For a separate conference announcement, follow the IACMAG entry in `news.json` and supply `doi`, `proceedings` and `topic`. Check first authorship manually for this type of entry.

## 5. Update the current position

Set the preferred address in `email` in `profile.json`. The optional `secondary_email` appears below the preferred address on all seven pages, including the web CV. Use only the preferred address in the downloadable CV. Update the Word file and export a new public PDF when that address changes.

For a correction to the current role, edit `profile.json` once. The CV entry with `"use_profile": true` reads the role, institution and supervisor from that file.

**When moving to a new position, save the former position first.**

1. In the `work` array in `cv.json`, remove `use_profile` from the former position. Enter its original `title`, `institution` and optional `supervisor` object with `name` and `url`. Set `end` to the actual final month. The Research Assistant entry shows this format.
2. Add a new entry at the start of `work`, for example `{"start":"2027-09","end":"Present","location":"Example City","use_profile":true}`.
3. Update `role`, `field`, `institution`, `email`, `supervisor` and `supervisor_url` in `profile.json`. Omit "Prof." from the name. If there is no supervisor, set both supervisor fields to empty strings. Use site-root paths for `portrait` and `cv_pdf`.
4. Check the shared profile, contact links, About introduction, both CV positions and historical news. Keep the teaching institution accurate for the courses listed.

The About introduction uses `{position}`, `{institution}`, `{collaboration}` and `{doctorate}`. The doctorate comes from the single `education` entry in `cv.json` with `"id": "phd"`. Its original institution and supervisor remain on record when the current position changes. Check the English article, title and pronouns after a change.

## 6. Maintain the CV, research images, activities and teaching

**The web CV and downloadable PDF are maintained separately.** Replace [Ruidong-Li-CV-English.pdf](assets/cv/Ruidong-Li-CV-English.pdf) using the same filename and capitalization, or update `cv_pdf` in `profile.json` if the path changes. The build leaves the PDF contents untouched.

Keep the editable CV and private PDF outside the repository. The public copy should show only the university email address and personal website as contact details. Before publishing, check the visible text, links and document properties for private phone numbers and dates of birth. Open the live download after deployment to confirm the replacement.

- **CV.** The `work`, `education` and `funding` arrays display in file order. Awards appear newest first, with the latest four visible and the rest expandable. A sample entry is `{"date":"2027-03","title":"Example Award","issuer":"Example Society"}`.
- **Research.** The `topics` array controls numbering and order. Each `title` also appears on About. Use `description` for the research text and an `icon` key from [_sitegen/icons.json](_sitegen/icons.json). To add an image or transparent GIF, put it in [assets/img/research/](assets/img/research/) and add `"image": "/assets/img/research/example.gif", "alt": "Description of the experiment"` to the topic. Omit both fields for a text-only entry.
- **Activities.** For `talks` and `posters`, enter `date`, `location`, `title` and either `venue` or `event`. The optional `links` object can hold PDF and ResearchGate URLs. In `reviews`, list journal names only. The generator sorts them alphabetically and rejects duplicates.
- **Teaching.** Each entry under `courses` uses `years`, `title`, `role` and `code`. The `supervision` list appears only on the Teaching page. Each entry contains years, a student category as the title, a role and a students array. Names appear below the category. For joint supervision, the optional supervisor field holds the lead supervisor's name without a title. List current projects first. Update the downloadable CV separately.

## 7. Check citations and troubleshoot

The [Scholar workflow](.github/workflows/scholar.yml) is scheduled for 06:23 Hong Kong time daily. It also runs when changes to `publications/index.html` reach `main`. It reads the generated page, uses the `SERPAPI_KEY` GitHub Actions secret and writes a public snapshot to the `scholar-data` branch. Keep the key out of local data, scripts and commit history. Citation counts may be unavailable until Google Scholar indexes a new paper and the workflow matches it.

| Symptom | What to check |
|---|---|
| JSON error with a line and column | Check quotes, commas and brackets on that line and the preceding line. Escape a literal double quote as `\"`. |
| `Missing asset` or `Check asset letter case` | Check the directory, filename, extension and exact capitalization. |
| `duplicate` or `unknown publication` | Check article IDs, publication numbers, DOIs, BibTeX keys, news references and repeated journal names. |
| `first-author` | Confirm the published author order. For a co-authored paper where Ruidong Li is not first, keep the paper and remove the linked news entry. |
| `Outdated HTML` | Build again, review the diff and include all affected HTML files in the commit. |
| The live site still shows old content | Check the commit on `main` and the Pages deployment. Refresh with `Ctrl+F5`. For citation updates, check GitHub Actions separately. |
| A published change needs to be undone | Revert the relevant commit in GitHub Desktop or run `git revert <commit-hash>`, then push the revert. |

### Visitor map

The map appears on About, immediately after Research Interests. The counter covers all seven pages on the canonical site. A visible page load counts once. Reloading counts again. Switching tabs, selecting a place or changing the reporting period does not add views. A page view does not identify an individual. Private network services and filtering can affect location and totals.

**All time** starts with the first recorded view. **Last 30 days** includes the current Hong Kong calendar day and the preceding 29 days. Unknown locations contribute to page views but not the number of countries and regions. The map uses representative points for regions, not precise visitor locations.

- The Cloudflare Worker stores a date, a two-letter region code and a view count, plus the start date. It folds older counts into regional totals. The application does not store IP addresses, browser identifiers, referring URLs or cookies. The Worker skips common automated clients, Do Not Track and Global Privacy Control signals. The read-only [summary endpoint](https://stats.li-ruidong.com/stats) returns aggregates. The site includes a dated copy of the public totals and map so that a blocked request cannot hide the section. The browser keeps its latest successful aggregate without the viewer’s location. A successful count returns the approximate network region to that browser only. The label is not a claim about the device’s physical location.
- For routine edits no login is needed. Set `counter` in [about.json](_content/about.json) to the approved public stats origin or remove it to disable counting and the map. Rebuild the seven pages with `python build.py`. The browser script and styles live in [visitor-map.js](assets/visitor-map.js) and [visitor-map.css](assets/css/visitor-map.css).
- Worker deployments are separate from GitHub Pages. To update the backend, use the existing Cloudflare account and run `npx wrangler deploy` from [_visitor](_visitor/). Keep the Worker, class, binding and object names unchanged to preserve totals. The [Pages entry point](_visitor/pages/) connects stats.li-ruidong.com to the same database through a Durable Object binding. Deploy it with `npx wrangler pages deploy --project-name li-ruidong-stats --branch main` from that directory after changing the HTTP handler. Test the read-only /stats and /ready endpoints. The frontend checks availability before sending a single view request and can switch to either Cloudflare address. Do not commit local configuration, authorization tokens or Wrangler state.
- At release time, refresh [the fallback snapshot](_content/visitor-snapshot.json) from the public /stats response and set `asOf` to the time of retrieval in ISO 8601 with a timezone. Never use the personalized POST response for this file. Rebuild the site. Live counting does not depend on refreshing this file.
- The dot map uses projected [Natural Earth](https://www.naturalearthdata.com/) boundaries from [world-atlas](https://github.com/topojson/world-atlas) and ISO codes and geographic reference points from [world-countries](https://github.com/mledoze/countries) under [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). The derived [map data](assets/visitor-world.json) is available under the same license.

### For code maintainers

[build.py](build.py) is the entry point. The shared page structure lives in [_sitegen/layout.html](_sitegen/layout.html), the rendering code in [_sitegen/](_sitegen/) and the styles and browser scripts in [assets/](assets/). Preserve [CNAME](CNAME), existing article IDs, the [citation script](.github/scripts/scholar.py) and the [Scholar workflow](.github/workflows/scholar.yml).

After a template or generator change, run `python -B -m unittest _sitegen.test_site` with Python 3.10 or later. The test edits stay in memory. Rebuild and run `--check` before publishing.
