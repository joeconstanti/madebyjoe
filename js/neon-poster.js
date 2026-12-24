(() => {
  const preference = matchMedia('(prefers-reduced-motion: reduce)');
  document.querySelectorAll('.neon-poster').forEach(poster => {
    const video = poster.querySelector('.poster-video');
    const smallScreen = video.dataset.smallSrc ? matchMedia('(max-width: 767px)') : null;
    let visible = false;

    function update() {
      if (!visible || document.hidden || preference.matches) {
        video.pause();
        return;
      }
      const source = smallScreen?.matches ? video.dataset.smallSrc : video.dataset.src;
      if (video.getAttribute('src') !== source) {
        video.classList.remove('has-frame');
        video.src = source;
      }
      video.play().catch(() => {});
    }

    video.addEventListener('playing', () => {
      video.classList.add('has-frame');
    });
    video.addEventListener('error', () => video.classList.remove('has-frame'));

    const observer = new IntersectionObserver(([entry]) => {
      visible = entry.isIntersecting;
      update();
    });
    observer.observe(poster);
    document.addEventListener('visibilitychange', update);
    smallScreen?.addEventListener('change', update);
    preference.addEventListener('change', update);
  });
})();
