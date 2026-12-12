/* Filters and reading modes. The complete paper list and native abstracts work without JS. */
(() => {
  "use strict";
  const root = document.querySelector('[data-page="publications"] .page-section');
  if (!root) return;

  const roles = Array.from(root.querySelectorAll("[data-role]"));
  const layouts = Array.from(root.querySelectorAll("[data-layout]"));
  const yearSelect = root.querySelector("#pub-year");
  const query = root.querySelector("#query");
  const groups = root.querySelectorAll(".publication-year-group");
  const sections = root.querySelectorAll(".content-section");
  const note = root.querySelector("#filter-note");
  const status = root.querySelector("#filter-status");
  const normalize = value => value.normalize("NFKD").toLowerCase()
    .replace(/[\u0300-\u036f]/g, "").replace(/rui[\s-]*dong/g, "ruidong")
    .replace(/[^\p{L}\p{N}]+/gu, " ").trim();

  // Derive the index, years and counts from the citations, so new papers need no JS edits.
  const papers = Array.from(root.querySelectorAll(".publication-row"), row => {
    const year = row.closest(".publication-year-group").querySelector(".publication-year").textContent.trim();
    const authors = row.querySelector(".publication-authors");
    const me = authors.querySelector(".publication-author-self");
    const first = me && authors.textContent.trimStart().startsWith(me.textContent.trim());
    const doi = row.querySelector('a[href*="doi.org/"]');
    const index = normalize([year, row.querySelector(".publication-number").textContent,
      row.querySelector(".publication-citation").textContent, doi ? doi.href : ""].join(" "));
    return { row, year, role: first ? "first" : "co", index };
  });
  const years = new Set(papers.map(p => p.year));
  Array.from(years).sort().reverse().forEach(year => yearSelect.add(new Option(year, year)));
  let role = "all";

  function filter() {
    const words = normalize(query.value).split(" ").filter(Boolean);
    let count = 0;
    for (const paper of papers) {
      const matches = (role === "all" || paper.role === role) &&
        (!yearSelect.value || paper.year === yearSelect.value) &&
        words.every(word => paper.index.includes(word));
      paper.row.hidden = !matches;
      if (matches) count++;
    }
    groups.forEach(group => { group.hidden = !group.querySelector(".publication-row:not([hidden])"); });
    sections.forEach(section => { section.hidden = !section.querySelector(".publication-year-group:not([hidden])"); });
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
    button.querySelector("span").textContent = papers.filter(p => type === "all" || type === p.role).length;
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
    if (target.closest("[hidden]")) clear();
    if (target.matches("details.publication-abstract")) target.open = true;
    (row || target).scrollIntoView({ block: "start", behavior: "instant" });
  }
  root.querySelector(".layoutchoice").hidden = false;
  root.querySelector(".pub-filters").hidden = false;
  filter();
  window.addEventListener("hashchange", revealAnchor);
  if (location.hash) revealAnchor();
})();

