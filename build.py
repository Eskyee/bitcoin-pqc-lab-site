#!/usr/bin/env python3
"""Build the bitcoin-pqc-lab site with the supplied Vercel design tokens.
Reads synced content/ (run sync.sh first), writes dist/*.html + assets. Homepage = Vercel-style hero + TOUR.
INDEX.md builds to /index-page (clean URL), never overwrites the homepage."""
from pathlib import Path
import re, html, shutil
from lab import home_key_lab, deep_dive_body, SEARCH_TEXT
from resources import library_body, security_body, protocol_body, quantum_body, chill_body, claims_body
from episodes import episode_brief_body

site = Path(__file__).resolve().parent
content = site / 'content'
out = site / 'dist'
if out.exists():
    shutil.rmtree(out)
out.mkdir(parents=True)

def md_to_html(md: str, base: Path) -> str:
    def resolve(url):
        if url.startswith(('http://', 'https://', '#', 'mailto:')):
            return url
        p = url.split('#')[0]
        if not p:
            return url
        cand = (base / p)
        try:
            rel = cand.resolve().relative_to((site / 'content').resolve())
        except Exception:
            rel = Path(p)
        # docs/ source links siblings bare (e.g. threat-model.md inside docs/) - resolve under docs/
        if not (content := (site / 'content')):  # placeholder to keep linters calm
            pass
        if rel.parts and rel.parts[0] not in ('docs', 'research', 'assets') and (site / 'content' / rel).suffix != '.py':
            if (site / 'content' / 'docs' / rel.name).exists() and p.endswith('.md'):
                rel = Path('docs') / rel.name
        # normalize ../ segments (e.g. docs/*.md linking ../research/x.md)
        _norm=[]
        for _seg in rel.parts:
            if _seg=='..':
                if _norm: _norm.pop()
            elif _seg not in ('.',''):
                _norm.append(_seg)
        rel=Path(*_norm) if _norm else Path('.')
        parts = rel.parts
        if parts and parts[0] == 'assets':
            return '/' + '/'.join(parts)
        if str(rel) == 'INDEX.md':
            return '/index-page.html'
        if p.endswith('.md'):
            if str(rel).startswith(('docs/', 'research/')) or '/' in str(rel):
                return '/' + rel.with_suffix('.html').as_posix()
            return '/' + rel.with_suffix('.html').as_posix()
        return '/' + '/'.join(parts)

    def inline(s):
        s = html.escape(s)
        s = re.sub(r'!\[([^\]]*)\]\(([^)]+)\)',
                   lambda m: f'<img src="{html.escape(resolve(m.group(2)), quote=True)}" alt="{html.escape(m.group(1), quote=True)}" loading="lazy" width="920" height="520" style="max-width:100%;height:auto" />', s)
        s = re.sub(r'\[([^\]]+)\]\(([^)]+)\)',
                   lambda m: f'<a href="{html.escape(resolve(m.group(2)), quote=True)}">{m.group(1)}</a>', s)
        s = re.sub(r'\*\*([^*]+)\*\*', r'<strong>\1</strong>', s)
        # autolink bare URLs not already inside href/src (markdown links/images handled above)
        s = re.sub(r'(?<!href=")(?<!src=")(https?://[^\s<]+)', r'<a href="\1">\1</a>', s)
        s = re.sub(r'`([^`]+)`', r'<code>\1</code>', s)
        return s

    lines = md.splitlines()
    res = []; i = 0; in_code = False; code = []; in_ul = False

    def flush_code():
        nonlocal code
        if code:
            res.append('<pre><code>' + html.escape('\n'.join(code)) + '</code></pre>'); code = []

    def close_ul():
        nonlocal in_ul
        if in_ul:
            res.append('</ul>'); in_ul = False

    while i < len(lines):
        line = lines[i]
        if line.strip().startswith('```'):
            if in_code:
                flush_code(); in_code = False
            else:
                close_ul(); in_code = True
            i += 1; continue
        if in_code:
            code.append(line); i += 1; continue
        if not line.strip():
            close_ul(); i += 1; continue
        m = re.match(r'^(#{1,6})\s+(.*)$', line)
        if m:
            close_ul(); lvl = len(m.group(1))
            res.append(f'<h{lvl} id="{re.sub(r"[^a-z0-9]+","-",m.group(2).lower()).strip("-")}">{inline(m.group(2).strip())}</h{lvl}>'); i += 1; continue
        if set(line.strip()) <= {'-', ' '} and len(line.strip()) >= 3:
            close_ul(); res.append('<hr/>'); i += 1; continue
        if line.lstrip().startswith(('- ', '* ')):
            if not in_ul:
                res.append('<ul>'); in_ul = True
            res.append('<li>' + inline(line.lstrip()[2:].strip()) + '</li>'); i += 1; continue
        if line.strip().startswith('|') and '|' in line.strip()[1:]:
            close_ul()
            rows = []
            while i < len(lines) and lines[i].strip().startswith('|'):
                rows.append(lines[i].strip()); i += 1
            def cells(r): return [c.strip() for c in r.strip('|').split('|')]
            if len(rows) >= 2 and set(rows[1].replace('|', '').replace('-', '').replace(':', '').strip()) == set():
                head = cells(rows[0]); body = rows[2:]
                th = ''.join(f'<th>{inline(c)}</th>' for c in head)
                trs = ''.join('<tr>' + ''.join(f'<td>{inline(c)}</td>' for c in cells(r)) + '</tr>' for r in body)
                res.append(f'<div class="tablewrap"><table><thead><tr>{th}</tr></thead><tbody>{trs}</tbody></table></div>')
            else:
                res.append('<p>' + inline(line) + '</p>')
            continue
        if re.match(r'^\d+\.\s+', line.strip()):
            close_ul(); res.append('<p>' + inline(line.strip()) + '</p>'); i += 1; continue
        close_ul(); res.append('<p>' + inline(line.strip()) + '</p>'); i += 1
    close_ul(); flush_code()
    return '\n'.join(res)

