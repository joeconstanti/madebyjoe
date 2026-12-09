(() => {
  const search = document.querySelector('#prompt-search');
  const category = document.querySelector('#prompt-category');
  const description = document.querySelector('#category-description');
  const count = document.querySelector('#prompt-count');
  const empty = document.querySelector('#prompt-empty');
  const list = document.querySelector('#prompt-rows');
  const featuredList = document.querySelector('#featured-prompts');
  const template = document.querySelector('#prompt-template');

  function searchable(text) {
    return text.normalize('NFD').replace(/\p{M}/gu, '').toLowerCase();
  }

  async function copyPrompt(text, status) {
    try {
      await navigator.clipboard.writeText(text.textContent);
      status.textContent = 'Copied to clipboard.';
    } catch {
      const range = document.createRange();
      range.selectNodeContents(text);
      const selection = window.getSelection();
      selection.removeAllRanges();
      selection.addRange(range);
      status.textContent = 'Prompt selected. Use your device’s Copy command.';
    }
  }

  function renderLibrary(data) {
    const categories = new Map(data.categories.map(item => [item.id, item]));
    const rows = new Map();
    for (const item of categories.values()) {
      category.add(new Option(item.title, item.id));
    }

    for (const item of data.prompts) {
      const categoryTitle = categories.get(item.category).title;
      const row = template.content.firstElementChild.cloneNode(true);
      const text = row.querySelector('.prompt-text');
      row.id = `prompt-${item.id}`;
      row.querySelector('.prompt-meta').textContent = `${categoryTitle} · ${item.mode}`;
      row.querySelector('.prompt-name').textContent = item.title;
      row.querySelector('.prompt-input span').textContent = item.input;
      row.querySelector('.prompt-check span').textContent = item.check;
      text.textContent = item.prompt;
      const status = row.querySelector('[role="status"]');
      row.querySelector('button').addEventListener('click', () => copyPrompt(text, status));
      row.addEventListener('toggle', () => {
        if (!row.open) status.textContent = '';
      });
      const index = searchable([item.title, categoryTitle, item.mode, item.input, item.prompt, item.check].join(' '));
      rows.set(row.id, { row, category: item.category, index });
      list.append(row);
    }

    function updateResults() {
      const words = searchable(search.value).trim().split(/\s+/).filter(Boolean);
      let total = 0;
      for (const item of rows.values()) {
        const matches = (!category.value || category.value === item.category) &&
          words.every(word => item.index.includes(word));
        item.row.hidden = !matches;
        if (matches) total += 1;
      }
      description.textContent = categories.get(category.value)?.description ?? '';
      description.hidden = !description.textContent;
      count.textContent = total === 1 ? '1 prompt' : `${total} prompts`;
      empty.hidden = total !== 0;
      list.hidden = total === 0;
    }

    function clearFilters() {
      search.value = '';
      category.value = '';
      updateResults();
    }

    function revealPrompt(id) {
      const entry = rows.get(id);
      if (!entry) return;
      if (entry.row.hidden) clearFilters();
      entry.row.open = true;
      entry.row.querySelector('summary').focus({ preventScroll: true });
      entry.row.scrollIntoView({ block: 'start' });
    }

    const sources = new Map(data.sources.map(source => [source.id, source]));
    for (const item of data.featured) {
      const source = sources.get(item.source);
      const li = document.createElement('li');
      const recipe = document.createElement('a');
      recipe.href = `#prompt-${item.id}`;
      recipe.textContent = item.label;
      const credit = document.createElement('a');
      credit.href = source.url;
      credit.textContent = 'Google demo';
      credit.setAttribute('aria-label', `Google demo for ${item.label}`);
      credit.title = source.title;
      li.append(recipe, credit);
      featuredList.append(li);
    }

    search.addEventListener('input', updateResults);
    category.addEventListener('change', updateResults);
    document.querySelector('#clear-filters').addEventListener('click', () => {
      clearFilters();
      search.focus();
    });

    featuredList.addEventListener('click', event => {
      const link = event.target.closest('a');
      if (link && link.hash === location.hash) revealPrompt(link.hash.slice(1));
    });
    window.addEventListener('hashchange', () => revealPrompt(location.hash.slice(1)));

    updateResults();
    document.querySelector('#featured').hidden = false;
    document.querySelector('#browse').hidden = false;
    document.querySelector('#browse-link').hidden = false;
    if (location.hash) revealPrompt(location.hash.slice(1));
  }

  const pack = document.querySelector('a[download][href$=".json"]');
  fetch(pack.href, { cache: 'no-cache' })
    .then(response => {
      if (!response.ok) throw new Error(`Prompt pack request failed (${response.status})`);
      return response.json();
    })
    .then(renderLibrary)
    .catch(() => {
      document.querySelector('#library-error').hidden = false;
    });
})();
