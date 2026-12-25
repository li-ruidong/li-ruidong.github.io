// Static images work without JavaScript and respect reduced-motion preferences.
(() => {
  const reduced = window.matchMedia("(prefers-reduced-motion: reduce)");
  for (const figure of document.querySelectorAll(".research-figure")) {
    const view = figure.querySelector(".figure-view");
    const image = view.querySelector("img");
    const fullSize = figure.querySelector("figcaption a");
    const toggle = figure.querySelector("button");
    const animation = view.href;
    const still = view.dataset.still;
    const detail = image.cloneNode(false);
    detail.removeAttribute("id");
    detail.alt = "";
    detail.className = "figure-detail";
    view.append(detail);

    let playing;
    function showMotion(enabled) {
      playing = enabled;
      const src = playing ? animation : still;
      image.src = detail.src = view.href = fullSize.href = src;
      toggle.textContent = playing ? "Show still" : "Play animation";
    }

    showMotion(!reduced.matches);
    toggle.hidden = false;
    toggle.addEventListener("click", () => showMotion(!playing));
    reduced.addEventListener("change", () => showMotion(!reduced.matches));
  }
})();
