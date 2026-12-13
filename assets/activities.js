/* Enhance the published sections in place. Without JS, all three remain readable. */
(() => {
  "use strict";
  const page = document.querySelector('[data-page="activities"] .page-section');
  if (!page) return;
  const panels = Array.from(page.querySelectorAll(".content-section"));
  if (!panels.length) return;

  const list = document.createElement("div");
  list.className = "activity-tabs";
  list.setAttribute("role", "tablist");
  list.setAttribute("aria-label", "Activity type");
  const tabs = panels.map((panel, index) => {
    const title = panel.querySelector(".section-heading").textContent.trim();
    const tab = document.createElement("button");
    tab.type = "button";
    tab.id = panel.id + "-tab";
    tab.setAttribute("role", "tab");
    tab.setAttribute("aria-controls", panel.id);
    const label = document.createElement("span");
    label.textContent = title;
    if (title === "Oral Presentations") {
      const suffix = document.createElement("span");
      suffix.className = "activity-long-label";
      suffix.textContent = " Presentations";
      label.replaceChildren("Oral", suffix);
    }
    const count = document.createElement("span");
    count.className = "activity-total";
    count.textContent = panel.querySelectorAll(".activity-entry, .review-item").length;
    tab.append(label, " ", count);
    tab.addEventListener("click", () => select(index, true));
    tab.addEventListener("keydown", event => {
      const destinations = {
        ArrowLeft: (index + panels.length - 1) % panels.length,
        ArrowRight: (index + 1) % panels.length,
        Home: 0, End: panels.length - 1
      };
      const next = destinations[event.key];
      if (typeof next !== "number" || event.altKey || event.ctrlKey || event.metaKey) return;
      event.preventDefault();
      select(next, true);
      tabs[next].focus();
    });
    panel.setAttribute("role", "tabpanel");
    panel.setAttribute("aria-labelledby", tab.id);
    panel.tabIndex = 0;
    list.append(tab);
    return tab;
  });

  function select(index, updateLink) {
    panels.forEach((panel, pos) => {
      const active = index === pos;
      tabs[pos].setAttribute("aria-selected", String(active));
      tabs[pos].tabIndex = active ? 0 : -1;
      panel.hidden = !active;
    });
    if (updateLink && location.protocol !== "file:") {
      const url = new URL(location.href);
      url.hash = index === 0 ? "" : panels[index].id;
      history.replaceState(history.state, "", url);
    }
  }

  // Keep links to the original section headings working as well.
  function fromLink() {
    const target = document.getElementById(location.hash.slice(1));
    const index = panels.findIndex(panel => panel.contains(target));
    select(Math.max(0, index), false);
    if (index >= 0) list.scrollIntoView({block: "start", behavior: "instant"});
  }
  panels[0].before(list);
  page.classList.add("has-activity-tabs");
  window.addEventListener("hashchange", fromLink);
  fromLink();
})();
