/* The browser reads a public, sanitized snapshot. No API key and no Scholar scraping here. */
(() => {
  "use strict";
  const profile = "FwgutEcAAAAJ";
  const source = "https://raw.githubusercontent.com/li-ruidong/li-ruidong.github.io/scholar-data/scholar.json";
  const page = document.querySelector('[data-page="publications"] .page-section');
  if (!page) return;
  const heading = page.querySelector(".publication-heading");
  if (!heading || page.querySelector(".scholar-summary")) return;
  const summary = document.createElement("aside");
  summary.className = "scholar-summary";
  summary.setAttribute("aria-label","Google Scholar profile metrics");
  const author = document.createElement("a");
  author.href = "https://scholar.google.com/citations?user=" + profile + "&hl=en";
  author.target = "_blank";
  author.rel = "noopener noreferrer";
  author.textContent = "View citations on Google Scholar ↗";
  summary.append(author);
  heading.after(summary);
  const key = "scholar:" + profile + ":v1";
  const valid = n => Number.isSafeInteger(n) && n >= 0;
  const validDate = s => typeof s === "string" && /^\d{4}-\d{2}-\d{2}$/.test(s) && Number.isFinite(Date.parse(s));
  const dateText = date => new Date(date+"T00:00:00Z").toLocaleDateString("en-GB", {timeZone:"UTC",day:"numeric",month:"short",year:"numeric"});
  let lastDate = "";
  function render(data) {
    if (!data || data.source !== "Google Scholar" || data.profile !== profile || !valid(data.citations) ||
        !valid(data.h_index) || !data.papers || !validDate(data.date) || data.date < lastDate) return false;
    lastDate = data.date;
    const line = document.createElement("div");
    line.className = "scholar-counts";
    for (const [label,n] of [["Citations",data.citations],["h-index",data.h_index]]) {
      const span = document.createElement("span");
      const strong = document.createElement("strong");
      strong.textContent = n.toLocaleString("en-US");
      span.append(label+" ",strong);
      line.append(span);
    }
    const origin = document.createElement("div");
    origin.className = "scholar-origin";
    author.textContent = "Google Scholar ↗";
    origin.append(author," · Updated "+dateText(data.date));
    summary.replaceChildren(line,origin);
    const idPattern = new RegExp("^" + profile + ":[a-zA-Z0-9_-]+$");
    page.querySelectorAll(".publication-row").forEach(row => {
      const actions = row.querySelector(".resource-links");
      if (!actions) return;
      actions.querySelector(".cited-by")?.remove();
      const doi = actions.querySelector('a[href^="https://doi.org/"]')?.href;
      if (!doi) return;
      const info = data.papers[doi.substring("https://doi.org/".length).toLowerCase()];
      if (!info || !idPattern.test(info.id) || !valid(info.count) || !validDate(info.date)) return;
      const a = document.createElement("a");
      a.className = "cited-by";
      a.target = "_blank";
      a.rel = "noopener noreferrer";
      a.href = "https://scholar.google.com/citations?view_op=view_citation&hl=en&user="+profile+"&citation_for_view="+encodeURIComponent(info.id);
      const b = document.createElement("b");
      b.textContent = info.count.toLocaleString("en-US");
      a.append("Cited by ",b);
      if (info.date !== data.date) a.append(" · "+dateText(info.date));
      a.setAttribute("aria-label","Google Scholar: cited by "+info.count+", checked "+dateText(info.date));
      actions.append(a);
    });
    return true;
  }
  if (location.protocol === "file:") return;
  try { render(JSON.parse(localStorage.getItem(key))); } catch {}
  async function refresh() {
    try {
      const response = await fetch(source,{cache:"no-cache", credentials:"omit",referrerPolicy:"no-referrer",signal:AbortSignal.timeout(10000)});
      if (!response.ok) return;
      const snapshot = await response.json();
      if (render(snapshot)) {
        try { localStorage.setItem(key,JSON.stringify(snapshot)); } catch {}
      }
    } catch { /* Leave last verified counts, or just the public profile link. */ }
  }
  refresh();
  setInterval(()=>{ if (!document.hidden) refresh(); }, 6*60*60*1000);
})();
