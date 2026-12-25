// Let the posters arrive before the larger animations. Pressure columns share a start time.
(() => {
  const table = document.querySelector(".specimens");
  const gallery = [...document.querySelectorAll(".example-grid img[data-motion]")];
  const samples = [...document.querySelectorAll(".specimens img[data-motion]")];
  const posters = new Map([...samples, ...gallery].map(img => [img, img.src]));
  const reduce = matchMedia("(prefers-reduced-motion: reduce)");

  // Exclude the strip behind the sticky header when arriving at a section link.
  const inset = parseFloat(getComputedStyle(document.documentElement).scrollPaddingTop) || 0;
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
    }, {rootMargin: "-" + inset + "px 0px " + margin + "px"});
    targets.forEach(target => observer.observe(target));
    return observer;
  }

  // Safari may otherwise defer the small previews until the reader reaches them.
  near(document.querySelectorAll('.research-figure img[loading="lazy"]'), 850,
       img => { img.loading = "eager"; });

  const dem = document.querySelector(".dem4geo")?.closest(".research-project");
  const demos = gallery.filter(img => dem?.contains(img));
  const other = gallery.filter(img => !dem?.contains(img));
  let observer, demObserver, active;
  const urls = new Map();

  async function download(img, signal) {
    const response = await fetch(img.dataset.motion, {signal, priority: "low"});
    if (!response.ok) throw Error("Animation unavailable");
    return response.blob();
  }

  async function play(images, signal, preload) {
    try {
      const clips = await Promise.all(images.map(img => preload?.get(img) ?? download(img, signal)));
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
    demObserver?.disconnect();
    active?.abort();
    urls.forEach((url, img) => {
      img.src = posters.get(img);
      URL.revokeObjectURL(url);
    });
    urls.clear();
    if (reduce.matches) return;
    active = new AbortController();
    const {signal} = active;
    const link = navigator.connection;
    const warm = dem && !link?.saveData && !["slow-2g", "2g"].includes(link?.effectiveType);
    const targets = warm ? [...other] : [...gallery];
    if (table) targets.push(table);
    const preload = new Map();
    let started = false;
    if (warm) {
      // Start each demo independently while the software screenshot is in view.
      demObserver = near([dem], 0, () => {
        if (signal.aborted) return;
        started = true;
        demos.forEach(img => play([img], signal, preload));
      }, 180);
    }

    // Begin background transfers only after the preceding gallery has settled.
    const remaining = new Set(other);
    const queue = [...demos];
    async function prepare() {
      while (queue.length && !started && !signal.aborted && !document.hidden) {
        const bounds = dem.getBoundingClientRect();
        if (bounds.top > innerHeight + 500 || bounds.bottom < 0) return;
        const img = queue.shift();
        const clip = download(img, signal);
        preload.set(img, clip);
        try {
          await clip;
        } catch {
          preload.delete(img);
          return;
        }
      }
    }
    observer = near(targets, 300, async target => {
      if (signal.aborted) return;
      await play(target === table ? samples : [target], signal);
      if (warm && remaining.delete(target) && !remaining.size && !started) {
        // Load small first frames before starting up to two background transfers.
        demos.forEach(img => { img.loading = "eager"; });
        for (let i = 0; i < 2; i++) prepare();
      }
    }, 180);
  }

  reduce.addEventListener("change", update);
  update();
})();