NAV = [
    ("Start", [("Tour (60s)", "TOUR.html"), ("Index", "index-page.html"), ("FAQ", "FAQ.html"), ("Progress", "PROGRESS.html")]),
    ("Threat & keys", [("Threat model", "docs/threat-model.html"), ("Address types", "docs/address-types.html"), ("Key history", "docs/bitcoin-key-history.html"), ("Key & SHA-256 lab", "docs/key-lab.html"), ("Satoshi vision", "docs/satoshi-vision.html")]),
    ("Standards & costs", [("Standards", "docs/standards.html"), ("Fee economics", "docs/fee-economics.html"), ("Benchmarks", "research/benchmarks.html"), ("Size reproduction", "research/size-reproduction.html")]),
    ("Deep dives", [("Schemes", "docs/schemes-deep-dive.html"), ("NIST competition", "docs/nist-competition.html"), ("Taproot vs P2MR", "docs/taproot-p2mr-deep-dive.html"), ("Signatures vs KEM", "docs/signatures-vs-kem.html"), ("Rewrite or patch?", "docs/rewrite-or-patch.html"), ("Boards & creators", "docs/boards-and-creators.html"), ("Curves & weaknesses", "docs/curves-and-weaknesses.html"), ("bk curves paper", "docs/bk-curves-and-classical-break-claims.html"), ("Other candidates", "docs/other-candidates.html")]),
    ("Migration", [("Migration options", "docs/migration-options.html"), ("Decision paper", "docs/decision-paper.html"), ("Open questions", "docs/open-questions.html")]),
    ("Research notes", [("Mempool race", "research/mempool-race.html"), ("Inventory method", "research/inventory-method.html"), ("P2MR prototype", "research/p2mr-mldsa-prototype.html"), ("PQB survey", "research/pqb-fireblocks.html"), ("Community discussion", "research/community-discussion.html")]),
    ("Library", [("Research library", "resources/index.html"), ("Key security", "resources/security.html"), ("Protocol & nodes", "resources/protocol.html"), ("Quantum research", "resources/quantum.html"), ("Chill-out room", "resources/chill.html"), ("Vitalik & privacy", "resources/vitalik-quantum-privacy.html"), ("Evaluate claims", "resources/attack-claims.html")]),
    ("Reference", [("Sources", "docs/sources.html"), ("History & references", "docs/history-and-references.html"), ("AI invitation", "docs/ai-invitation.html"), ("Contributing", "CONTRIBUTING.html")]),
]

