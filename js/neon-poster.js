(() => {
  const preference = matchMedia('(prefers-reduced-motion: reduce)');
  document.querySelectorAll('.neon-poster').forEach(poster => {
    const video = poster.querySelector('.poster-video');
    const button = poster.closest('article')?.querySelector('.poster-toggle');
    let visible = false;
    let choice;

    function updateButton() {
      if (!button) return;
      const label = video.paused ? 'Play cover animation' : 'Pause cover animation';
      button.textContent = video.paused ? '▶' : 'Ⅱ';
      button.title = label;
      button.setAttribute('aria-label', label);
    }

    function update() {
      const defaultMotion = !preference.matches;
      if (!visible || document.hidden || !(choice ?? defaultMotion)) {
        video.pause();
        return;
      }
      if (!video.getAttribute('src')) video.src = video.dataset.src;
      video.play().catch(updateButton);
    }

    button?.addEventListener('click', () => {
      choice = video.paused;
      update();
    });
    video.addEventListener('playing', () => {
      video.classList.add('has-frame');
      updateButton();
    });
    video.addEventListener('pause', updateButton);
    video.addEventListener('error', () => video.classList.remove('has-frame'));
    if (button) button.hidden = false;

    const observer = new IntersectionObserver(([entry]) => {
      visible = entry.isIntersecting;
      update();
    });
    observer.observe(poster);
    document.addEventListener('visibilitychange', update);
    function followMotionPreference() {
      choice = undefined;
      update();
    }
    preference.addEventListener('change', followMotionPreference);
  });
})();
