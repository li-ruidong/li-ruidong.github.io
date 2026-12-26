# Website maintenance guide

[Live site](https://li-ruidong.com/) · [Source files](_content/) · [Deployment history](https://github.com/li-ruidong/li-ruidong.github.io/actions)

Use this guide for Ruidong Li’s academic website and the matching public CV. Start from the latest `main`. Check the requested scope before editing. A preview stays local until publication is authorized.

[Section rules](#section-rules) · [Release checklist](#release-checklist) · [Build and publish](#1-make-and-publish-an-update) · [Sources](#2-content-map) · [Papers](#3-add-a-journal-article) · [News](#4-add-news-and-reuse-conference-names) · [Positions](#5-update-the-current-position) · [CV and other sections](#6-maintain-the-cv-research-activities-and-teaching) · [Troubleshooting](#7-check-citations-and-troubleshoot)

## Section rules

Keep one published record per item. Look for the existing DOI, event, role or degree before adding a row. Preserve the current typeface, palette, layout, stable links and wording outside the requested change. Write website copy and repository documentation in English.

| Section | Editorial rule | Also check |
|---|---|---|
| Shared profile | Use **Ruidong Li**, **Postdoctoral Fellow**, **Civil Engineering** and **The Hong Kong Polytechnic University**. Use **Prof.** in labels. Keep the preferred university address first. | Portrait, role, both contact links on all eight pages, About introduction, current job, public CV header. |
| About | Keep a short first-person introduction. Reuse the profile, doctorate and research links. Keep the dot map below Research Interests. | Verify the doctorate link and each topic anchor on mobile. |
| Research | Keep four distinct topics in their approved order. Describe the question and contribution. Keep examples illustrative. | About lists the same topics. Match the Research Interests table in Word when a topic changes. |
| Publications | Include journal articles only. Sort by year, then number, newest first. Use plain numbers. Keep the original abstract, the author order, correspondence marks and DOI. | Update Word and PDF in the same release. Check filters, search, both sort directions, BibTeX and the first year boundary. |
| News | Use the month of the event. Only first-author articles qualify for a paper announcement. Use “My paper on …”. | Link to the paper ID. A co-authored paper alone changes neither News nor the first-author count. |
| Web CV | Keep Work Experience before Education, then Awards & Honors and Grants & Funding. In Education, list the supervisor before graduation honors. | Match dates, roles, supervisors, awards and grant amounts in Word and PDF. Keep student supervision on Teaching. |
| Activities | Group oral presentations, posters and journal reviewing separately. List journal titles only. | Update Academic Service and the reviewer count in Word for a new journal. |
| Teaching | Show student groups and names first, then courses. Keep the navigation label Teaching. | Mirror confirmed supervision roles and dates in the public Word and PDF. |
| Resources | Keep DEM4Geo linked to Research 03. Show its interface and four looping examples without zoom controls. | Keep the trial marked as coming soon until a release is ready. |
| Downloadable CV | Maintain the editable Word tables privately. Export the public PDF to the existing path. | Check links, full page layout and public contact details. The HTML build cannot regenerate the PDF. |
| Visitor map and citations | Preserve the live counters, fallback data and filters during content edits. | Use the [maintenance notes](#7-check-citations-and-troubleshoot) for changes to either service. |
| Local previews | Keep unreleased software, test downloads, trial records, keys, feedback and administration tools outside the public repository. | A local preview never adds a navigation item or publishes a package. |

## Release checklist

1. **Confirm the facts.** Record which source or author instruction establishes each changed field. Resolve a conflicting year or name before release. Check whether Word, PDF, News and other pages also need changes.
2. **Edit the source.** Update `_content/` and approved assets. Preserve IDs. For CV changes, use the latest matching public Word copy and export a fresh PDF.
3. **Run the checks.** The first three commands use Python 3.10+ and the standard library. The last command checks the public CV using `pypdf`. Substitute the actual local Word path. Keep that file outside this public repository.

   ```sh
   python -B build.py
   python -B build.py --check
   python -B -m unittest _sitegen.test_site
   python -B -m _sitegen.check_cv "../Ruidong-Li-Public-CV.docx"
   ```

   Install the optional CV reader with `python -m pip install pypdf` in the same environment if needed. The checker compares the public contact address, M.Sc. supervisor placement, paper counts, numbers, year headings, citation years and DOI text in Word and PDF. It also checks PDF DOI targets. Check author and title accuracy against the original article separately.

4. **Inspect the result.** Preview at phone and desktop widths. Check both sides of an inserted row, the first and last item under each affected year and the order of labels. Open the PDF and inspect every page for broken rows, clipped links and stray headings.
5. **Review the release.** Include source, generated HTML, any affected templates or tests, and the approved PDF together. Keep credentials, drafts, editable CVs and backups out of the commit. Compare the changed paths with the requested scope.
6. **Verify the live result.** After Pages finishes, open the changed URLs and download the public PDF again. Compare it with the approved export. Check the new paper’s position, year, working links and the M.Sc. entry in each affected format. Keep a local copy of the matching Word file and source revision.

## 1. Make and publish an update

Use the GitHub connection or authenticated Git in the background. Publish each approved update in one commit. Keep the user's desktop and browser free. If publishing access is unavailable, retain the verified changes together and report what remains pending.

Start with the latest `main` branch. In a Git checkout, run `git status` and save any outstanding work before running `git pull --ff-only` on `main`. If you downloaded a ZIP, extract the entire archive first.

1. Find the relevant file in the [content map](#2-content-map). Copy a similar entry and edit its values in a UTF-8 text editor.
2. Open a terminal in the directory containing `build.py`. The build uses Python 3.10 or later and the standard library. On Windows, double-clicking `update.cmd` also runs the build.
3. Preview your edits, then build and check the pages using the commands below.

| Task | Windows PowerShell | macOS or Linux |
|---|---|---|
| Preview without writing HTML | `.\update.cmd --preview` | `python3 build.py --preview` |
| Write changed HTML pages | `.\update.cmd` | `python3 build.py` |
| Check that HTML matches the data | `.\update.cmd --check` | `python3 build.py --check` |

Open [the local preview](http://127.0.0.1:8000/) while the server is running. Stop it with `Ctrl+C` and restart it after editing JSON. If port 8000 is busy, add `--port 8080` and open [port 8080](http://127.0.0.1:8080/). Opening HTML files directly can break paths that start with `/`. The preview requires no API key. Citation data may need an internet connection.

The site serves [Zilla Slab v12](assets/fonts/zilla-slab/v12/) locally with its [SIL Open Font License](assets/fonts/zilla-slab/v12/OFL.txt). The [layout generator](_sitegen/layout.py) preloads the main stylesheet. It embeds the three Latin WOFF2 faces for the name and headings so the first paint uses the intended fonts. Keep the embedded data identical to the matching font files. Latin Extended loads only when needed. When editing the stylesheet, start from the version in the generator and use the first ten hexadecimal digits of its SHA-256 hash with LF line endings for the new filename.

A successful HTML check reports `0 changed`. Review the changed files in Git. Commit the edited data, all affected HTML pages and any new or replaced assets together. Replacing a PDF under the same filename may leave the HTML unchanged. Include the PDF in the commit even in that case.

For a new first-author paper with an approved news entry, the PowerShell commands below illustrate the full build and publishing sequence. Substitute the actual PDF filename and omit any unchanged paths.

```powershell
.\update.cmd
.\update.cmd --check
git status --short
git diff --stat
git add -- _content/publications.json _content/news.json publications/index.html news/index.html
git add -- assets/pdf/2027_cg1.pdf assets/cv/Ruidong-Li-CV-English.pdf
git diff --cached --stat
git commit -m "Add a first-author paper, news entry and updated CV"
git push origin main
```

When working from a ZIP, compare the extracted files with the latest `main`. Apply only the approved changes at their original paths. Before publishing, check the branch head again. If it has advanced, reconcile the changes and repeat the checks. Keep the branch history intact.

After GitHub Pages deploys the commit, open the [live site](https://li-ruidong.com/). Check desktop and mobile layouts, follow the affected links and open any new downloads.

## 2. Content map

| File | What to edit | Where it appears |
|---|---|---|
| [profile.json](_content/profile.json) | Name, role, field, institution, supervisor, email, portrait, profile links, CV path and shared names | All eight pages, including the About introduction and current CV position |
| [about.json](_content/about.json) | Biography and search description | About |
| [research.json](_content/research.json) | Research topics, order, descriptions and optional images | Research and the linked list of topics on About |
| [publications.json](_content/publications.json) | Papers, authors, abstracts, DOIs, PDFs and BibTeX metadata | Publications and journal names in linked news entries |
| [news.json](_content/news.json) | Milestones and selected first-author papers | News |
| [cv.json](_content/cv.json) | Employment, education, awards and funding | Web CV and the doctorate sentence on About |
| [activities.json](_content/activities.json) | Talks, posters and journals reviewed for | Activities |
| [teaching.json](_content/teaching.json) | Courses, projects and students | Teaching |
| [resources.json](_content/resources.json) | DEM4Geo description, trial status, interface guide, simulation examples and research link | Resources |

The root `index.html` and the six section-level `index.html` files are generated. The next build can overwrite direct edits. **Keep existing IDs stable** when renaming entries so bookmarks and links continue to work.

JSON requires straight double quotes around keys and strings. Separate records with commas and omit the comma after the last record. Use `"2027-03"` for a month and `"2027"` where only a year is known. Publication years and article numbers are integers.

## 3. Add a journal article

### Resolve the year before assigning a number

1. Search by bare DOI, then by title. A ResearchGate or repository copy of the same paper belongs to the existing entry. Preserve its ID and number when correcting metadata.
2. For a new paper, confirm the display year from the journal issue or an explicit author instruction. The early online date, DOI suffix, acceptance date and PDF filename can all differ. If the issue year is still unknown, confirm it with the author before assigning an ambiguous year. Leave unverified volume, issue and pages empty by omitting the fields.
3. For a new leading entry, use the highest existing number plus one. Place it first in the correct year in the JSON and Word table. Keep the citation year, year heading, BibTeX year and website consistent. Check the year embedded in the BibTeX key as well. Move the entire Word row with its DOI hyperlink. Keep the year heading above the first paper only.
4. Read the list from top to bottom. A larger number must never appear below a smaller number in the default view. The build rejects that inversion. For a genuine historical addition, agree on placement and numbering first. Never change a publication year to make a number fit.
5. Update the selected-article and first-author totals in Word. Verify the website’s derived counts and filters. Preserve all existing distinctions and abstracts. A new paper does not by itself establish a citation count, an ESI designation or a news item.

**Reference case.** Paper 20 (rubber properties, DOI `10.1139/cgj-2026-0986`) uses 2027 as confirmed by the author. Paper 19 (pipeline frost heave) also uses 2027. Paper 18 (shear path and consolidation history) starts 2026. The correct sequence across this boundary is **2027 → 20, 19 → 2026 → 18**. Leave the “2026” inside each DOI intact.

### Enter the record

Add one object to the array in `publications.json`. The sample is illustrative. Recalculate the next number each time and replace every example value with verified data.

```json
{
  "id": "example-particle-tracking",
  "number": 21,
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

- **Identity and order.** Use a unique `id` beginning with a letter or digit. Letters, digits, hyphens and underscores are allowed. The example links to `/publications/#example-particle-tracking`. Assign the next unused `number` and leave earlier numbers unchanged. The site displays a number followed by a period and sorts by year, then by publication number, both descending. The reader can switch to oldest first or sort by citations without renumbering the articles.
- **Year and source.** Apply the year rule above. Supply the bare DOI without the URL prefix. Enter the volume, issue, page range or article number as strings. Omit unavailable optional fields. An issue requires a volume.
- **Authors.** Preserve the published order. Verify the title, byline, author affiliations and corresponding author marks from the article or publisher record. Use `@self` exactly once for Ruidong Li, whose name appears in bold with an underline. Append `*` to each corresponding author, including `@self*` when applicable. The first entry determines first authorship.
- **Full text.** Put a shareable PDF in [assets/pdf/](assets/pdf/). Use the year, journal abbreviation and sequence number, such as `2027_cg1.pdf` or `2027_cg2.pdf`. Check that the name is unused. An official HTTPS full-text URL also works. For restricted publisher links, use `pdf_title` to indicate possible institutional access. If no PDF is available, omit both `pdf` and `pdf_title`.
- **Abstract.** Paste the original English abstract into `abstract`. If it is missing, obtain the original text before adding the entry. Never substitute a summary. Readers can expand it on the page. Paired `<sub>`, `<sup>` and `<i>` tags support scientific notation. Omit other webpage markup.
- **BibTeX.** Choose a unique `bibkey`. The generator uses the article metadata for BibTeX. For a compound surname or a different indexed spelling, use an override such as `"bib_names": {"@self": "Li, Rui-Dong"}`. This changes only the citation export. Use the optional `highlight` field for a short note on the page.
- **ESI Highly Cited Papers.** Set `"esi_highly_cited": true` on a paper after confirming its ESI designation. This adds the star and includes the paper in the ESI filter. Omit the field to remove that designation. Other journal honors use `highlight` and do not count toward the ESI total. Google Scholar citation counts do not determine ESI status.

The publication list supplies the filter counts and year options. Add a news entry separately if you want to feature a first-author paper.

## 4. Add news and reuse conference names

Add an object to `news.json` with a unique `id`, a `date` and exactly one of `text`, `paper` or `doi`. News appears in reverse chronological order. Entries from the same month keep their order in the file. The site updates the timeline and filter counts automatically. The optional `note` field adds a date tooltip.

### Milestones

Distinguish an offer, an award and a position actually held. The MIT Postdoctoral Associate offer, the FAPESP fellowship and the Postdoctoral Fellow appointment are three separate records. The defense date and the degree end date are also separate. Keep event names in upright type and use the full conference name without the trailing DEM10 abbreviation.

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

Set `paper` to the publication ID and write `topic` as a short phrase that follows "My paper on". The site supplies the journal name and article link. Use the announcement month, which can differ from the issue date. Preserve the existing single highlight color.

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

Use **Postdoctoral** consistently. Distinguish **Postdoctoral Associate** at MIT from **Postdoctoral Fellow** at The Hong Kong Polytechnic University. Set the preferred address in `email` in `profile.json`. The optional `secondary_email` appears below the preferred address on all eight pages, including the web CV. Use only the preferred address in the downloadable CV. Update the Word file and export a new public PDF when that address changes.

For a correction to the current role, edit `profile.json` once. The CV entry with `"use_profile": true` reads the role, institution and supervisor from that file.

**When moving to a new position, save the former position first.**

1. In the `work` array in `cv.json`, remove `use_profile` from the former position. Enter its original `title`, `institution` and optional `supervisor` object with `name` and `url`. Set `end` to the actual final month. The Research Assistant entry shows this format.
2. Add a new entry at the start of `work`, for example `{"start":"2027-09","end":"Present","location":"Example City","use_profile":true}`.
3. Update `role`, `field`, `institution`, `email`, `supervisor` and `supervisor_url` in `profile.json`. Omit "Prof." from the name. If there is no supervisor, set both supervisor fields to empty strings. Use site-root paths for `portrait` and `cv_pdf`.
4. Check the shared profile, contact links, About introduction, both CV positions and historical news. Keep the teaching institution accurate for the courses listed.

The About introduction uses `{position}`, `{institution}`, `{collaboration}` and `{doctorate}`. The doctorate comes from the single `education` entry in `cv.json` with `"id": "phd"`. Its original institution and supervisor remain on record when the current position changes. Check the English article, title and pronouns after a change.

## 6. Maintain the CV, research, activities and teaching

### Web CV and public Word file

The `work`, `education` and `funding` arrays in `cv.json` display in file order. Keep the most recent entry first. Awards sort automatically by date. The current degree and job templates use separate rules for the placement of notes.

Use the latest public Word file that matches the current download. Make an editable copy before changing it. Work with complete table rows so alignment, column widths, date styles and hyperlinks survive. Keep the established three-page format while it fits. If it stops fitting, review pagination before reducing type size or removing content.

| Item | Order and wording |
|---|---|
| Work Experience | Date range and location, role, institution, duties where present, supervisor. Use the real title for each job. An offer stays in News. |
| Education | Degree and institution, academic details such as the thesis if present, supervisor, then graduation honors or membership. Keep the visiting period as its own entry. |
| M.Sc. | **M.Sc. in Civil Engineering** at The Hong Kong Polytechnic University, then **Supervisor: Prof. Zhen-Yu Yin.**, then **Graduated with Distinction**. Keep the dissertation award in the final line in Word. |
| Awards & Honors | [Group awards by month](#awards--honors). Keep the FAPESP fellowship as a regular award with no extra emphasis. Check the visible and expanded lists. |
| Grants & Funding | Keep each project’s year, role, funder, currency and amount. Recompute the number of grants and combined totals by currency in the public CV. |
| Teaching & Supervision | Use the Teaching page as the source for roles and student names. Keep this section in the downloadable CV and off the web CV. |
| Academic Service | Follow the current Activities list. Update both columns and the count when reviewing a new journal. |
| Publications | Copy a row from the same year. Bold **Li RD**, retain superscript correspondence marks and italic journal titles. Check DOI text and link separately. Move year dividers with care. Keep the dated metrics line tied to its actual observation date. |

**Public contact policy.** Show only the preferred university email as an email address, the canonical `li-ruidong.com` website and the existing ORCID. Exclude private telephone numbers, date of birth, alternate email, comments, revision history and private document properties. Preserve the shared portrait on the site. Keep the public CV photo-free.

**Export.** Use Word to export [Ruidong-Li-CV-English.pdf](assets/cv/Ruidong-Li-CV-English.pdf). Keep the filename and capitalization consistent with `profile.cv_pdf`. Run the [release checklist](#release-checklist) against both documents. Keep the Word source outside the repository.

### Awards & Honors

Edit the `awards` array in [cv.json](_content/cv.json). Keep one record per award. Each record needs a confirmed month in `YYYY-MM`, a title and either an `issuer` or an `event` key from [profile.json](_content/profile.json). Confirm an unknown month with the author. Year-only dates remain valid in other sections such as funding.

- **Date and order.** Use `2018-12` for Outstanding Student at Central South University and `2018-11` for its First Class Scholarship. The site sorts months newest first. Awards in the same month keep their order in the file.
- **Grouping.** Display the month once. Keep every title and issuer on its own pair of lines, even when two titles match. The two Outstanding Graduate awards in May 2021 have different issuers. Preserve both records.
- **Layout.** Keep the date on the left on desktop and above the group on phones. Use a small gap within a month, more space and a thin rule between months. Keep the existing typeface and colors. Scope styling to the CV in [academic-records.css](assets/css/academic-records.css).
- **Expansion.** Show the latest four awards, including any others in the fourth award’s month. Never split a month at the fold. The link counts hidden awards, not months. Omit the link when all awards are visible.
- **Verification.** Rebuild and run the [release checks](#release-checklist). Expand and collapse the list on desktop and mobile. Verify the month order, issuers and hidden count. A change to the shared stylesheet also refreshes the stylesheet version in News and Teaching. Preserve the compact year ranges in the downloadable CV when only a web month changes.

### About and Research

Edit the biography and search description in `about.json`. Keep the first-person narrative and profile placeholders. Edit `intro` and `topics` in `research.json`. Each topic’s title and ID also provide the About link. Retain the existing four areas unless the author approves a change.

1. **In Situ Testing and Micromechanics** covers experimental observations and particle-scale mechanisms.
2. **AI for Science and Engineering** covers method development and applications beyond imaging and tracking. Keep “AI” concise.
3. **High-Performance Computational Mechanics** covers GPU-accelerated and multiscale simulation.
4. **Digital Twins, Robotics and Embodied Intelligence** describes the research questions without naming a software platform.

Use “particles” consistently in research prose. Preserve published titles and abstracts verbatim. Keep the shared sidebar portrait and the four topic anchors. Keep live figure text in `_content/research.json`, with annotations and layout in `_sitegen/figures.py` and `_sitegen/research.css`. Keep each source GIF and its reduced-motion WebP poster in the original folder. In each section, `first/` holds lightweight first-frame previews and `motion/` holds lossless animated WebP copies. Preserve the lossless copies, transparency, dimensions, frame delays and looping. The nine DEM4Geo examples use smaller `dem4geo/compact/` playback copies. Their visible RGB channels differ by at most two levels out of 255 from the originals. Keep the pressure series synchronized and defer background downloads for DEM4Geo until the tracking examples have finished loading. Use responsive photo sizes from `optimized/` where supplied. `assets/specimens.js` starts the pressure columns together after loading. Check both phone and desktop layouts. For lentils, Fujian sand and coral sand, keep the original transparent files. The `-aligned` GIFs and WebP posters use the page background (#fcfbf7) and align the lower specimen edge for native playback. This alignment does not establish the motion of the loading platens. Keep each robotics image with its alt text, credit and source URL. The editable PowerPoint file is versioned at `_sources/research/Research-01-03.pptx`. It is public in this repository and has no download link on the Research page. Use icon keys from [_sitegen/icons.json](_sitegen/icons.json).

### Resources

Use `/resources/` for navigation. The static alias `resources/dem4geo/index.html` directs shared links to `/resources/#dem4geo`. Keep the target in sync with the link in Research 03. Choose examples by filename stem from `assets/img/research/dem4geo/`. Each uses a looping WebP in `compact/`, a GIF fallback and a still WebP for reduced motion. The screenshot and examples are display-only. Check that clicking or tapping them has no effect. Keep the Documentation disclosure usable on phones.

The planned Windows trial lasts six months. Until release, show availability as text only. Keep test forms, installers, private registration records and license keys out of this public site. Only enable registration, downloads and feedback after those services are ready and approved for publication.

### Activities

Add talks and posters at the top of their respective arrays in reverse chronological order. The generator preserves the supplied order. Include `date`, `location`, `title` and exactly one of `venue` or `event`. Use `event` for a conference shared with other pages. Add verified PDF or ResearchGate links in `links`. For `reviews`, add each journal title once, without the publisher or journal type. The build alphabetizes and checks duplicates.

### Teaching

Keep `institution` historically accurate. Within `supervision`, put current students first. Use **Ph.D. Student** and **Undergraduate Students (Final Year Projects)** as group headings with `students` underneath. Supply `years`, `title` and the confirmed `role`. Use **Co-supervisor** for formally confirmed joint supervision. Omit the lead supervisor for the current Ph.D. entry. Use `courses` for the course title, code, years and actual teaching role. Update the Word table separately.

## 7. Check citations and troubleshoot

The [Scholar workflow](.github/workflows/scholar.yml) is scheduled for 06:23 Hong Kong time daily. It also runs when changes to `publications/index.html` reach `main`. It reads the generated page, uses the `SERPAPI_KEY` GitHub Actions secret and writes a public snapshot to the `scholar-data` branch. Keep the key out of local data, scripts and commit history. Citation counts may be unavailable until Google Scholar indexes a new paper and the workflow matches it. Missing counts remain unknown. The profile totals and annual trend cover the full Scholar profile. A filtered list can have a different total. Keep the annual chart expanded by default. Preserve article anchors, the DOI link and the `.publication-title` element used for matching. If the Scholar profile changes, update its ID in `profile.json`, `.github/scripts/scholar.py` and `assets/scholar-metrics.js` together.

| Symptom | What to check |
|---|---|
| JSON error with a line and column | Check quotes, commas and brackets on that line and the preceding line. Escape a literal double quote as `\"`. |
| `Missing asset` or `Check asset letter case` | Check the directory, filename, extension and exact capitalization. |
| `duplicate` or `unknown publication` | Check article IDs, publication numbers, DOIs, BibTeX keys, news references and repeated journal names. |
| `first-author` | Confirm the published author order. For a co-authored paper where Ruidong Li is not first, keep the paper and remove the linked news entry. |
| `Publication order conflict` | Verify the publication year and both neighboring numbers. Check the first year boundary in the Word file and the PDF. |
| CV comparison fails | Check that the Word file is the public copy and the PDF was exported after the last edit. Inspect the reported entry in both files. |
| `Outdated HTML` | Build again, review the diff and include all affected HTML files in the commit. |
| The live site still shows old content | Check the commit on `main` and the Pages deployment. Refresh with `Ctrl+F5`. For citation updates, check GitHub Actions separately. |
| A published change needs to be undone | Revert the relevant commit in GitHub Desktop or run `git revert <commit-hash>`, then push the revert. |

### Visitor map

The map appears on About, immediately after Research Interests. The counter covers all eight pages on the canonical site. A visible page load counts once. Reloading counts again. Switching tabs, selecting a place or changing the reporting period does not add views. A page view does not identify an individual. Private network services and filtering can affect location and totals.

**All time** starts with the first recorded view. **Last 30 days** includes the current Hong Kong calendar day and the preceding 29 days. Unknown locations contribute to page views but not the number of countries and regions. The map uses representative points for regions, not precise visitor locations.

- The Cloudflare Worker stores a date, a two-letter region code and a view count, plus the start date. It folds older counts into regional totals. The application does not store IP addresses, browser identifiers, referring URLs or cookies. The Worker skips common automated clients, Do Not Track and Global Privacy Control signals. The read-only [summary endpoint](https://stats.li-ruidong.com/stats) returns aggregates. The site includes a dated copy of the public totals and map so that a blocked request cannot hide the section. The browser keeps its latest successful aggregate without the viewer’s location. A successful count returns the approximate network region to that browser only. The label is not a claim about the device’s physical location.
- For routine edits no login is needed. Set `counter` in [about.json](_content/about.json) to the approved public stats origin or remove it to disable counting and the map. Rebuild the eight pages with `python build.py`. The browser script and styles live in [visitor-map.js](assets/visitor-map.js) and [visitor-map.css](assets/css/visitor-map.css).
- Worker deployments are separate from GitHub Pages. To update the backend, use the existing Cloudflare account and run `npx wrangler deploy` from [_visitor](_visitor/). Keep the Worker, class, binding and object names unchanged to preserve totals. The [Pages entry point](_visitor/pages/) connects stats.li-ruidong.com to the same database through a Durable Object binding. Deploy it with `npx wrangler pages deploy --project-name li-ruidong-stats --branch main` from that directory after changing the HTTP handler. Test the read-only /stats and /ready endpoints. The frontend checks availability before sending a single view request and can switch to either Cloudflare address. Do not commit local configuration, authorization tokens or Wrangler state.
- When updating the map snapshot, refresh [the fallback snapshot](_content/visitor-snapshot.json) from the public /stats response and set `asOf` to the time of retrieval in ISO 8601 using Hong Kong time (`+08:00`). Never use the personalized POST response for this file. Rebuild the site. Live counting does not depend on refreshing this file.
- The dot map uses projected [Natural Earth](https://www.naturalearthdata.com/) boundaries from [world-atlas](https://github.com/topojson/world-atlas) and ISO codes and geographic reference points from [world-countries](https://github.com/mledoze/countries) under [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). The derived [map data](assets/visitor-world.json) is available under the same license.

### For code maintainers

[build.py](build.py) is the entry point. The shared page structure lives in [_sitegen/layout.html](_sitegen/layout.html), the rendering code in [_sitegen/](_sitegen/) and the styles and browser scripts in [assets/](assets/). Preserve [CNAME](CNAME), existing article IDs, the [citation script](.github/scripts/scholar.py) and the [Scholar workflow](.github/workflows/scholar.yml).

After a template or generator change, run `python -B -m unittest _sitegen.test_site` with Python 3.10 or later. The test edits stay in memory. Rebuild and run `--check` before publishing.