def sidebar(active):
    out = []
    for sec, items in NAV:
        out.append(f'<section class="sidebar-section"><p class="navsec">{html.escape(sec)}</p>')
        for label, href in items:
            cls = ' class="active" aria-current="page"' if href == active else ''
            out.append(f'<a href="/{href}"{cls}>{html.escape(label)}</a>')
        out.append('</section>')
    return '\n'.join(out)


def icon(name):
    paths = {
        'search': '<circle cx="11" cy="11" r="7"/><path d="m20 20-4-4"/>',
        'menu': '<path d="M4 7h16M4 12h16M4 17h16"/>',
        'close': '<path d="m6 6 12 12M18 6 6 18"/>',
        'github': '<path d="M15 22v-4a4.8 4.8 0 0 0-1-3.5c3 0 6-2 6-5.5.08-1.25-.27-2.48-1-3.5.28-1.15.28-2.35 0-3.5 0 0-1 0-3 1.5-2.64-.5-5.36-.5-8 0C6 2 5 2 5 2c-.3 1.15-.3 2.35 0 3.5A5.4 5.4 0 0 0 4 9c0 3.5 3 5.5 6 5.5-.39.49-.68 1.05-.85 1.65-.17.6-.22 1.23-.15 1.85v4"/><path d="M9 18c-4.51 2-5-2-7-2"/>',
        'arrow-up-right': '<path d="M7 17 17 7M7 7h10v10"/>',
        'arrow-right': '<path d="M5 12h14m-6-6 6 6-6 6"/>',
        'chevron-right': '<path d="m9 18 6-6-6-6"/>',
        'check': '<path d="m5 12 4 4L19 6"/>',
        'shield': '<path d="M20 13c0 5-3.5 7.5-8 9-4.5-1.5-8-4-8-9V5l8-3 8 3Z"/><path d="m9 12 2 2 4-4"/>',
        'book': '<path d="M2 4h6a4 4 0 0 1 4 4v14a3 3 0 0 0-3-3H2ZM22 4h-6a4 4 0 0 0-4 4v14a3 3 0 0 1 3-3h7Z"/>',
        'flask': '<path d="M9 3h6M10 3v6L4.5 18a1.4 1.4 0 0 0 1.2 2h12.6a1.4 1.4 0 0 0 1.2-2L14 9V3"/><path d="M7 15h10"/>',
        'play': '<path d="m8 5 11 7-11 7Z" fill="currentColor" stroke="none"/>',
        'sun': '<circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.93 4.93l1.42 1.42M17.66 17.66l1.41 1.41M2 12h2M20 12h2M4.93 19.07l1.42-1.42M17.66 6.34l1.41-1.41"/>',
        'moon': '<path d="M20.9 13.1A9 9 0 1 1 10.9 3.1a7 7 0 0 0 10 10Z"/>',
        'monitor': '<rect x="2" y="3" width="20" height="14" rx="2"/><path d="M8 21h8M12 17v4"/>',
    }
    return f'<svg class="icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{paths[name]}</svg>'


def brand():
    mark = '<span class="brand-mark" aria-hidden="true"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><rect x="5" y="10" width="14" height="11" rx="2"/><path d="M8 10V7a4 4 0 0 1 8 0v3M12 14v3"/></svg></span>'
    return mark + '<span class="brand-name">bitcoin-pqc-lab</span>'

READING_ORDER = ['TOUR.html','README.html','docs/threat-model.html','docs/address-types.html','docs/bitcoin-key-history.html','docs/key-lab.html','docs/standards.html','docs/fee-economics.html','research/benchmarks.html','docs/nist-competition.html','docs/history-and-references.html','docs/taproot-p2mr-deep-dive.html','docs/migration-options.html','docs/decision-paper.html','docs/rewrite-or-patch.html','docs/satoshi-vision.html','docs/bk-curves-and-classical-break-claims.html','docs/schemes-deep-dive.html','docs/curves-and-weaknesses.html','docs/other-candidates.html','docs/signatures-vs-kem.html','docs/boards-and-creators.html','docs/sources.html','docs/open-questions.html']
LABELS = {}
for _sec, _items in NAV:
    for _label, _href in _items:
        LABELS[_href] = _label


