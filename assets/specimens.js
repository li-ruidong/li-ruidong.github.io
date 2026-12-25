// Start all pressure columns on the same paint. Static posters also work offline
// when scripts are disabled or a transfer fails.
(() => {
  const table = document.querySelector(".specimens");
  if (!table) return;
  const images = [...table.querySelectorAll("img[data-gif]")];
  const posters = images.map(img => img.src);
  const reduce = matchMedia("(prefers-reduced-motion: reduce)");
  let active, urls = [];
  async function update() {
    active?.abort();
    active = new AbortController();
    const {signal} = active;
    if (reduce.matches) {
      images.forEach((img, i) => { img.src = posters[i]; });
      urls.forEach(url => URL.revokeObjectURL(url));
      urls = [];
      return;
    }
    try {
      const clips = await Promise.all(images.map(async img => {
        const res = await fetch(img.dataset.gif, {signal});
        if (!res.ok) throw new Error(res.statusText);
        return res.blob();
      }));
      if (signal.aborted) return;
      urls = clips.map(clip => URL.createObjectURL(clip));
      images.forEach((img, i) => {
        img.loading = "eager";
        img.src = urls[i];
      });
    } catch {
      // Retain all the posters together instead of playing a partial experiment.
    }
  }
  reduce.addEventListener("change", update);
  update();
})();
