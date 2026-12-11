(() => {
  const body = document.body;
  const menuButton = document.getElementById('menu-open');
  const menuClose = document.getElementById('menu-close');
  const sidebar = document.getElementById('docs-sidebar');
  const backdrop = document.querySelector('.sidebar-backdrop');
  const mobileNavigation = window.matchMedia('(max-width: 960px)');

  function syncSidebarAccess() {
    if (sidebar) sidebar.toggleAttribute('inert', mobileNavigation.matches && !body.classList.contains('nav-open'));
  }

  function setMenu(open) {
    const focusWasInside = sidebar?.contains(document.activeElement);
    body.classList.toggle('nav-open', open);
    if (menuButton) menuButton.setAttribute('aria-expanded', String(open));
    syncSidebarAccess();
    if (open && menuClose) menuClose.focus();
    if (!open && focusWasInside && menuButton) menuButton.focus();
  }

  syncSidebarAccess();
  if (sidebar) {
    try {
      const savedScroll = Number(sessionStorage.getItem('pqc-sidebar-scroll') || 0);
      sidebar.scrollTop = Number.isFinite(savedScroll) ? savedScroll : 0;
    } catch (_) {}
    let saveScrollPending = false;
    sidebar.addEventListener('scroll', () => {
      if (saveScrollPending) return;
      saveScrollPending = true;
      requestAnimationFrame(() => {
        try { sessionStorage.setItem('pqc-sidebar-scroll', String(sidebar.scrollTop)); } catch (_) {}
        saveScrollPending = false;
      });
    }, { passive: true });
  }
  mobileNavigation.addEventListener('change', () => {
    body.classList.remove('nav-open');
    menuButton?.setAttribute('aria-expanded', 'false');
    syncSidebarAccess();
  });

  menuButton?.addEventListener('click', () => setMenu(true));
  menuClose?.addEventListener('click', () => setMenu(false));
  backdrop?.addEventListener('click', () => setMenu(false));
  document.querySelectorAll('.sidebar a').forEach((link) => {
    link.addEventListener('click', () => setMenu(false));
  });

  const themeSwitcher = document.getElementById('theme-switcher');
  const themeSummary = document.getElementById('theme-summary');
  const systemTheme = window.matchMedia('(prefers-color-scheme: dark)');
  const themeChoices = [...document.querySelectorAll('[data-theme-choice]')];

  function applyTheme(preference = 'system', persist = false) {
    if (!['system', 'light', 'dark'].includes(preference)) preference = 'system';
    const dark = preference === 'dark' || (preference === 'system' && systemTheme.matches);
    const root = document.documentElement;
    root.dataset.themePreference = preference;
    root.dataset.theme = dark ? 'dark' : 'light';
    const themeColor = document.getElementById('theme-color');
    if (themeColor) themeColor.content = dark ? '#0a0a0a' : '#ffffff';
    const label = `Theme: ${preference[0].toUpperCase()}${preference.slice(1)}`;
    themeSummary?.setAttribute('aria-label', label);
    themeSummary?.setAttribute('title', label);
    themeChoices.forEach((button) => button.setAttribute('aria-pressed', String(button.dataset.themeChoice === preference)));
    if (persist) {
      try {
        if (preference === 'system') localStorage.removeItem('pqc-theme');
        else localStorage.setItem('pqc-theme', preference);
      } catch (_) {}
    }
  }

  applyTheme(document.documentElement.dataset.themePreference);
  systemTheme.addEventListener('change', () => {
    if (document.documentElement.dataset.themePreference === 'system') applyTheme('system');
  });
  themeChoices.forEach((button) => {
    button.addEventListener('click', () => {
      applyTheme(button.dataset.themeChoice, true);
      themeSwitcher.open = false;
      themeSummary.focus();
    });
  });
  document.addEventListener('click', (event) => {
    if (themeSwitcher?.open && !themeSwitcher.contains(event.target)) themeSwitcher.open = false;
  });
  window.addEventListener('storage', (event) => {
    if (event.key === 'pqc-theme') applyTheme(event.newValue || 'system');
  });

  const dialog = document.getElementById('search-dialog');
  const searchInput = document.getElementById('search-input');
  const resultsHost = document.getElementById('search-results');
  const searchForm = document.getElementById('search-form');
  let index = [];
  let indexRequest;
  let visibleResults = [];
  let selectedResult = 0;

  const fileIcon = '<svg class="icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" aria-hidden="true"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8Z"/><path d="M14 2v6h6M8 13h8M8 17h5"/></svg>';
  function loadIndex() {
    if (!indexRequest) {
      resultsHost.innerHTML = '<p class="search-hint">Loading research index…</p>';
      indexRequest = fetch('/search-index.json')
        .then((response) => {
          if (!response.ok) throw new Error('Search index could not be loaded.');
          return response.json();
        })
        .then((entries) => {
          index = entries;
          return entries;
        })
        .catch(() => {
          resultsHost.innerHTML = '<p class="search-empty">Search is unavailable. Open the research index from the navigation.</p>';
          return [];
        });
    }
    return indexRequest;
  }

  function selectResult(next) {
    if (!visibleResults.length) return;
    selectedResult = (next + visibleResults.length) % visibleResults.length;
    const links = resultsHost.querySelectorAll('.search-result');
    links.forEach((link, i) => {
      const selected = i === selectedResult;
      link.classList.toggle('selected', selected);
      link.setAttribute('aria-selected', String(selected));
      if (selected) link.scrollIntoView({ block: 'nearest' });
    });
  }

  function renderResults(query = '') {
    const terms = query.toLowerCase().trim().split(/\s+/).filter(Boolean);
    const featured = ['/TOUR.html', '/docs/threat-model.html', '/docs/standards.html', '/research/benchmarks.html', '/docs/migration-options.html'];
    const score = (entry) => {
      const title = entry.t.toLowerCase();
      const path = entry.u.toLowerCase();
      return terms.reduce((total, term) => total + (title === term ? -100 : title.startsWith(term) ? -30 : title.includes(term) ? -20 : path.includes(term) ? -4 : 0), 0);
    };
    const matches = terms.length
      ? index.filter((entry) => terms.every((term) => `${entry.t} ${entry.w}`.includes(term))).sort((a, b) => score(a) - score(b))
      : featured.map((route) => index.find((entry) => entry.u === route)).filter(Boolean);

    visibleResults = matches.slice(0, 9);
    selectedResult = 0;
    resultsHost.replaceChildren();

    if (!visibleResults.length) {
      const empty = document.createElement('p');
      empty.className = 'search-empty';
      empty.textContent = `No results for “${query.trim()}”. Try fewer words.`;
      resultsHost.append(empty);
      return;
    }

    visibleResults.forEach((entry, i) => {
      const link = document.createElement('a');
      link.className = `search-result${i === 0 ? ' selected' : ''}`;
      link.href = entry.u;
      link.setAttribute('role', 'option');
      link.setAttribute('aria-selected', String(i === 0));

      const icon = document.createElement('span');
      icon.className = 'search-result-icon';
      icon.innerHTML = fileIcon;

      const copy = document.createElement('span');
      copy.className = 'search-result-copy';
      const title = document.createElement('span');
      title.className = 'search-result-title';
      title.textContent = entry.t;
      const path = document.createElement('span');
      path.className = 'search-result-path';
      path.textContent = entry.u.replace('.html', '').replace(/^\//, '') || 'Home';
      copy.append(title, path);
      link.append(icon, copy);
      link.addEventListener('mouseenter', () => selectResult(i));
      resultsHost.append(link);
    });
  }

  async function openSearch(initialQuery = '') {
    if (!dialog || !searchInput) return;
    setMenu(false);
    if (themeSwitcher) themeSwitcher.open = false;
    if (!dialog.open) dialog.showModal();
    searchInput.value = initialQuery;
    searchInput.focus();
    searchInput.select();
    renderResults(initialQuery);
    await loadIndex();
    renderResults(searchInput.value);
  }

  document.getElementById('search-open')?.addEventListener('click', () => openSearch());
  document.getElementById('search-close')?.addEventListener('click', () => dialog.close());
  searchInput?.addEventListener('input', () => renderResults(searchInput.value));
  searchForm?.addEventListener('submit', (event) => {
    event.preventDefault();
    const selected = resultsHost.querySelectorAll('.search-result')[selectedResult];
    if (selected) window.location.href = selected.href;
  });
  searchInput?.addEventListener('keydown', (event) => {
    if (event.key === 'ArrowDown') {
      event.preventDefault();
      selectResult(selectedResult + 1);
    } else if (event.key === 'ArrowUp') {
      event.preventDefault();
      selectResult(selectedResult - 1);
    }
  });
  dialog?.addEventListener('click', (event) => {
    const rect = dialog.getBoundingClientRect();
    const outside = event.clientX < rect.left || event.clientX > rect.right || event.clientY < rect.top || event.clientY > rect.bottom;
    if (outside) dialog.close();
  });

  document.addEventListener('keydown', (event) => {
    if (event.key === 'Escape') {
      if (themeSwitcher?.open) {
        themeSwitcher.open = false;
        themeSummary?.focus();
      }
      if (dialog?.open) {
        event.preventDefault();
        dialog.close();
      }
      if (body.classList.contains('nav-open')) setMenu(false);
      return;
    }
    if (event.key === 'Tab' && mobileNavigation.matches && body.classList.contains('nav-open') && sidebar) {
      const focusable = [...sidebar.querySelectorAll('a[href], button:not([disabled])')];
      const first = focusable[0];
      const last = focusable[focusable.length - 1];
      if (event.shiftKey && document.activeElement === first) {
        event.preventDefault();
        last?.focus();
      } else if (!event.shiftKey && document.activeElement === last) {
        event.preventDefault();
        first?.focus();
      }
    }
    if ((event.metaKey || event.ctrlKey) && event.key.toLowerCase() === 'k') {
      event.preventDefault();
      if (dialog?.open) dialog.close();
      else openSearch();
    }
  });

  const initialQuery = new URLSearchParams(window.location.search).get('q');
  if (initialQuery && /\/index-page(?:\.html)?$/.test(window.location.pathname)) openSearch(initialQuery);

  const tocLinks = [...document.querySelectorAll('.toc a[href^="#"]')];
  if (tocLinks.length) {
    const headings = tocLinks.map((link) => document.getElementById(link.hash.slice(1))).filter(Boolean);
    let ticking = false;
    const updateToc = () => {
      let active = headings[0];
      headings.forEach((heading) => {
        if (heading.getBoundingClientRect().top <= 128) active = heading;
      });
      tocLinks.forEach((link) => {
        const selected = link.hash === `#${active.id}`;
        link.classList.toggle('active', selected);
        if (selected) link.setAttribute('aria-current', 'location');
        else link.removeAttribute('aria-current');
      });
      ticking = false;
    };
    window.addEventListener('scroll', () => {
      if (!ticking) {
        window.requestAnimationFrame(updateToc);
        ticking = true;
      }
    }, { passive: true });
    updateToc();
  }

  document.querySelectorAll('[data-key-lab]').forEach((lab) => {
    const tabs = [...lab.querySelectorAll('[data-lab-tab]')];
    const panels = [...lab.querySelectorAll('[data-terminal-panel]')];
    const next = lab.querySelector('[data-lab-next]');
    const stage = lab.querySelector('.terminal-stage');
    let current = 0;

    function selectStage(index, focusTab = false) {
      current = (index + tabs.length) % tabs.length;
      tabs.forEach((tab, i) => {
        const selected = i === current;
        tab.setAttribute('aria-selected', String(selected));
        tab.tabIndex = selected ? 0 : -1;
        panels[i].hidden = !selected;
      });
      const label = tabs[current].getAttribute('aria-label').replace(/^Stage \d+: /, '');
      stage.textContent = `${current + 1} / ${tabs.length} · ${label}`;
      next.textContent = current === tabs.length - 1 ? 'Restart pipeline' : 'Next stage';
      if (focusTab) tabs[current].focus();
    }

    tabs.forEach((tab, index) => {
      tab.addEventListener('click', () => selectStage(index));
      tab.addEventListener('keydown', (event) => {
        let destination;
        if (event.key === 'ArrowRight') destination = current + 1;
        else if (event.key === 'ArrowLeft') destination = current - 1;
        else if (event.key === 'Home') destination = 0;
        else if (event.key === 'End') destination = tabs.length - 1;
        else return;
        event.preventDefault();
        selectStage(destination, true);
      });
    });
    next?.addEventListener('click', () => selectStage(current + 1));
    selectStage(0);
  });

  document.querySelectorAll('[data-live-hasher]').forEach((lab) => {
    const input = lab.querySelector('textarea');
    const size = lab.querySelector('[data-input-size]');
    const nibbles = lab.querySelector('[data-nibbles]');
    const digestText = lab.querySelector('[data-digest-text]');
    const binary = lab.querySelector('[data-binary]');
    const copy = lab.querySelector('[data-copy-digest]');
    const privacy = lab.querySelector('.hasher-privacy');
    const encoder = new TextEncoder();
    let revision = 0;
    let currentDigest = digestText.textContent;
    let copyTimer;

    function renderDigest(hex) {
      currentDigest = hex;
      const cells = document.createDocumentFragment();
      [...hex].forEach((character) => {
        const cell = document.createElement('span');
        cell.textContent = character;
        cells.append(cell);
      });
      nibbles.replaceChildren(cells);
      digestText.textContent = hex;
      const bits = [...hex].map((character) => Number.parseInt(character, 16).toString(2).padStart(4, '0')).join('');
      binary.textContent = bits.match(/.{1,64}/g).join('\n');
    }

    async function hashInput() {
      const currentRevision = ++revision;
      const bytes = encoder.encode(input.value);
      size.textContent = `${bytes.length} byte${bytes.length === 1 ? '' : 's'}`;
      nibbles.setAttribute('aria-busy', 'true');
      try {
        if (!window.crypto?.subtle) throw new Error('Web Crypto unavailable');
        const digest = await window.crypto.subtle.digest('SHA-256', bytes);
        if (currentRevision !== revision) return;
        const hex = [...new Uint8Array(digest)].map((byte) => byte.toString(16).padStart(2, '0')).join('');
        renderDigest(hex);
        privacy.textContent = 'Computed in your browser. Nothing is sent anywhere. Never paste a real seed phrase or private key.';
      } catch (_) {
        if (currentRevision === revision) privacy.textContent = 'Live hashing is unavailable in this browser context. Try a current browser over HTTPS.';
      } finally {
        if (currentRevision === revision) nibbles.setAttribute('aria-busy', 'false');
      }
    }

    input.addEventListener('input', hashInput);
    copy?.addEventListener('click', async () => {
      clearTimeout(copyTimer);
      try {
        await navigator.clipboard.writeText(currentDigest);
        copy.textContent = 'Copied';
      } catch (_) {
        copy.textContent = 'Copy failed';
      }
      copyTimer = setTimeout(() => { copy.textContent = 'Copy digest'; }, 1000);
    });
    hashInput();
  });

  document.querySelectorAll('.ytfacade').forEach((button) => {
    button.addEventListener('click', () => {
      const iframe = document.createElement('iframe');
      iframe.src = `https://www.youtube-nocookie.com/embed/${button.dataset.yt}?autoplay=1&rel=0`;
      iframe.title = button.getAttribute('aria-label');
      iframe.loading = 'lazy';
      iframe.setAttribute('allow', 'accelerometer; autoplay; encrypted-media; picture-in-picture');
      iframe.setAttribute('allowfullscreen', '');
      button.replaceWith(iframe);
    });
  });
})();
