#!/usr/bin/env python3
"""Build the bitcoin-pqc-lab docs site (option A: clean black docs, sidebar + reading column).
Reads synced content/ (run sync.sh first), writes dist/*.html + assets. Homepage = hero + TOUR.
INDEX.md builds to /INDEX (clean URL), never overwrites the homepage."""
from pathlib import Path
import re, html, shutil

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
    ("Threat & keys", [("Threat model", "docs/threat-model.html"), ("Address types", "docs/address-types.html"), ("Key history", "docs/bitcoin-key-history.html"), ("Satoshi vision", "docs/satoshi-vision.html")]),
    ("Standards & costs", [("Standards", "docs/standards.html"), ("Fee economics", "docs/fee-economics.html"), ("Benchmarks", "research/benchmarks.html"), ("Size reproduction", "research/size-reproduction.html")]),
    ("Deep dives", [("Schemes", "docs/schemes-deep-dive.html"), ("NIST competition", "docs/nist-competition.html"), ("Taproot vs P2MR", "docs/taproot-p2mr-deep-dive.html"), ("Signatures vs KEM", "docs/signatures-vs-kem.html"), ("Rewrite or patch?", "docs/rewrite-or-patch.html"), ("Boards & creators", "docs/boards-and-creators.html"), ("Curves & weaknesses", "docs/curves-and-weaknesses.html"), ("bk curves paper", "docs/bk-curves-and-classical-break-claims.html"), ("Other candidates", "docs/other-candidates.html")]),
    ("Migration", [("Migration options", "docs/migration-options.html"), ("Decision paper", "docs/decision-paper.html"), ("Open questions", "docs/open-questions.html")]),
    ("Research notes", [("Mempool race", "research/mempool-race.html"), ("Inventory method", "research/inventory-method.html"), ("P2MR prototype", "research/p2mr-mldsa-prototype.html"), ("PQB survey", "research/pqb-fireblocks.html"), ("Community discussion", "research/community-discussion.html")]),
    ("Reference", [("Sources", "docs/sources.html"), ("History & references", "docs/history-and-references.html"), ("AI invitation", "docs/ai-invitation.html"), ("Contributing", "CONTRIBUTING.html")]),
]

def sidebar(active):
    out = []
    for sec, items in NAV:
        out.append(f'<div class="navsec">{html.escape(sec)}</div>')
        for label, href in items:
            cls = ' class="active" aria-current="page"' if href == active else ''
            out.append(f'<a href="/{href}"{cls}>{html.escape(label)}</a>')
    return '\n'.join(out)