# --- YouTube embeds (privacy-lite thumbnail facade; click/tap loads player) ---
YOUTUBE_EMBEDS = {
    "TOUR.html": [("E5GrgcyoA3o", "NIST's PQC Standardization Explained - Full Conversation (SandboxAQ)")],
    "docs/threat-model.html": [("E5GrgcyoA3o", "NIST's PQC Standardization Explained - Full Conversation (SandboxAQ)")],
    "docs/standards.html": [("E5GrgcyoA3o", "NIST PQC Standardization Explained - SandboxAQ"), ("_MoRcYLN-7U", "Post Quantum Cryptography - Computerphile")],
    "docs/taproot-p2mr-deep-dive.html": [("gF4Mkkhyz1Q", "MIT OCW 16. MAST, Taproot, Graftroot"), ("1gRCVLgkyAE", "Taproot and Schnorr Workshop Intro - Bitcoin Optech")],
    "docs/schemes-deep-dive.html": [("JvqUS8Ai87g", "Dilithium Signatures (ML-DSA)"), ("caLRQfGOElY", "Falcon signatures (FN-DSA)")],
    "docs/boards-and-creators.html": [("F_amnD9Hw80", "I Asked an RSA Inventor If AI Could Break His Encryption - Ted Hesser / Len Adleman")],
}
def youtube_facades(route):
    vids = YOUTUBE_EMBEDS.get(route, [])
    if not vids:
        return ""
    cards = []
    for vid, label in vids:
        cards.append(
            '<figure class="ytcard"><button type="button" class="ytfacade" data-yt="'
            + vid
            + '" aria-label="Play video: '
            + html.escape(label, quote=True)
            + '"><img src="https://i.ytimg.com/vi/'
            + vid
            + '/hqdefault.jpg" alt="" loading="lazy" width="480" height="360" />'
            + '<span class="ytplay" aria-hidden="true">' + icon('play') + '</span><span class="ytlabel">'
            + html.escape(label)
            + '</span></button><figcaption><a href="https://youtu.be/'
            + vid
            + '" target="_blank" rel="noreferrer">Watch on YouTube &#8599;</a></figcaption></figure>'
        )
    return '<section class="ytrow" aria-label="Watch alongside"><h2>Watch alongside</h2><div class="ytgrid">' + ''.join(cards) + '</div></section>'

def prevnext(route):
    if route not in READING_ORDER:
        return ''
    i = READING_ORDER.index(route)
    prev = READING_ORDER[i-1] if i > 0 else None
    nxt = READING_ORDER[i+1] if i+1 < len(READING_ORDER) else None
    parts = ['<nav class="prevnext" aria-label="Reading order">']
    parts.append(f'<a href="/{prev}"><span class="direction">Previous</span><span class="label">{html.escape(LABELS.get(prev, prev.replace(".html","")))}</span></a>' if prev else '<span></span>')
    parts.append(f'<a class="next" href="/{nxt}"><span class="direction">Next</span><span class="label">{html.escape(LABELS.get(nxt, nxt.replace(".html","")))}</span></a>' if nxt else '<span></span>')
    parts.append('</nav>')
    return ''.join(parts)


def toc(body_html):
    links = []
    for match in re.finditer(r'<h([23]) id="([^"]+)">(.*?)</h\1>', body_html):
        level, anchor, content = match.groups()
        label = html.unescape(re.sub(r'<[^>]+>', '', content))
        links.append(f'<a class="level-{level}" href="#{html.escape(anchor, quote=True)}">{html.escape(label)}</a>')
    if not links:
        return '<div></div>'
    return '<nav class="toc" aria-label="On this page"><p class="toc-title">On this page</p>' + ''.join(links) + '</nav>'


def theme_switcher():
    options = [('system', 'System', 'monitor'), ('light', 'Light', 'sun'), ('dark', 'Dark', 'moon')]
    choices = ''.join(f'<button class="theme-option" type="button" data-theme-choice="{value}" aria-pressed="false">{icon(glyph)}<span>{label}</span><span class="option-check">{icon("check")}</span></button>' for value, label, glyph in options)
    symbols = ''.join(f'<span class="theme-symbol" data-theme-symbol="{value}">{icon(glyph)}</span>' for value, _label, glyph in options)
    return f'<details class="theme-switcher" id="theme-switcher"><summary class="icon-button" id="theme-summary" aria-label="Theme: System" title="Theme: System">{symbols}</summary><div class="theme-options" role="group" aria-label="Appearance">{choices}</div></details>'


