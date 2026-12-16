/* Sitewide page views. Only the About page requests summaries and loads the map. */
(() => {
  "use strict";
  const script = document.currentScript;
  const endpoint = script.dataset.counter;
  const root = document.getElementById("visitor-map");
  const live = location.origin === "https://li-ruidong.com";
  if (!endpoint || (!root && !live)) return;

  const svgNS = "http://www.w3.org/2000/svg";
  const pretty = n => n.toLocaleString("en-US");
  const names = typeof Intl.DisplayNames === "function"
    ? new Intl.DisplayNames(["en"], { type: "region", style: "short" }) : null;
  const aliases = { US: "United States", GB: "United Kingdom", HK: "Hong Kong",
    MO: "Macao", CN: "China", KR: "South Korea", XX: "Unknown region" };
  const label = code => aliases[code] || names?.of(code) || code;

  function vector(parent, tag, attrs = {}) {
    const node = document.createElementNS(svgNS, tag);
    for (const [key, value] of Object.entries(attrs)) node.setAttribute(key, value);
    parent.append(node);
    return node;
  }

  function setup(geo, stats) {
    const q = selector => root.querySelector(selector);
    const time = q(".visitor-window select");
    const picker = q(".visitor-picker select");
    const place = q("[data-active-name]");
    const detail = q("[data-active-views]");
    const atlas = q(".visitor-atlas");
    const svg = q(".visitor-atlas svg");
    const pattern = q("#visitor-grid");
    const texture = q(".map-land-dot");
    const markers = q("[data-markers]");
    const focus = vector(markers.parentNode,"g",{"pointer-events":"none",visibility:"hidden"});
    const note = q(".visitor-note");
    time.disabled = false;
    const glow = vector(focus,"circle",{class:"map-glow"});
    const rim = vector(focus,"circle",{class:"map-back"});
    const dot = vector(focus,"circle",{class:"map-center"});
    let selected = "", current = "", total = 0, scale = 1;
    let byRegion = new Map();

    function highlight(code) {
      const row = byRegion.get(code);
      if (!row) {
        place.textContent = "Select region";
        place.removeAttribute("title");
        detail.textContent = "";
        picker.value = "";
        focus.setAttribute("visibility","hidden");
        return;
      }
      const share = 100 * row.count / total;
      place.textContent = row.name;
      place.title = row.name;
      picker.value = code;
      detail.textContent = pretty(row.count) + (row.count === 1 ? " view" : " views")
        + " · " + (share < .05 ? "<0.1" : Number(share.toFixed(1))) + "%";
      focus.setAttribute("visibility",row.point ? "visible" : "hidden");
      if (!row.point) return;
      focus.setAttribute("transform","translate("+row.point.join(" ")+")");
      const radius = row.radius * scale;
      glow.setAttribute("r",radius+10*scale);
      rim.setAttribute("r",radius+2.6*scale);
      dot.setAttribute("r",radius);
    }

    function resize() {
      const width = atlas.getBoundingClientRect().width;
      if (!width) return;
      scale = Math.min(1.48,Math.max(.85,Math.sqrt(465 / width)));
      const step = Math.max(5.5,Math.min(9,3300 / width));
      pattern.setAttribute("width",step);
      pattern.setAttribute("height",step);
      texture.setAttribute("cx",step/2);
      texture.setAttribute("cy",step/2);
      texture.setAttribute("r",step*.375);
      for (const row of byRegion.values()) {
        if (!row.point) continue;
        const r = row.radius * scale;
        row.hit.setAttribute("r",Math.max(11*scale,r+2*scale));
        row.back.setAttribute("r",r+2.1*scale);
        row.spot.setAttribute("r",r);
      }
      highlight(selected);
    }

    function render() {
      const key = time.value;
      const rows = stats.regions.filter(row => row[key] > 0).map(row => ({
        code:row.region, name:label(row.region), count:row[key], point:geo.points[row.region]
      })).sort((a,b) => b.count - a.count || a.name.localeCompare(b.name,"en"));
      const count = rows.filter(row=>row.code !== "XX").length;
      total = rows.reduce((sum,row)=>sum+row.count,0);
      q("[data-views]").textContent = pretty(total);
      q("[data-views-label]").textContent = total === 1 ? "Page view" : "Page views";
      q("[data-regions]").textContent = pretty(count);
      q("[data-regions-label]").textContent = count === 1 ? "Country or region" : "Countries & regions";
      time.title = key === "recent" ? "Last 30 calendar days, Hong Kong time" : (stats.since ? "Since " + stats.since : "All time");
      const maximum = rows[0]?.count || 1;
      picker.replaceChildren(new Option("Select region",""));
      markers.replaceChildren();
      byRegion = new Map();
      for (const row of rows) {
        byRegion.set(row.code,row);
        picker.add(new Option(row.name + " · " + pretty(row.count),row.code));
        if (!row.point) continue;
        row.radius = 5.2 + Math.sqrt(row.count/maximum)*9.3;
        const group = vector(markers,"g",{"data-geo":row.code,transform:"translate("+row.point.join(" ")+")"});
        row.hit = vector(group,"circle",{fill:"transparent"});
        row.back = vector(group,"circle",{class:"map-back"});
        row.spot = vector(group,"circle",{class:"map-spot"});
      }
      if (!byRegion.has(selected)) selected = byRegion.has(current) ? current : "";
      q(".visitor-selection").hidden = !rows.length;
      if (!selected) focus.setAttribute("visibility","hidden");
      root.hidden = false;
      resize();
    }

    function select(code) {
      if (!code || byRegion.has(code)) {selected = code; highlight(code);}
    }
    picker.addEventListener("change",()=>select(picker.value));
    time.addEventListener("change",render);
    svg.addEventListener("pointermove",event=>{
      if (event.pointerType !== "mouse") return;
      const code = event.target.closest("[data-geo]")?.dataset.geo || selected;
      if (code !== picker.value) highlight(code);
    });
    svg.addEventListener("pointerleave",()=>highlight(selected));
    svg.addEventListener("click",event=>{
      const marker = event.target.closest("[data-geo]");
      if (marker) select(marker.dataset.geo);
    });
    if ("ResizeObserver" in window) new ResizeObserver(resize).observe(atlas);
    else window.addEventListener("resize",resize);
    render();
    return next => {
      if (next.current && next.current !== "XX" && !current) {
        current = next.current;
        if (!selected) selected = current;
      }
      stats = next;
      note.textContent = next.asOf ? "As of " + stamp(next.asOf)
        : current ? "Your network location: " + label(current) : "";
      render();
    };
  }

  const fallbackOrigins = [
    "https://li-ruidong-stats.pages.dev",
    "https://li-ruidong-visitor-map.li-ruidong.workers.dev"
  ];
  const cacheKey = "visitor-totals-v1";
  function stamp(value) {
    return new Intl.DateTimeFormat("en-GB",{timeZone:"Asia/Hong_Kong",day:"numeric",
      month:"short",year:"numeric",hour:"2-digit",minute:"2-digit"}).format(new Date(value))+" HKT";
  }
  function valid(data) {
    return data && Array.isArray(data.regions) && data.regions.every(r =>
      /^[A-Z]{2}$/.test(r.region) && Number.isSafeInteger(r.total) && Number.isSafeInteger(r.recent)
      && r.total >= r.recent && r.recent >= 0);
  }

  let initialized = false;
  let update, refreshed = 0, busy = false;
  if (root) {
    const stored = JSON.parse(document.getElementById("visitor-snapshot").textContent);
    const points = JSON.parse(document.getElementById("visitor-geometry").textContent);
    update = setup({points}, stored);
    try {
      const local = JSON.parse(localStorage.getItem(cacheKey));
      if (valid(local) && Date.parse(local.asOf)>Date.parse(stored.asOf)) update(local);
    } catch { /* The published snapshot remains visible when storage is disabled. */ }
  }

  const options = {credentials:"omit",referrerPolicy:"origin"};
  async function request(url,method,timeout) {
    const controller = new AbortController();
    const timer = setTimeout(()=>controller.abort(),timeout);
    try {
      const res = await fetch(url,{...options,method,signal:controller.signal,keepalive:method==="POST"});
      if (!res.ok) throw new Error("Counter unavailable");
      if (res.status===204) return null;
      const stats = await res.json();
      if (!valid(stats)) throw new Error("Invalid aggregate");
      return stats;
    } finally {clearTimeout(timer);}
  }
  async function available(origin,ms) {
    try {
      return (await request(origin+"/ready","GET",ms))===null ? origin : null;
    } catch {return null;}
  }
  async function load(record) {
    if (busy) return;
    busy = true;
    try {
      // Check reachability before writing. Never retry a POST whose outcome is uncertain.
      let active = await available(endpoint,2400);
      if (!active) {
        const choices = await Promise.all(fallbackOrigins.map(url=>available(url,2200)));
        active = choices.find(Boolean);
      }
      let stats;
      if (active && record) {
        try {stats = await request(active+(root?"/view-and-stats":"/view"),"POST",6500);}
        catch { /* The server may already have counted the page. Only retry reads. */ }
      }
      if (!root) return;
      if (!stats) {
        for (const url of new Set([active,endpoint,...fallbackOrigins])) {
          if (!url) continue;
          try {stats = await request(url+"/stats","GET",3500); if (stats) break;} catch {continue;}
        }
      }
      if (!stats) return;
      update(stats);
      refreshed = Date.now();
      // Cache only a dated public aggregate. Never persist the viewer's region.
      try {
        const {since,through,regions} = stats;
        localStorage.setItem(cacheKey,JSON.stringify({since,through,regions,asOf:new Date().toISOString()}));
      } catch { /* Browsing without local storage is supported. */ }
    } finally {busy = false;}
  }
  function visible() {
    if (document.visibilityState !== "visible" || document.prerendering) return;
    if (!initialized) {
      initialized = true;
      const record = live && !navigator.globalPrivacyControl && navigator.doNotTrack !== "1"
        && !navigator.webdriver;
      if (record || root) load(record);
    } else if (root && Date.now()-refreshed >= 60000) load(false);
  }
  document.addEventListener("visibilitychange",visible);
  document.addEventListener("prerenderingchange",visible);
  window.addEventListener("pageshow",event=>{if (event.persisted) visible();});
  visible();
})();
