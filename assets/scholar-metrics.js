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
  // Google Scholar's annual counts cover the profile, independent of list filters.
  let chartOpen = true;
  let displayed = "";
  const svgNS = "http://www.w3.org/2000/svg";
  function vector(tag, attributes) {
    const el = document.createElementNS(svgNS, tag);
    for (const [key, value] of Object.entries(attributes)) el.setAttribute(key, value);
    return el;
  }
  function makeTrend(data, line) {
    const annual = data.yearly;
    if (!Array.isArray(annual) || !annual.length ||
        !annual.every((p,i) => p && valid(p.year) && p.year >= 1900 && p.year <= 2999 &&
          valid(p.citations) && (i === 0 || annual[i-1].year < p.year))) return null;

    const trigger = document.createElement("button");
    trigger.type = "button";
    trigger.className = "trend-toggle";
    trigger.setAttribute("aria-controls","annual-citations");
    trigger.setAttribute("aria-expanded",String(chartOpen));
    const icon = vector("svg", {viewBox:"0 0 18 16",width:"16",height:"15","aria-hidden":"true"});
    icon.append(vector("path",{d:"M1.5 1v13h15M4.5 10l3-3 3 1.5L16 3",fill:"none",stroke:"currentColor","stroke-width":"1.5","stroke-linecap":"round","stroke-linejoin":"round"}));
    const caret = document.createElement("span");
    caret.className = "down";
    trigger.append(icon,"Citations by year",caret);
    line.append(trigger);

    const chart = document.createElement("figure");
    chart.className = "scholar-trend";
    chart.hidden = !chartOpen;
    chart.id = "annual-citations";
    chart.setAttribute("aria-label","Citations per year across the Google Scholar profile");
    const plot = document.createElement("div");
    plot.className = "trend-plot";
    const graph = vector("svg",{viewBox:"0 0 1000 100",preserveAspectRatio:"none","aria-hidden":"true"});
    const gradient = vector("linearGradient",{id:"citation-fade",x1:"0%",x2:"0%",y1:"0%",y2:"100%"});
    gradient.append(vector("stop",{offset:"0%","stop-color":"currentColor","stop-opacity":".14"}),
                    vector("stop",{offset:"100%","stop-color":"currentColor","stop-opacity":".015"}));
    const defs = vector("defs",{});
    defs.append(gradient);
    graph.append(defs);

    // Linear axes, dates at their real distance, no implied zeros for absent years.
    const from = annual[0].year;
    const span = annual[annual.length-1].year - from;
    const peak = Math.max(1,...annual.map(p=>p.citations));
    const points = annual.map(p => ({
      ...p, x:span ? 100 * (p.year-from)/span : 50, y:100 - 92 * p.citations/peak
    }));
    const shape = points.map(p => (p.x*10)+","+p.y).join(" ");
    if (span) graph.append(
      vector("polygon",{points:"0,100 "+shape+" 1000,100",fill:"url(#citation-fade)"}),
      vector("polyline",{points:shape,fill:"none",stroke:"currentColor","stroke-width":"2.1",
        "vector-effect":"non-scaling-stroke","stroke-linejoin":"round"})
    );
    plot.append(graph);
    const date = validDate(data.yearly_date) ? data.yearly_date : data.date;
    const yearNow = Number(date.slice(0,4));
    const labels = document.createElement("ol");
    labels.className = "trend-labels";
    for (const p of points) {
      const item = document.createElement("li");
      item.style.left = p.x+"%";
      const current = p.year === yearNow && !date.endsWith("-12-31");
      if (current) item.className = "current-year";
      const mark = document.createElement("span");
      mark.className = "trend-mark";
      mark.style.top = p.y+"%";
      const value = document.createElement("b");
      value.textContent = p.citations.toLocaleString("en-US");
      mark.append(value);
      const label = document.createElement("span");
      label.className = "trend-year";
      label.textContent = String(p.year);
      item.append(label,mark);
      labels.append(item);
    }
    plot.append(labels);
    const area = document.createElement("div");
    area.className = "trend-area";
    area.style.minWidth = (Math.min(span,80)*49+76)+"px";
    area.append(plot);
    chart.append(area);
    if (date !== data.date) {
      const note = document.createElement("figcaption");
      note.textContent = "Annual data updated "+dateText(date);
      chart.append(note);
    }
    trigger.addEventListener("click",()=>{
      chartOpen = !chartOpen;
      chart.hidden = !chartOpen;
      trigger.setAttribute("aria-expanded",String(chartOpen));
    });
    return chart;
  }

  function render(data) {
    if (!data || data.source !== "Google Scholar" || data.profile !== profile || !valid(data.citations) ||
        !valid(data.h_index) || !data.papers || !validDate(data.date) || data.date < lastDate) return false;
    const signature = JSON.stringify(data);
    if (displayed === signature) return true;
    displayed = signature;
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
    const chart = makeTrend(data,line);
    summary.replaceChildren(line,origin);
    if (chart) summary.append(chart);
    const idPattern = new RegExp("^" + profile + ":[a-zA-Z0-9_-]+$");
    page.querySelectorAll(".publication-row").forEach(row => {
      const actions = row.querySelector(".resource-links");
      if (!actions) return;
      actions.querySelector(".cited-by")?.remove();
      delete row.dataset.citations;
      const doi = actions.querySelector('a[href^="https://doi.org/"]')?.href;
      if (!doi) return;
      const info = data.papers[doi.substring("https://doi.org/".length).toLowerCase()];
      if (!info || !idPattern.test(info.id) || !valid(info.count) || !validDate(info.date)) return;
      row.dataset.citations = String(info.count);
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
    page.dispatchEvent(new CustomEvent("scholar:updated"));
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
