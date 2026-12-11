# bitcoin-pqc-lab-site

Live site for [bitcoin-pqc-lab](https://github.com/Eskyee/bitcoin-pqc-lab) — a system-aware light/dark Vercel design system (Geist, restrained borders, responsive documentation), built from the research repo's markdown. Live at **https://bitcoin-pqc-lab-site.vercel.app**

Design history: the first version was a Rust/Wasm Ratzilla terminal (`src/main.rs`, kept for reference). Esky rejected the terminal; the live site is the static docs build in `build.py`. Do not redeploy the terminal.

## How it stays in sync (always)

```sh
./sync.sh     # copy repo *.md + docs/*.md + research/*.md + assets/*.svg -> content/
python3 build.py
```

The generated site needs no Node.js or third-party runtime. Only rebuild the vendored educational key engine after changing its source:

```sh
npm ci
npm run test:lab
```

`deploy.sh` does the whole loop incl. verification: sync → build → homepage/index-page title guards → Vercel prebuilt deploy → live route checks (`SYNC OK`).

> Why prebuilt? Remote Vercel builds of this Rust/Wasm project fail in their builder (rustup/binstall exits 127/1). Local `trunk build` + `vercel deploy --prebuilt` is the proven path. The live site itself is static HTML — no Rust needed at runtime.

Known trap: `INDEX.html` vs `index.html` are the same file on case-insensitive APFS. `build.py` routes `INDEX.md` to `index-page.html`; the homepage (`dist/index.html`, hero + tour) is written from TOUR.md. If the homepage title is not “60-second tour”, something overwrote it — rebuild.

## Layout

| Path | What |
| --- | --- |
| `build.py` | Static generator: markdown → styled pages, sidebar nav, clean URLs |
| `lab.py` | Reproducible key-lab content and fixed vectors, using Python stdlib hashes |
| `resources.py` | Curated security, protocol, quantum, governance, and media resources with source labels |
| `episodes.py` | Plain-English interview briefs with source links and transcript/claim caveats |
| `scripts/key-engine.js` | Educational secp256k1 generation, independently traced SHA-256 rounds, HASH160, and Base58Check |
| `static/` | Vercel tokens, shadcn-compatible primitives, theme/search/menu interactions, self-hosted Geist fonts |
| `sync.sh` / `deploy.sh` | Repo→site sync + one-command verified deploy |
| `content/` | Synced copy of the research repo (regenerate with `./sync.sh`; do not edit by hand) |
| `dist/` | Build output (gitignored) |
| `src/main.rs` | The rejected terminal prototype — reference only |
| `vercel.json` | Static output config (`cleanUrls: true`) |

Weekly automation (Thursdays 10:00 Europe/London) runs `./deploy.sh` and verifies the live site matches the repo.

MIT. Built by Esky Studio.