def site_header(route, home=False):
    nav_items = [('Tour', '/TOUR.html', {'TOUR.html'}), ('Research', '/index-page.html', {'index-page.html', 'README.html'}), ('Migration', '/docs/migration-options.html', {'docs/migration-options.html', 'docs/decision-paper.html'}), ('Library', '/resources/index.html', {'resources/index.html', 'resources/security.html', 'resources/protocol.html', 'resources/quantum.html', 'resources/chill.html', 'resources/vitalik-quantum-privacy.html', 'resources/attack-claims.html'})]
    links = []
    for label, href, active_routes in nav_items:
        current = ' aria-current="page"' if route in active_routes and not home else ''
        links.append(f'<a href="{href}"{current}>{label}</a>')
    menu = '' if home else f'<button class="menu-button" id="menu-open" type="button" aria-label="Open documentation menu" aria-controls="docs-sidebar" aria-expanded="false">{icon("menu")}</button>'
    return f'''<header class="site-header"><div class="header-inner">
{menu}<a class="brand" href="/">{brand()}</a>
<nav class="primary-nav" aria-label="Primary">{''.join(links)}</nav>
<div class="header-actions"><button class="search-trigger" id="search-open" type="button" aria-label="Search documentation" aria-haspopup="dialog">{icon('search')}<span>Search</span><kbd>⌘ K</kbd></button>{theme_switcher()}
<a class="icon-button header-github" href="https://github.com/Eskyee/bitcoin-pqc-lab" target="_blank" rel="noreferrer" aria-label="GitHub repository">{icon('github')}</a></div>
</div></header>'''


def search_dialog():
    return f'''<dialog class="search-dialog" id="search-dialog" aria-labelledby="search-title">
<h2 class="sr-only" id="search-title">Search documentation</h2>
<form id="search-form" role="search" action="/index-page.html" method="get"><div class="search-input-row">{icon('search')}<label class="sr-only" for="search-input">Search documentation</label><input id="search-input" name="q" type="search" placeholder="Search research, standards, migration…" autocomplete="off" role="combobox" aria-controls="search-results" aria-autocomplete="list" aria-expanded="true"/><button id="search-close" type="button" aria-label="Close search">Esc</button></div>
<div class="search-results" id="search-results" role="listbox" aria-label="Search results" aria-live="polite"><p class="search-hint">Search across the complete research library.</p></div>
<div class="search-footer"><span>↑↓ Navigate</span><span>↵ Open</span><span>esc Close</span></div></form></dialog>'''


def site_footer():
    return f'''<footer class="site-footer"><div class="footer-inner"><div><div class="footer-brand">{brand()}</div><p>Independent research. Verify before trusting.</p></div><nav class="footer-links" aria-label="Footer"><a href="/docs/sources.html">Sources</a><a href="/CONTRIBUTING.html">Contribute</a><a href="/resources/index.html">Library</a><a href="https://github.com/Eskyee/bitcoin-pqc-lab">GitHub</a><a href="https://eskystudio.space">Esky Studio</a></nav></div></footer>'''


def home_hero():
    return f'''<section class="hero"><div class="hero-content"><div class="badge"><span class="status-dot"></span>Independent open research</div>
<h1>Quantum computers could pick some of Bitcoin’s locks.</h1>
<p class="hero-description">We measured the fixes. Every number reproducible. No panic, no dates—just evidence you can check.</p>
<div class="hero-actions"><a class="button button-primary" href="/TOUR.html">Start the 60-second tour {icon('arrow-right')}</a><a class="button button-secondary" href="https://github.com/Eskyee/bitcoin-pqc-lab">View on GitHub {icon('arrow-up-right')}</a></div>
<div class="hero-meta"><span>{icon('check')} Primary sources</span><span>{icon('check')} Reproducible measurements</span><span>{icon('check')} Open review</span></div></div></section>'''