CSS = '''<style>
:root{color-scheme:dark;--bg:#000;--panel:#0a0a0a;--line:#222;--text:#ededed;--muted:#a1a1a1;--accent:#7ee787;--accent2:#79c0ff}
*{box-sizing:border-box} html{background:#000}
body{margin:0;background:#000;color:var(--text);font-family:ui-sans-system,system-ui,-apple-system,"Segoe UI",Roboto,Helvetica,Arial,sans-serif;line-height:1.65;-webkit-font-smoothing:antialiased}
a{color:var(--accent2)} a:hover{text-decoration:underline} a:focus-visible{outline:2px solid var(--accent);outline-offset:2px}
.skip{position:absolute;left:-9999px}.skip:focus{position:static;display:block;padding:.75rem 1rem;background:#fff;color:#000}
.topbar{position:sticky;top:0;z-index:20;background:rgba(0,0,0,.92);backdrop-filter:blur(8px);border-bottom:1px solid var(--line);display:flex;justify-content:space-between;align-items:center;gap:1rem;padding:.8rem 1.25rem;padding-top:calc(.8rem + env(safe-area-inset-top))}
.brand{font-weight:700;letter-spacing:-.02em;color:#fff;text-decoration:none;font-size:1.05rem}
.brand:hover{text-decoration:none}
.topbar nav{display:flex;gap:.6rem;flex-wrap:wrap}
.topbar nav a{border:1px solid var(--line);border-radius:999px;padding:.4rem .85rem;color:var(--text);text-decoration:none;font-size:.9rem;min-height:40px;display:inline-flex;align-items:center}
.topbar nav a:hover{background:#111}
.layout{display:grid;grid-template-columns:280px minmax(0,1fr);max-width:1280px;margin:0 auto}
aside{border-right:1px solid var(--line);padding:1.5rem 1rem;position:sticky;top:57px;height:calc(100vh - 57px);overflow:auto}
aside .navsec{font-size:.72rem;letter-spacing:.12em;text-transform:uppercase;color:var(--muted);margin:1.1rem .6rem .35rem}
aside a{display:block;padding:.42rem .6rem;border-radius:8px;color:#d4d4d4;text-decoration:none;font-size:.95rem}
aside a:hover{background:#111}
aside a.active{background:#fff;color:#000;font-weight:600}
main{padding:2.2rem 2rem 4rem;min-width:0}
main h1{font-size:clamp(1.9rem,4vw,2.6rem);letter-spacing:-.03em;line-height:1.12;margin:.2rem 0 1rem;text-wrap:balance}
main h2{font-size:1.45rem;letter-spacing:-.02em;margin:2.2rem 0 .7rem;padding-top:1.4rem;border-top:1px solid var(--line);scroll-margin-top:80px}
main h3{font-size:1.12rem;margin:1.6rem 0 .5rem;scroll-margin-top:80px}
main p,main li{color:#d6d6d6;max-width:72ch}
code{font-family:ui-monospace,SFMono-Regular,Menlo,monospace;font-size:.92em;background:#111;border:1px solid #222;border-radius:6px;padding:.1em .35em;color:#e6edf3;overflow-wrap:anywhere}
pre{background:#0a0a0a;border:1px solid var(--line);border-radius:12px;padding:1rem;overflow:auto}
pre code{background:none;border:0;padding:0}
.tablewrap{overflow-x:auto;margin:1rem 0;border:1px solid var(--line);border-radius:12px}
table{border-collapse:collapse;width:100%;font-size:.93rem;font-variant-numeric:tabular-nums}
th,td{padding:.6rem .8rem;border-bottom:1px solid var(--line);text-align:left;vertical-align:top}
th{background:#0d0d0d;color:#fff}
hr{border:0;border-top:1px solid var(--line);margin:2rem 0}
img{border-radius:12px;border:1px solid var(--line);background:#000}
footer{border-top:1px solid var(--line);color:var(--muted);padding:1.5rem 1.25rem;font-size:.9rem;max-width:1280px;margin:0 auto}
.hero{background:radial-gradient(600px 300px at 20% 0%,#14261a 0%,#000 60%);border:1px solid var(--line);border-radius:20px;padding:2rem;margin-bottom:2rem}
.hero .kicker{color:var(--accent);font-size:.8rem;letter-spacing:.14em;text-transform:uppercase;font-weight:700}
.cta{display:inline-flex;margin-top:1rem;background:#fff;color:#000;border-radius:999px;padding:.65rem 1.2rem;font-weight:700;text-decoration:none;min-height:44px;align-items:center}
.cta:hover{background:#e5e5e5;text-decoration:none}
@media (max-width:860px){
.topbar{flex-wrap:wrap;padding:.7rem 1rem;padding-top:calc(.7rem + env(safe-area-inset-top))}
.searchbox{order:3;width:100%}
.searchbox input{flex:1;width:auto;min-width:0}
.layout{grid-template-columns:1fr}
aside{position:static;height:auto;max-height:34vh;border-right:0;border-bottom:1px solid var(--line)}
aside nav{display:flex;flex-wrap:wrap;gap:.15rem .4rem;align-items:baseline}
aside .navsec{width:100%;margin:.7rem .6rem .15rem}
aside a{display:inline-block;padding:.55rem .7rem;min-height:40px}
main{padding:1.4rem 1.1rem 3rem}
main p,main li{max-width:100%}
.hero{padding:1.4rem}
}
html,body{overflow-x:hidden}
main,main *{overflow-wrap:break-word}
.tablewrap{max-width:100%}
.searchbox{display:flex;align-items:center;gap:.5rem}
.searchbox label{font-size:.8rem;color:var(--muted)}
.searchbox input{background:#0a0a0a;border:1px solid var(--line);border-radius:999px;color:#fff;padding:.45rem .8rem;font:inherit;min-height:40px;width:170px}
.searchbox input:focus-visible{outline:2px solid var(--accent);outline-offset:2px}
.prevnext{display:flex;justify-content:space-between;gap:1rem;margin-top:3rem;padding-top:1.2rem;border-top:1px solid var(--line);flex-wrap:wrap}
.prevnext a{border:1px solid var(--line);border-radius:999px;padding:.55rem 1rem;text-decoration:none;color:var(--text);min-height:44px;display:inline-flex;align-items:center}
.prevnext a:hover{background:#111}
img{max-width:100%;height:auto}
@media (prefers-reduced-motion: reduce){*{transition:none!important;animation:none!important}}

.ytrow{margin:2rem 0}
.ytgrid{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:1rem}
.ytcard{margin:0}
.ytfacade{position:relative;width:100%;padding:0;border:1px solid var(--line);border-radius:14px;overflow:hidden;background:#000;cursor:pointer;min-height:44px}
.ytfacade img{width:100%;height:auto;display:block;aspect-ratio:16/9;object-fit:cover}
.ytplay{position:absolute;inset:0;display:flex;align-items:center;justify-content:center;font-size:3rem;color:#fff;text-shadow:0 2px 12px #000}
.ytfacade:focus-visible{outline:2px solid var(--accent);outline-offset:2px}
.ytlabel{position:absolute;left:0;right:0;bottom:0;padding:.6rem .8rem;background:linear-gradient(transparent,rgba(0,0,0,.85));color:#fff;font-weight:700;text-align:left}
.ytcard iframe{width:100%;aspect-ratio:16/9;border:1px solid var(--line);border-radius:14px;background:#000}
.ytcard figcaption{margin-top:.4rem;font-size:.9rem}
</style>'''

