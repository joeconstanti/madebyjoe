(() => {
  const posters = document.querySelectorAll('.neon-poster');
  const visible = new Set();
  const preference = matchMedia('(prefers-reduced-motion: reduce)');
  const update = () => {
    const paused = document.hidden || preference.matches ||
      document.documentElement.dataset.neonMotion === 'paused';
    for (const poster of posters) {
      poster.classList.toggle('is-playing', !paused && visible.has(poster));
    }
  };
  const observer = new IntersectionObserver(entries => {
    for (const entry of entries) {
      if (entry.isIntersecting) visible.add(entry.target);
      else visible.delete(entry.target);
    }
    update();
  });
  posters.forEach(poster => observer.observe(poster));
  preference.addEventListener('change', update);
  document.addEventListener('visibilitychange', update);
  document.addEventListener('neon-motion-change', update);
})();
