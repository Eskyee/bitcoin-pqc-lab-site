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
    const generate = lab.querySelector('[data-lab-generate]');
    const stage = lab.querySelector('.terminal-stage');
    const reducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)');
    let current = 0;
    let running = false;
    let runVersion = 0;

    const pause = (milliseconds) => reducedMotion.matches ? Promise.resolve() : new Promise((resolve) => setTimeout(resolve, milliseconds));
    const setText = (selector, value) => {
      const element = lab.querySelector(selector);
      if (element) element.textContent = value;
    };

    function stopRun() {
      if (running) runVersion += 1;
      running = false;
      lab.removeAttribute('data-running');
      generate.textContent = 'Start live key run';
    }

    function selectStage(index, focusTab = false, fromRun = false) {
      if (!fromRun && running) stopRun();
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

    function renderPaddedBlock(hex) {
      setText('[data-sha-padded-hex]', hex);
      const bits = [...hex].map((character) => Number.parseInt(character, 16).toString(2).padStart(4, '0')).join('');
      setText('[data-sha-padded-bits]', bits.match(/.{1,64}/g).join('\n'));
    }

    function renderRound(step) {
      setText('[data-sha-round]', String(step.round).padStart(2, '0'));
      setText('[data-sha-word]', step.word);
      setText('[data-sha-constant]', step.constant);
      setText('[data-sha-t1]', step.t1);
      setText('[data-sha-t2]', step.t2);
      step.state.forEach((value, i) => setText(`[data-sha-register="${i}"]`, value));
      const meter = lab.querySelector('[data-sha-meter]');
      if (meter) meter.style.width = `${(step.round / 64) * 100}%`;
      setText('[data-sha-status]', step.round === 0 ? '512-bit block ready' : step.round < 64 ? 'Computing Ch · Maj · Σ0 · Σ1' : '64 rounds verified against Noble');
      lab.querySelector('[data-sha-monitor]')?.setAttribute('data-active', String(step.round > 0 && step.round < 64));
    }

    async function runPipeline() {
      const engine = window.PqcKeyEngine;
      if (!engine) {
        stage.textContent = 'Local key engine could not load. The fixed example is still available.';
        return;
      }
      runVersion += 1;
      const version = runVersion;
      running = true;
      lab.dataset.running = 'true';
      generate.textContent = 'Stop walkthrough';
      try {
        const secret = engine.generateSecret();
        if (version !== runVersion) return;
        setText('[data-key-private]', secret);
        setText('[data-key-label]', 'RANDOM LOCAL SCALAR · EXPOSED DEMO · NO FUNDS');
        setText('[data-key-sha]', 'pending — executing the trace');
        setText('[data-key-hash160]', 'pending digest verification');
        setText('[data-key-address]', 'pending HASH160 + Base58Check');
        setText('[data-key-address-label]', 'LEGACY P2PKH ADDRESS · EXPOSED LOCAL DEMO · NO FUNDS');
        setText('[data-terminal-context]', 'key-lab — local random demo · education only');
        const privateCommand = lab.querySelector('[data-private-command]');
        if (privateCommand) privateCommand.innerHTML = '<span>lab$</span> generate --curve secp256k1 --local';
        selectStage(0, false, true);
        stage.textContent = '1 / 4 · Valid random secp256k1 scalar generated locally';
        await pause(400);
        if (version !== runVersion) return;

        const publicKey = engine.derivePublic(secret);
        setText('[data-key-public]', publicKey.hex);
        setText('[data-key-x]', publicKey.x);
        const parity = lab.querySelector('[data-key-parity]');
        if (parity) parity.innerHTML = `<b>${publicKey.parity}</b> ${publicKey.parity === '02' ? 'even' : 'odd'} y-coordinate`;
        const x = lab.querySelector('[data-key-x]');
        if (x) x.innerHTML = `<b>${publicKey.x.slice(0, 4)}…${publicKey.x.slice(-6)}</b> x-coordinate`;
        const publicNote = lab.querySelector('[data-public-note]');
        if (publicNote) publicNote.textContent = 'Derived locally with Noble’s secp256k1 implementation, using the same P = kG construction and compressed serialization as Bitcoin Core.';
        selectStage(1, false, true);
        stage.textContent = '2 / 4 · Actual compressed public point derived';
        await pause(400);
        if (version !== runVersion) return;

        selectStage(2, false, true);
        stage.textContent = '3 / 4 · Executing real 32-bit SHA-256 rounds';
        const trace = engine.traceSha256(publicKey.hex);
        let step = trace.next();
        let lastStep;
        while (!step.done) {
          if (version !== runVersion) return;
          lastStep = step.value;
          if (step.value.round === 0) renderPaddedBlock(step.value.paddedHex);
          renderRound(step.value);
          await pause(step.value.round === 0 ? 400 : 16);
          step = trace.next();
        }
        if (version !== runVersion || !lastStep?.digest) return;

        const result = engine.deriveAddress(publicKey.hex);
        if (result.sha256 !== lastStep.digest) throw new Error('Digest confirmation mismatch');
        setText('[data-key-sha]', result.sha256);
        setText('[data-key-hash160]', result.hash160);
        setText('[data-key-address]', result.address);
        selectStage(3, false, true);
        stage.textContent = '4 / 4 · Digest verified · HASH160 derived · Base58Check encoded';
        await pause(400);
      } catch (error) {
        if (version === runVersion) {
          stage.textContent = `Run stopped: ${error.message}`;
          console.error('Key lab run failed', error);
        }
      } finally {
        if (version === runVersion) {
          running = false;
          delete lab.dataset.running;
          generate.textContent = 'Start another local key';
        }
      }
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
    generate?.addEventListener('click', () => {
      if (running) {
        stopRun();
        stage.textContent = 'Walkthrough stopped. Start again to generate a new local key.';
      } else runPipeline();
    });
    selectStage(0);
  });

  document.querySelectorAll('[data-quantum-map]').forEach((lab) => {
    const scenarios = {
      hidden: {
        public: 'Only a hash is public while the output remains unspent',
        shor: 'No public point is available as Shor’s discrete-log input',
        result: 'There is no direct exposed-key recovery path in this state',
        window: 'Temporary protection only; the public key is normally revealed when spending',
      },
      exposed: {
        public: 'Published: P = kG, or Taproot’s tweaked Q',
        shor: 'Mathematically applicable once a CRQC exists',
        result: 'A valid signature under the recovered scalar',
        window: 'Long exposure: as long as that key still controls an unspent output',
      },
      race: {
        public: 'The spending transaction has just broadcast the public key',
        shor: 'The attacker must recover k before the honest spend confirms',
        result: 'A competing valid spend of the same inputs, then a race for confirmation',
        window: 'Short exposure: minutes-scale derivation, fee ordering, propagation, and block timing',
      },
    };
    const buttons = [...lab.querySelectorAll('[data-exposure]')];
    buttons.forEach((button) => {
      button.addEventListener('click', () => {
        const scenario = scenarios[button.dataset.exposure];
        buttons.forEach((item) => item.setAttribute('aria-pressed', String(item === button)));
        Object.entries(scenario).forEach(([field, value]) => {
          lab.querySelector(`[data-quantum-field="${field}"]`).textContent = value;
        });
      });
    });
  });

  document.querySelectorAll('[data-benchmark]').forEach((lab) => {
    const engine = window.PqcKeyEngine;
    const run = lab.querySelector('[data-benchmark-run]');
    const status = lab.querySelector('[data-benchmark-status]');
    const fixedSecret = '0000000000000000000000000000000000000000000000000000000000000001';
    const fixedPublic = engine?.derivePublic(fixedSecret);
    let running = false;

    const formatDuration = (milliseconds) => milliseconds < 0.001 ? `${(milliseconds * 1e6).toFixed(1)} ns` : milliseconds < 1 ? `${(milliseconds * 1000).toFixed(1)} µs` : `${milliseconds.toFixed(2)} ms`;
    const formatRate = (rate) => rate >= 1e9 ? `${(rate / 1e9).toFixed(2)} billion/s` : rate >= 1e6 ? `${(rate / 1e6).toFixed(2)} million/s` : rate >= 1e3 ? `${(rate / 1e3).toFixed(1)} thousand/s` : `${rate.toFixed(1)}/s`;
    const formatExponential = (value) => `${value.toExponential(2).replace('e+', ' × 10^')}`;
    const writeMetric = (name, milliseconds) => {
      const rate = 1000 / milliseconds;
      lab.querySelector(`[data-bench-${name}-time]`).textContent = formatDuration(milliseconds);
      lab.querySelector(`[data-bench-${name}-rate]`).textContent = formatRate(rate);
      return rate;
    };

    if (!engine || !fixedPublic) {
      status.textContent = 'Benchmark unavailable because the local key engine did not load.';
      run.disabled = true;
      return;
    }

    async function measure(name, operation, iterations) {
      operation();
      const samples = [];
      for (let sample = 0; sample < 5; sample++) {
        await new Promise((resolve) => requestAnimationFrame(resolve));
        const start = performance.now();
        for (let i = 0; i < iterations; i++) operation();
        samples.push((performance.now() - start) / iterations);
      }
      samples.sort((a, b) => a - b);
      return writeMetric(name, samples[2]);
    }

    run?.addEventListener('click', async () => {
      if (running) return;
      running = true;
      run.disabled = true;
      run.textContent = 'Measuring…';
      lab.querySelector('[data-preimage-estimate]').textContent = 'Running actual operations. No animation delays are included.';
      try {
        status.textContent = 'Measuring secp256k1 public-key derivation…';
        await measure('key', () => engine.derivePublic(fixedSecret), 8);
        status.textContent = 'Measuring SHA-256 over the 33-byte public key…';
        const hashRate = await measure('hash', () => engine.hashBytes(fixedPublic.bytes), 2048);
        status.textContent = 'Measuring HASH160 and Base58Check…';
        await measure('address', () => engine.deriveAddress(fixedPublic.hex), 256);
        status.textContent = 'Measuring the independently traced 64 rounds and Noble self-check…';
        await measure('trace', () => engine.traceDigest(fixedPublic.hex), 4);
        const years = Math.pow(2, 256) / hashRate / (365.25 * 24 * 60 * 60);
        lab.querySelector('[data-preimage-estimate]').textContent = `At the measured ${formatRate(hashRate)} SHA-256 rate, 2^256 / rate is approximately ${formatExponential(years)} years. Illustration only: generic trials have additional costs, and this is not an attack forecast.`;
        status.textContent = 'Median of 5 samples complete. No network requests or animation delays included.';
        run.textContent = 'Measure again';
      } catch (error) {
        status.textContent = `Benchmark failed: ${error.message}`;
        console.error('Device benchmark failed', error);
        run.textContent = 'Try measurement again';
      } finally {
        running = false;
        run.disabled = false;
      }
    });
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

  const resourceBrowser = document.querySelector('.resource-browser');
  if (resourceBrowser) {
    const input = resourceBrowser.querySelector('#resource-query');
    const items = [...resourceBrowser.querySelectorAll('[data-resource-track]')];
    const filters = [...resourceBrowser.querySelectorAll('[data-resource-filter]')];
    const count = resourceBrowser.querySelector('[data-resource-count]');
    let track = 'all';
    const filter = () => {
      const query = input.value.trim().toLowerCase();
      let visible = 0;
      items.forEach((item) => {
        const matchesTrack = track === 'all' || item.dataset.resourceTrack === track;
        const matchesQuery = !query || item.dataset.resourceSearch.includes(query);
        item.hidden = !(matchesTrack && matchesQuery);
        if (!item.hidden) visible += 1;
      });
      count.textContent = visible ? `${visible} of ${items.length} resources` : 'No resources match. Try a broader search.';
    };
    input.addEventListener('input', filter);
    filters.forEach((button) => {
      button.addEventListener('click', () => {
        track = button.dataset.resourceFilter;
        filters.forEach((item) => item.setAttribute('aria-pressed', String(item === button)));
        filter();
      });
    });
    filter();
  }

  const mediaQuery = document.getElementById('media-query');
  if (mediaQuery) {
    const items = [...document.querySelectorAll('[data-media-track]')];
    const filters = [...document.querySelectorAll('[data-media-filter]')];
    const count = document.querySelector('[data-media-count]');
    let track = 'all';
    const filter = () => {
      const query = mediaQuery.value.trim().toLowerCase();
      let visible = 0;
      items.forEach((item) => {
        const matchesTrack = track === 'all' || item.dataset.mediaTrack === track;
        const matchesQuery = !query || item.dataset.mediaSearch.includes(query);
        item.hidden = !(matchesTrack && matchesQuery);
        if (!item.hidden) visible += 1;
      });
      count.textContent = visible ? `${visible} of ${items.length} selections` : 'No selections match. Try a broader search.';
    };
    mediaQuery.addEventListener('input', filter);
    filters.forEach((button) => {
      button.addEventListener('click', () => {
        track = button.dataset.mediaFilter;
        filters.forEach((item) => item.setAttribute('aria-pressed', String(item === button)));
        filter();
      });
    });
    filter();
  }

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