READING_ORDER = ['TOUR.html','README.html','docs/threat-model.html','docs/address-types.html','docs/bitcoin-key-history.html','docs/standards.html','docs/fee-economics.html','research/benchmarks.html','docs/nist-competition.html','docs/history-and-references.html','docs/taproot-p2mr-deep-dive.html','docs/migration-options.html','docs/decision-paper.html','docs/rewrite-or-patch.html','docs/satoshi-vision.html','docs/bk-curves-and-classical-break-claims.html','docs/schemes-deep-dive.html','docs/curves-and-weaknesses.html','docs/other-candidates.html','docs/signatures-vs-kem.html','docs/boards-and-creators.html','docs/sources.html','docs/open-questions.html']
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
            + '<span class="ytplay" aria-hidden="true">&#9654;</span><span class="ytlabel">'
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
    parts.append(f'<a href="/{prev}">← {html.escape(LABELS.get(prev, prev.replace(".html","")))}</a>' if prev else '<span></span>')
    parts.append(f'<a href="/{nxt}">Next: {html.escape(LABELS.get(nxt, nxt.replace(".html","")))} →</a>' if nxt else '<span></span>')
    parts.append('</nav>')
    return ''.join(parts)


SEARCH_JS = """<script>
fetch('/search-index.json').then(r=>r.json()).then(idx=>{
  const q=new URLSearchParams(location.search).get('q')||'';
  const box=document.getElementById('q'); if(box) box.value=q;
  let host=document.getElementById('search-results'); if(!host){host=document.createElement('div');host.id='search-results';host.setAttribute('aria-live','polite');document.querySelector('main').appendChild(host);} if(!q) return;
  const terms=q.toLowerCase().split(/\s+/).filter(Boolean);
  const hits=idx.filter(e=>terms.every(w=>(e.t+' '+e.w).includes(w))).slice(0,20);
  host.innerHTML = hits.length ? '<h2>Results for &ldquo;'+q.replace(/</g,'')+'&rdquo;</h2><ul>'+hits.map(h=>'<li><a href="'+h.u+'">'+h.t+'</a></li>').join('')+'</ul>' : '<p>No results for &ldquo;'+q.replace(/</g,'')+'&rdquo;. Try fewer words.</p>';
}).catch(()=>{});
</script>"""

def page(title, route, body_html, hero=''):
    return f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"/>
