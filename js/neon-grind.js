(() => {
  const section = document.querySelector('.riders');
  const options = [...section.querySelectorAll('[data-rider]')];
  const clips = [...section.querySelectorAll('video')];
  const still = section.querySelector('.rider-still');
  const title = section.querySelector('h3');
  const index = section.querySelector('.rider-index');
  const count = section.querySelector('.rider-count');
  const toggle = section.querySelector('.motion-toggle');
  const city = document.querySelector('.city-motion');
  const preference = matchMedia('(prefers-reduced-motion: reduce)');
  const colors = ['#ffcb2f', '#ff5834', '#57ead7', '#ff78c6', '#ffe282'];
  const visible = new Set();
  let current = 0;
  let active;
  let generation = 0;
  let paused = preference.matches;

  function updateCity() {
    if (paused || !visible.has(city)) {
      city.pause();
      return;
    }
    if (!city.getAttribute('src')) city.src = city.dataset.src;
    city.play().then(() => city.classList.add('ready')).catch(() => {});
  }

  function updateRider() {
    const request = ++generation;
    if (paused || !visible.has(section)) {
      clips.forEach(clip => clip.pause());
      return;
    }
    const rider = options[current].dataset.rider;
    if (active?.dataset.rider === rider) {
      active.play().catch(() => {});
      return;
    }
    const next = clips.find(clip => clip !== active);
    next.classList.remove('visible', 'active');
    next.dataset.rider = rider;
    next.src = '/media/neon-grind/runners/' + rider + '.mp4';
    active?.pause();
    next.play().then(() => {
      if (request !== generation) return;
      next.classList.add('visible', 'active');
      active?.classList.remove('active');
      active = next;
    }).catch(() => {});
  }

  function select(position) {
    current = (position + options.length) % options.length;
    const option = options[current];
    const number = String(current + 1).padStart(2, '0');
    options.forEach((button, i) => button.setAttribute('aria-pressed', i === current));
    section.style.setProperty('--rider-color', colors[current]);
    still.src = option.querySelector('img').src;
    title.textContent = option.textContent.trim();
    title.classList.remove('enter');
    void title.offsetWidth;
    if (!paused) title.classList.add('enter');
    index.textContent = 'Rider ' + number;
    count.textContent = number + ' / 05';
    if (paused) {
      clips.forEach(clip => clip.classList.remove('visible', 'active'));
      active = undefined;
    }
    updateRider();
  }

  function setPaused(value) {
    paused = value;
    document.documentElement.dataset.neonMotion = paused ? 'paused' : 'playing';
    document.dispatchEvent(new Event('neon-motion-change'));
    toggle.textContent = paused ? 'Play motion' : 'Pause motion';
    if (paused) city.classList.remove('ready');
    updateCity();
    updateRider();
  }

  options.forEach((button, i) => button.addEventListener('click', () => select(i)));
  const [previous, next] = section.querySelectorAll('.rider-arrows button');
  previous.addEventListener('click', () => select(current - 1));
  next.addEventListener('click', () => select(current + 1));
  section.addEventListener('keydown', event => {
    if (event.key !== 'ArrowLeft' && event.key !== 'ArrowRight') return;
    event.preventDefault();
    select(current + (event.key === 'ArrowRight' ? 1 : -1));
    options[current].focus();
  });
  toggle.addEventListener('click', () => setPaused(!paused));
  preference.addEventListener('change', event => setPaused(event.matches));
  setPaused(paused);

  const observer = new IntersectionObserver(entries => {
    for (const entry of entries) {
      if (entry.isIntersecting) visible.add(entry.target);
      else visible.delete(entry.target);
    }
    updateCity();
    updateRider();
  });
  observer.observe(city);
  observer.observe(section);
})();
