/* Progressive enhancement: without JavaScript the full timeline stays visible. */
(() => {
  "use strict";
  const menu = document.querySelector(".feed-filter");
  if (!menu) return;

  const buttons = menu.querySelectorAll("button[data-kind]");
  const years = Array.from(document.querySelectorAll(".news-year"), section => ({
    section,
    items: Array.from(section.querySelectorAll(".news-item"))
  }));
  const matches = (item, kind) => kind === "all" ||
    item.classList.contains("news-item--milestone") === (kind === "milestone");

  function select(kind) {
    for (const button of buttons) {
      button.setAttribute("aria-pressed", String(button.dataset.kind === kind));
    }
    for (const {section, items} of years) {
      let previousMonth = "";
      let last = null;
      for (const item of items) {
        item.hidden = !matches(item, kind);
        if (item.hidden) continue;
        const month = item.querySelector("time")?.dateTime;
        item.classList.toggle("same-month", Boolean(month) && previousMonth === month);
        item.classList.toggle("first-news", !last);
        item.classList.remove("last-news");
        previousMonth = month;
        last = item;
      }
      section.hidden = !last;
      if (last) last.classList.add("last-news");
    }
  }

  const items = years.flatMap(year => year.items);
  for (const button of buttons) {
    const kind = button.dataset.kind;
    button.querySelector("span").textContent = items.filter(item => matches(item, kind)).length;
    button.addEventListener("click", () => select(kind));
  }
  select("all");
  menu.hidden = false;

  // Make direct links work even when a filter has hidden the target.
  window.addEventListener("hashchange", () => {
    const target = document.getElementById(location.hash.slice(1));
    if (target?.closest(".news-year[hidden], .news-item[hidden]")) {
      select("all");
      target.scrollIntoView({block: "start"});
    }
  });
})();