<meta name="viewport" content="width=device-width, initial-scale=1.0"/>
<meta name="theme-color" content="#000000"/>
<meta name="description" content="bitcoin-pqc-lab — measured research on Bitcoin and post-quantum cryptography. Verify before trusting."/>
<title>{html.escape(title)} · bitcoin-pqc-lab</title>
<link rel="icon" href="data:image/svg+xml,<svg xmlns=%22http://www.w3.org/2000/svg%22 viewBox=%220 0 100 100%22><rect width=%22100%22 height=%22100%22 fill=%22%23000%22/><text x=%2250%22 y=%2268%22 font-size=%2262%22 text-anchor=%22middle%22 fill=%22%237ee787%22 font-family=%22monospace%22>B</text></svg>" />
<link rel="preconnect" href="https://cdnjs.cloudflare.com" crossorigin/>
<link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/firacode/6.2.0/fira_code.min.css"/>
{CSS}</head><body>
<a class="skip" href="#main">Skip to content</a>
<header class="topbar"><a class="brand" href="/index.html">bitcoin-pqc-lab</a>
<form class="searchbox" role="search" action="/index-page.html" method="get"><label for="q">Search</label><input id="q" name="q" type="search" placeholder="Search docs…" autocomplete="off" /></form><nav aria-label="Primary"><a href="https://github.com/Eskyee/bitcoin-pqc-lab" target="_blank" rel="noreferrer">GitHub repo ↗</a><a href="https://eskystudio.space" target="_blank" rel="noreferrer">Esky Studio ↗</a></nav></header>
<div class="layout"><aside aria-label="Documentation"><nav>{sidebar(route)}</nav></aside>
<main id="main">{hero}{body_html}{youtube_facades(route)}{prevnext(route)}{SEARCH_JS if route=='index-page.html' else ''}
<p style="margin-top:3rem;color:#8b949e;font-size:.9rem">Research only — not financial advice. Nothing here is production-ready. Every number traces to <a href="/docs/sources.html">sources</a>.</p>
</main></div>
<footer>Synced weekly from <a href="https://github.com/Eskyee/bitcoin-pqc-lab">github.com/Eskyee/bitcoin-pqc-lab</a> · MIT · Esky Studio</footer>
<script>
document.querySelectorAll('.ytfacade').forEach(function(b){{
  b.addEventListener('click', function(){{
    var f=document.createElement('iframe');
    f.src='https://www.youtube-nocookie.com/embed/'+b.getAttribute('data-yt')+'?autoplay=1&rel=0';
    f.title=b.getAttribute('aria-label'); f.loading='lazy';
    f.setAttribute('allow','accelerometer; autoplay; encrypted-media; picture-in-picture');
    f.setAttribute('allowfullscreen','');
    b.replaceWith(f);
  }});
}});
</script></body></html>'''

def title_of(md):
    for line in md.splitlines():
        if line.startswith('# '):
            return line[2:].strip()
    return 'bitcoin-pqc-lab'

tour_md = (content / 'TOUR.md').read_text()
hero = ('<section class="hero"><div class="kicker">Bitcoin × Post-Quantum · Measured, not hyped</div>'
        '<h1 style="font-size:clamp(2.2rem,6vw,4rem);margin:.4rem 0">Quantum computers could pick some of Bitcoin’s locks.</h1>'
        '<p style="font-size:1.15rem;max-width:60ch">We measured the fixes. Every number reproducible. No panic, no dates — just evidence you can check.</p>'
        '<a class="cta" href="/TOUR.html">Start the 60-second tour →</a> '
        '<a class="cta" href="https://github.com/Eskyee/bitcoin-pqc-lab" style="background:#000;color:#fff;border:1px solid #333">GitHub repo ↗</a></section>')
# Homepage is dist/index.html. content/INDEX.md builds to index-page.html (renamed route)
# because INDEX.html == index.html on case-insensitive APFS. See loop below.
homepage_html = page('60-second tour', 'TOUR.html', md_to_html(tour_md, content), hero=hero)
(out / 'index.html').write_text(homepage_html)
(out / 'TOUR.html').write_text(page('60-second tour', 'TOUR.html', md_to_html(tour_md, content)))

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


# search index -> dist (client-side search on index-page)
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
(out/'search-index.json').write_text(_json.dumps(_sidx))
# favicon.ico (PNG-in-ICO) so /favicon.ico stops 404ing
import struct as _st
_png = bytes.fromhex('89504e470d0a1a0a0000000d49484452000000100000001008060000001ff3b61d0000000a49444154789c63606060c0c0000000000040001a1a0a2e0000000049454e44ae426082')
(out/'favicon.ico').write_bytes(_st.pack('<HHH',0,1,1)+_st.pack('<BBBBHHII',16,16,0,0,1,32,len(_png),22)+_png)

print('pages built:', count + 2, 'search entries:', len(_sidx))
