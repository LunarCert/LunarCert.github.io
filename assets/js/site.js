(() => {
  const videos = [...document.querySelectorAll("video")];

  videos.forEach((video) => {
    video.loop = true;
    video.addEventListener("play", () => {
      videos.forEach((other) => {
        if (other !== video && !other.paused) other.pause();
      });
    });
  });

  // All twenty-one replays hold their poster in data-poster so that a first paint
  // does not fetch twenty-one full-width PNGs. Promote each one to a real poster
  // shortly before it scrolls into view; without IntersectionObserver, promote
  // them all at once, which is still correct, only less thrifty.
  const deferred = [...document.querySelectorAll("video[data-poster]")];

  const promote = (video) => {
    if (!video.dataset.poster) return;
    video.poster = video.dataset.poster;
    delete video.dataset.poster;
  };

  if ("IntersectionObserver" in window) {
    const posters = new IntersectionObserver(
      (entries, observer) => {
        entries.forEach((entry) => {
          if (!entry.isIntersecting) return;
          promote(entry.target);
          observer.unobserve(entry.target);
        });
      },
      { rootMargin: "400px 0px" }
    );
    deferred.forEach((video) => posters.observe(video));
  } else {
    deferred.forEach(promote);
  }

  // Mark the navigation link whose section the reader is currently in. The
  // section closest to the top of the viewport wins, so a tall section that
  // spans the whole viewport still reports itself.
  const links = [...document.querySelectorAll(".site-nav-links a")];
  const sections = links
    .map((link) => document.querySelector(link.getAttribute("href")))
    .filter(Boolean);

  if (sections.length && "IntersectionObserver" in window) {
    const visible = new Set();

    const setCurrent = () => {
      const candidates = sections.filter((section) => visible.has(section));
      const current = candidates.length
        ? candidates.reduce((best, section) =>
            Math.abs(section.getBoundingClientRect().top) <
            Math.abs(best.getBoundingClientRect().top)
              ? section
              : best
          )
        : null;
      links.forEach((link) => {
        const active = current && link.getAttribute("href") === `#${current.id}`;
        if (active) link.setAttribute("aria-current", "true");
        else link.removeAttribute("aria-current");
      });
    };

    const spy = new IntersectionObserver(
      (entries) => {
        entries.forEach((entry) => {
          if (entry.isIntersecting) visible.add(entry.target);
          else visible.delete(entry.target);
        });
        setCurrent();
      },
      { rootMargin: "-56px 0px -55% 0px" }
    );
    sections.forEach((section) => spy.observe(section));
  }
})();