def home_node_stats():
    return '''<section class="home-section" aria-labelledby="node-title"><div class="section-heading"><h2 id="node-title">Verify it yourself.</h2><p>Live numbers from an Esky Studio Bitcoin node — pruned testnet4, self-verified, no explorer trusted. Public values only; no wallet data ever leaves the machine hosting it.</p></div><div class="research-grid"><div class="research-card"><span class="card-icon">\u26cf</span><h3>Chain height</h3><p id="node-height" style="font-size:28px;font-weight:600;letter-spacing:-1px;color:var(--text)">—</p><p>testnet4 blocks, headers fully verified</p></div><div class="research-card"><span class="card-icon">\u25ce</span><h3>Peers &amp; mempool</h3><p id="node-peers" style="font-size:28px;font-weight:600;letter-spacing:-1px;color:var(--text)">—</p><p><span id="node-mempool">—</span> pending transactions</p></div><div class="research-card"><span class="card-icon">\u2696</span><h3>1-hour fee</h3><p id="node-fee" style="font-size:28px;font-weight:600;letter-spacing:-1px;color:var(--text)">—</p><p>sat/vB from the node&rsquo;s own estimator</p></div></div><p style="color:var(--text-muted);font-size:13px;margin-top:var(--space-4)">Snapshot <span id="node-when">—</span> · <a href="https://github.com/Eskyee/bitcoin-pqc-lab/tree/main/esky-node">Run your own node</a></p><script>(function(){function f(u,id,fn){fetch(u).then(function(r){return r.json()}).then(fn).catch(function(){})}f("/node-stats.json",0,function(s){var h=document.getElementById("node-height");if(h){h.textContent=s.height.toLocaleString()+""}var p=document.getElementById("node-peers");if(p){p.textContent=s.peers+" peers"}var m=document.getElementById("node-mempool");if(m){m.textContent=s.mempoolTx.toLocaleString()}var w=document.getElementById("node-when");if(w){w.textContent=new Date(s.generatedAt).toLocaleString()}});f("/node-fees.json",0,function(f){var e=document.getElementById("node-fee");if(e){e.textContent=f.six_block==null?"n/a":f.six_block+" sat/vB"}})})();</script></section>'''

def home_features():
    cards = [
        ('shield', 'Understand the threat', 'Learn which Bitcoin public keys are exposed, which remain hidden, and where the real risk begins.', '/docs/threat-model.html', 'Explore the threat model'),
        ('flask', 'Inspect the standards', 'Compare NIST-standard signature schemes with verified sizes, benchmarks, and primary sources.', '/docs/standards.html', 'Review the standards'),
        ('book', 'Evaluate migration', 'Understand the trade-offs: block space, fees, activation risk, and coins that cannot move themselves.', '/docs/decision-paper.html', 'Read the decision paper'),
    ]
    content = ''.join(f'<a class="research-card" href="{href}"><span class="card-icon">{icon(glyph)}</span><h3>{title}</h3><p>{copy}</p><span class="card-link">{label} {icon("arrow-right")}</span></a>' for glyph, title, copy, href, label in cards)
    return f'<section class="home-section" aria-labelledby="research-title"><div class="section-heading"><h2 id="research-title">Follow the evidence.</h2><p>Start with the threat, inspect the measurements, then evaluate the migration paths.</p></div><div class="research-grid">{content}</div><div class="home-chill-link"><span>Prefer long-form interviews and explainers?</span><a href="/resources/chill.html">Open the chill-out room</a></div></section>'


def page(title, route, body_html, home=False):
    section = next((sec for sec, items in NAV if any(href == route for _label, href in items)), 'Research')
    breadcrumb = f'<nav class="doc-breadcrumb" aria-label="Breadcrumb"><a href="/">Lab</a>{icon("chevron-right")}<span>{html.escape(section)}</span></nav>'
    if home:
        main = f'<main id="main" class="home-main">{home_hero()}{home_features()}{home_node_stats()}{home_key_lab()}<section class="home-tour"><div class="home-tour-inner"><h2 class="home-tour-title">The 60-second tour</h2><article class="prose">{body_html}{youtube_facades(route)}</article></div></section></main>'
    else:
        main = f'''<div class="docs-shell"><aside class="sidebar" id="docs-sidebar" aria-label="Documentation"><div class="sidebar-inner"><div class="sidebar-header"><strong>Documentation</strong><button class="icon-button" id="menu-close" type="button" aria-label="Close documentation menu">{icon('close')}</button></div><nav>{sidebar(route)}</nav></div></aside>
<button class="sidebar-backdrop" type="button" aria-label="Close documentation menu" tabindex="-1"></button>
<main id="main" class="doc-main"><article class="doc-article prose">{breadcrumb}{body_html}{youtube_facades(route)}{prevnext(route)}<p class="doc-disclaimer">Research only—not financial advice. Nothing here is production-ready. Every number traces to <a href="/docs/sources.html">sources</a>.</p></article></main>{toc(body_html)}</div>'''
    key_engine = '<script src="/key-engine.js" defer></script>' if home or route == 'docs/key-lab.html' else ''
    return f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"/>
