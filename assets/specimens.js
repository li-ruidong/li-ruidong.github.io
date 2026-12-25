// Let the posters arrive before the larger animations. Pressure columns share a start time.
(() => {
  const table = document.querySelector(".specimens");
  const gallery = [...document.querySelectorAll(".example-grid img[data-motion]")];
  const samples = [...document.querySelectorAll(".specimens img[data-motion]")];
  const posters = new Map([...samples, ...gallery].map(img => [img, img.src]));
  const reduce = matchMedia("(prefers-reduced-motion: reduce)");

  function near(targets, margin, load, dwell = 0) {
    if (!("IntersectionObserver" in window)) {
      targets.forEach(load);
      return;
    }
    // Do not start a whole experiment while scrolling past it to an anchor.
    const pending = new Map();
    const observer = new IntersectionObserver(entries => {
      for (const {target, isIntersecting} of entries) {
        clearTimeout(pending.get(target));
        pending.delete(target);
        if (!isIntersecting) continue;
        pending.set(target, setTimeout(() => {
          pending.delete(target);
          observer.unobserve(target);
          load(target);
        }, dwell));
      }
    }, {rootMargin: "0px 0px " + margin + "px"});
    targets.forEach(target => observer.observe(target));
    return observer;
  }

  // Safari may otherwise defer the small previews until the reader reaches them.
  near(document.querySelectorAll('.research-figure img[loading="lazy"]'), 850,
       img => { img.loading = "eager"; });

  let observer, active;
  const urls = new Map();

  async function play(images, signal) {
    try {
      const clips = await Promise.all(images.map(async img => {
        const response = await fetch(img.dataset.motion, {signal, priority: "low"});
        if (!response.ok) throw Error("Animation unavailable");
        return response.blob();
      }));
      if (signal.aborted) return;
      // One DOM update for the complete pressure series, independently for other examples.
      images.forEach((img, i) => {
        const url = URL.createObjectURL(clips[i]);
        urls.set(img, url);
        img.loading = "eager";
        img.src = url;
      });
    } catch {
      // Keep the complete set of posters on a failed transfer or cancellation.
    }
  }

  function update() {
    observer?.disconnect();
    active?.abort();
    urls.forEach((url, img) => {
      img.src = posters.get(img);
      URL.revokeObjectURL(url);
    });
    urls.clear();
    if (reduce.matches) return;
    active = new AbortController();
    const {signal} = active;
    observer = near(table ? [table, ...gallery] : gallery, 300, target => {
      if (!signal.aborted) play(target === table ? samples : [target], signal);
    }, 180);
  }

  reduce.addEventListener("change", update);
  update();
})();
