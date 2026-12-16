/* Filters and reading modes. The complete paper list and native abstracts work without JS. */
(() => {
  "use strict";
  const root = document.querySelector('[data-page="publications"] .page-section');
  if (!root) return;

  const roles = Array.from(root.querySelectorAll("[data-role]"));
  const layouts = Array.from(root.querySelectorAll("[data-layout]"));
  const yearSelect = root.querySelector("#pub-year");
  const query = root.querySelector("#query");
  const narrow = window.matchMedia("(max-width: 510px)");
  const labelSearch = () => { query.placeholder = narrow.matches ? "Search" : "Search papers"; };
  labelSearch();
  narrow.addEventListener("change", labelSearch);
  const sort = root.querySelector("#pub-sort");
  const groups = Array.from(root.querySelectorAll(".publication-year-group"));
  const sections = root.querySelectorAll(".content-section");
  const note = root.querySelector("#filter-note");
  const status = root.querySelector("#filter-status");
  const normalize = value => value.normalize("NFKD").toLowerCase()
    .replace(/[\u0300-\u036f]/g, "").replace(/rui[\s-]*dong/g, "ruidong")
    .replace(/[^\p{L}\p{N}]+/gu, " ").trim();

  // Derive the index, years and counts from the citations, so new papers need no JS edits.
  const papers = Array.from(root.querySelectorAll(".publication-row"), (row, position) => {
    const year = row.closest(".publication-year-group").querySelector(".publication-year").textContent.trim();
    const authors = row.querySelector(".publication-authors");
    const me = authors.querySelector(".publication-author-self");
    const first = me && authors.textContent.trimStart().startsWith(me.textContent.trim());
    const categories = ["all"];
    if (first) categories.push("first");
    if (row.dataset.esi === "true") categories.push("esi");
    const doi = row.querySelector('a[href*="doi.org/"]');
    const index = normalize([year, row.querySelector(".publication-number").textContent,
      row.querySelector(".publication-citation").textContent, row.querySelector(".publication-highlight")?.textContent,
      doi ? doi.href : ""].join(" "));
    const identifier = doi?.href.split("doi.org/")[1]?.toLowerCase();
    const inlineYear = document.createElement("span");
    inlineYear.className = "inline-year";
    inlineYear.textContent = "\u00a0·\u00a0" + year;
    row.querySelector(".publication-source .citation-stop").before(inlineYear);
    return { row, year, categories, index, identifier, position, home: row.parentElement };
  });
  const years = new Set(papers.map(p => p.year));
  Array.from(years).sort().reverse().forEach(year => yearSelect.add(new Option(year, year)));
  let role = "all";
  const list = root.querySelector(".publication-list");
  const caption = root.querySelector(".content-section .section-heading");
  const ranked = document.createElement("div");
  ranked.className = "publication-entries citation-order";
  ranked.hidden = true;
  list.append(ranked);
  const byCitations = () => ["most","least"].includes(sort.value);

  // Move the same articles, retaining open abstracts, copy events, IDs and numbering.
  function arrange() {
    const active = byCitations();
    root.classList.toggle("by-citations", active);
    caption.textContent = active ? "Papers by citation count" : "Papers by year";
    ranked.hidden = !active;
    if (active) {
      const sign = sort.value === "most" ? -1 : 1;
      const ordered = papers.slice().sort((a,b) => {
        const x = a.row.dataset.citations, y = b.row.dataset.citations;
        if ((x === undefined) !== (y === undefined)) return x === undefined ? 1 : -1;
        return (x !== undefined ? sign * (Number(x) - Number(y)) : 0)
          || Number(b.year) - Number(a.year) || a.position - b.position;
      });
      ordered.forEach(({row}) => ranked.append(row));
    } else {
      const oldest = sort.value === "oldest";
      const orderedGroups = oldest ? groups.slice().reverse() : groups;
      orderedGroups.forEach(group => list.insertBefore(group, ranked));
      const sequence = oldest ? papers.slice().reverse() : papers;
      sequence.forEach(({home,row}) => home.append(row));
    }
    filter();
  }
  sort.addEventListener("change",arrange);
  root.addEventListener("scholar:updated", () => {
    const ready = papers.some(p => p.row.dataset.citations !== undefined);
    sort.querySelectorAll("option[data-metric]").forEach(o => { o.disabled = !ready; });
    if (byCitations()) {
      if (!ready) sort.value = "newest";
      arrange();
    }
    // Restore a deep link only if the reader has not scrolled away from it.
    const linked = document.getElementById(location.hash.slice(1));
    if (linked?.matches(".publication-row:target") && !linked.hidden && Math.abs(linked.getBoundingClientRect().top - 86) < 320) {
      linked.scrollIntoView({block:"start",behavior:"instant"});
    }
  });

  // The bibliography is embedded, so copying takes place within the original click.
  const records = JSON.parse(document.getElementById("publication-bibtex").textContent);
  const fallback = document.getElementById("bibtex-dialog");
  const box = fallback.querySelector("textarea");
  const feedback = document.getElementById("bibtex-feedback");
  for (const {row,identifier} of papers) {
    const entry = records[identifier];
    if (!entry) continue;
    const code = row.querySelector(".publication-number").textContent.replace(".", "");
    const button = document.createElement("button");
    button.type = "button";
    button.className = "copy-bibtex";
    button.textContent = "BibTeX";
    button.title = "Copy BibTeX";
    button.setAttribute("aria-label", "Copy BibTeX for " + code);
    let timer;
    button.addEventListener("click", async () => {
      clearTimeout(timer);
      feedback.textContent = "";
      try {
        await navigator.clipboard.writeText(entry);
        button.textContent = "Copied ✓";
        feedback.textContent = "BibTeX copied for " + code;
        timer = setTimeout(() => { button.textContent = "BibTeX"; }, 1800);
      } catch {
        button.textContent = "BibTeX";
        box.value = entry;
        fallback.querySelector("h2").textContent = "BibTeX · " + code;
        fallback.showModal();
        box.focus();
        box.select();
      }
    });
    row.querySelector(".resource-links").append(button);
  }

  function filter() {
    const words = normalize(query.value).split(" ").filter(Boolean);
    let count = 0;
    for (const paper of papers) {
      const matches = paper.categories.includes(role) &&
        (!yearSelect.value || paper.year === yearSelect.value) &&
        words.every(word => paper.index.includes(word));
      paper.row.hidden = !matches;
      if (matches) count++;
    }
    groups.forEach(group => { group.hidden = !group.querySelector(".publication-row:not([hidden])"); });
    sections.forEach(section => { section.hidden = !section.querySelector(".publication-row:not([hidden])"); });
    roles.forEach(button => button.setAttribute("aria-pressed", String(button.dataset.role === role)));
    root.querySelector(".author-key").hidden = !count;
    note.hidden = role === "all" && !yearSelect.value && !query.value.trim();
    status.textContent = count ? "Showing " + count + " of " + papers.length + " papers" : "No matching papers";
  }

  function clear() {
    role = "all";
    query.value = "";
    yearSelect.value = "";
    filter();
  }

  roles.forEach(button => {
    const type = button.dataset.role;
    button.querySelector("span").textContent = papers.filter(p => p.categories.includes(type)).length;
    button.addEventListener("click", () => { role = type; filter(); });
  });
  query.addEventListener("input", filter);
  yearSelect.addEventListener("change", filter);
  root.querySelector("#resetfilters").addEventListener("click", () => {
    clear();
    query.focus({ preventScroll: true });
  });
  layouts.forEach(button => button.addEventListener("click", () => {
    root.classList.toggle("compact", button.dataset.layout === "compact");
    layouts.forEach(option => option.setAttribute("aria-pressed", String(option === button)));
  }));

  // Links from News must still reveal the article when filters previously hid it.
  function revealAnchor() {
    const target = document.getElementById(location.hash.slice(1));
    if (!target || !root.contains(target)) return;
    const row = target.closest(".publication-row");
    if (byCitations() && target.closest(".publication-year-group")) {
      sort.value = "newest";
      arrange();
    }
    if (target.closest("[hidden]")) clear();
    if (target.matches("details.publication-abstract")) target.open = true;
    (row || target).scrollIntoView({ block: "start", behavior: "instant" });
  }
  root.querySelector(".layoutchoice").hidden = false;
  root.querySelector(".pub-filters").hidden = false;
  if (byCitations()) sort.value = "newest";
  arrange();
  window.addEventListener("hashchange", revealAnchor);
  if (location.hash) revealAnchor();
})();