<meta name="viewport" content="width=device-width, initial-scale=1.0"/>
<meta name="theme-color" id="theme-color" content="#ffffff"/>
<script>(function () {{
  var preference = 'system';
  try {{ var saved = localStorage.getItem('pqc-theme'); if (['system', 'light', 'dark'].includes(saved)) preference = saved; }} catch (e) {{}}
  var dark = preference === 'dark' || (preference === 'system' && window.matchMedia('(prefers-color-scheme: dark)').matches);
  document.documentElement.dataset.themePreference = preference;
  document.documentElement.dataset.theme = dark ? 'dark' : 'light';
  document.getElementById('theme-color').content = dark ? '#0a0a0a' : '#ffffff';
}})();</script>
<meta name="description" content="bitcoin-pqc-lab — measured research on Bitcoin and post-quantum cryptography. Verify before trusting."/>
<title>{html.escape(title)} · bitcoin-pqc-lab</title>
<link rel="icon" href="data:image/svg+xml,<svg xmlns=%22http://www.w3.org/2000/svg%22 viewBox=%220 0 100 100%22><rect width=%22100%22 height=%22100%22 rx=%2220%22 fill=%22%23171717%22/><text x=%2250%22 y=%2268%22 font-size=%2262%22 text-anchor=%22middle%22 fill=%22%23ffffff%22 font-family=%22sans-serif%22>B</text></svg>"/>
<link rel="preload" href="/fonts/geist-latin.woff2" as="font" type="font/woff2" crossorigin/>
<link rel="preload" href="/fonts/geist-mono-latin.woff2" as="font" type="font/woff2" crossorigin/>
<link rel="stylesheet" href="/site.css"/>
{key_engine}<script src="/site.js" defer></script></head><body>
<a class="skip" href="#main">Skip to content</a>{site_header(route, home)}{main}{site_footer()}{search_dialog()}</body></html>'''

def title_of(md):
    for line in md.splitlines():
        if line.startswith('# '):
            return line[2:].strip()
    return 'bitcoin-pqc-lab'

tour_md = (content / 'TOUR.md').read_text()
tour_html = md_to_html(tour_md, content)
home_tour_html = re.sub(r'^<h1[^>]*>.*?</h1>\s*', '', tour_html, count=1)
# Homepage is dist/index.html. content/INDEX.md builds to index-page.html (renamed route)
# because INDEX.html == index.html on case-insensitive APFS. See loop below.
homepage_html = page('60-second tour', 'TOUR.html', home_tour_html, home=True)
(out / 'index.html').write_text(homepage_html)
(out / 'TOUR.html').write_text(page('60-second tour', 'TOUR.html', tour_html))
(out / 'docs').mkdir(parents=True, exist_ok=True)
(out / 'docs' / 'key-lab.html').write_text(page('Inside a Bitcoin key', 'docs/key-lab.html', deep_dive_body()))
(out / 'resources').mkdir(parents=True, exist_ok=True)
(out / 'resources' / 'index.html').write_text(page('Bitcoin research library', 'resources/index.html', library_body()))
(out / 'resources' / 'security.html').write_text(page('Custody is a system, not a product', 'resources/security.html', security_body()))
(out / 'resources' / 'protocol.html').write_text(page('Verify the protocol yourself', 'resources/protocol.html', protocol_body()))
(out / 'resources' / 'quantum.html').write_text(page('Quantum research, without the countdown', 'resources/quantum.html', quantum_body()))
(out / 'resources' / 'chill.html').write_text(page('The chill-out room', 'resources/chill.html', chill_body()))
(out / 'resources' / 'vitalik-quantum-privacy.html').write_text(page('Vitalik on quantum, privacy, and real upgrades', 'resources/vitalik-quantum-privacy.html', episode_brief_body()))
(out / 'resources' / 'attack-claims.html').write_text(page('How to evaluate an attack claim', 'resources/attack-claims.html', claims_body()))

count = 0
for mdp in sorted(content.rglob('*.md')):
    rel = mdp.relative_to(content)
    if rel.as_posix() == 'TOUR.md':
        continue
    route = rel.with_suffix('.html').as_posix()
    if rel.as_posix() == 'INDEX.md':
        route = 'index-page.html'  # avoid index.html clash on case-insensitive FS
    dest = out / route
    dest.parent.mkdir(parents=True, exist_ok=True)
    md = mdp.read_text()
    dest.write_text(page(title_of(md), route, md_to_html(md, rel.parent)))
    count += 1

# ship the inventory script itself (INDEX links it)
_inv_py = content / 'research' / 'inventory.py'
if _inv_py.exists():
    (out / 'research').mkdir(parents=True, exist_ok=True)
    (out / 'research' / 'inventory.py').write_bytes(_inv_py.read_bytes())

for a in (content / 'assets').glob('*.svg'):
    dest = out / 'assets' / a.name
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_bytes(a.read_bytes())

# versioned site assets: Vercel design tokens, interactions, and self-hosted Geist fonts
for asset in (site / 'static').rglob('*'):
    if asset.is_file():
        rel = asset.relative_to(site / 'static')
        dest = out / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(asset, dest)


# search index -> dist (client-side search dialog on every page)
import json as _json
_sidx=[]
for _mdp in sorted(content.rglob('*.md')):
    _rel=_mdp.relative_to(content).as_posix()
    _route='index-page.html' if _rel=='INDEX.md' else _rel[:-3]+'.html'
    _text=_mdp.read_text(errors='ignore')
    _title=_text.splitlines()[0].lstrip('# ').strip() if _text.splitlines() else _rel
    _plain=re.sub(r'[^a-z0-9 ]',' ', _text.lower())
    _words=[w for w in _plain.split() if len(w)>2]
    _sidx.append({'t':_title,'u':'/'+_route,'w':' '.join(sorted(set(_words)))})
_sidx.append({'t':'Inside a Bitcoin key: secp256k1 & SHA-256','u':'/docs/key-lab.html','w':SEARCH_TEXT})
_sidx.extend([
    {'t':'Bitcoin research library','u':'/resources/index.html','w':'bitcoin research library curated lopp resources security protocol nodes quantum governance privacy learning developer guides'},
    {'t':'Custody is a system, not a product','u':'/resources/security.html','w':'bitcoin security private keys self custody backup recovery wallet hardware multisig glacier smartcas bitcoin security management seed phrase physical threat model'},
    {'t':'Verify the protocol yourself','u':'/resources/protocol.html','w':'bitcoin protocol full node core verification developer bips optech review course privacy learning command line'},
    {'t':'Quantum research, without the countdown','u':'/resources/quantum.html','w':'bitcoin quantum post quantum research bip 360 bip 361 p2mr migration chaincode optech exposure tracker shor governance activation'},
    {'t':'The chill-out room','u':'/resources/chill.html','w':'videos podcasts media bitcoin takeover quantum privacy custody trezor multisig governance nist post quantum cryptography interviews transcripts'},
    {'t':'Vitalik on quantum, privacy, and real upgrades','u':'/resources/vitalik-quantum-privacy.html','w':'vitalik buterin vlad costea podcast quantum privacy transcript summary ai lattice classical curve migration ethereum signatures stark aggregation'},
    {'t':'How to evaluate an attack claim','u':'/resources/attack-claims.html','w':'hashsmash collision reduced rounds sha256 review AI proof verification security target memory cost success probability claim'},
])
(out/'search-index.json').write_text(_json.dumps(_sidx))
# favicon.ico (PNG-in-ICO) so /favicon.ico stops 404ing
import struct as _st
_png = bytes.fromhex('89504e470d0a1a0a0000000d49484452000000100000001008060000001ff3b61d0000000a49444154789c63606060c0c0000000000040001a1a0a2e0000000049454e44ae426082')
(out/'favicon.ico').write_bytes(_st.pack('<HHH',0,1,1)+_st.pack('<BBBBHHII',16,16,0,0,1,32,len(_png),22)+_png)

print('pages built:', count + 10, 'search entries:', len(_sidx))
