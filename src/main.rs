use std::{cell::RefCell, io, rc::Rc};

use ratatui::{
    layout::{Constraint, Direction, Layout},
    style::{Color, Modifier, Style},
    text::{Line, Span},
    widgets::{Block, BorderType, Paragraph, Wrap},
    Frame, Terminal,
};

use ratzilla::{
    event::{KeyCode, KeyEvent},
    widgets::Hyperlink,
    DomBackend, WebRenderer,
};

const REPO: &str = "https://github.com/Eskyee/bitcoin-pqc-lab";
const STUDIO: &str = "https://eskystudio.space";

#[derive(Clone, Copy, PartialEq, Eq)]
enum View {
    Tour,
    Threat,
    Keys,
    Standards,
    Fees,
    Bench,
    Curves,
    Paper,
    Progress,
    Help,
}

impl View {
    fn title(self) -> &'static str {
        match self {
            View::Tour => "1 · TOUR — 60 seconds",
            View::Threat => "2 · THREAT — what's exposed",
            View::Keys => "3 · KEYS — v0.1 → today",
            View::Standards => "4 · STANDARDS — the replacements",
            View::Fees => "5 · FEES — big signatures, real cost",
            View::Bench => "6 · BENCH — measured here",
            View::Curves => "7 · CURVES — bk383/bk511, P-521, SHRINCS",
            View::Paper => "8 · PAPER — classical bumps vs quantum",
            View::Progress => "9 · PROGRESS — follow along",
            View::Help => "0 · HELP — keys & links",
        }
    }
    fn from_key(c: char) -> Option<Self> {
        Some(match c {
            '1' => View::Tour,
            '2' => View::Threat,
            '3' => View::Keys,
            '4' => View::Standards,
            '5' => View::Fees,
            '6' => View::Bench,
            '7' => View::Curves,
            '8' => View::Paper,
            '9' => View::Progress,
            '0' => View::Help,
            _ => return None,
        })
    }
    fn lines(self) -> Vec<Line<'static>> {
        let g = Style::default().fg(Color::LightGreen);
        let w = Style::default().fg(Color::White);
        let d = Style::default().fg(Color::DarkGray);
        let y = Style::default().fg(Color::LightYellow);
        let r = Style::default().fg(Color::LightRed);
        let b = Style::default().fg(Color::LightBlue).add_modifier(Modifier::BOLD);
        let hl = |s: &'static str| Line::from(Span::styled(s.to_string(), g));
        let wl = |s: &'static str| Line::from(Span::styled(s.to_string(), w));
        let bl = |s: &'static str| Line::from(Span::styled(s.to_string(), b));
        let yl = |s: &'static str| Line::from(Span::styled(s.to_string(), y));
        let rl = |s: &'static str| Line::from(Span::styled(s.to_string(), r));
        let mut v: Vec<Line<'static>> = vec![Line::from("")];

        match self {
            View::Tour => {
                v.push(bl("Bitcoin's locks are maths. Quantum could pick some."));
                v.push(Line::from(""));
                v.push(hl("THE LOCK — 10s"));
                v.push(wl("ECDSA secp256k1. Private key = secret number."));
                v.push(wl("Public key = maths derived from it. Spend = prove it."));
                v.push(Line::from(""));
                v.push(hl("THE PROBLEM — 15s"));
                v.push(wl("Shor: public key in → private key out (on a CRQC)."));
                v.push(rl("  EXPOSED today: P2PK, reused addrs, unspent P2TR"));
                v.push(wl("  HIDDEN until spend: P2PKH / P2SH / P2WPKH / P2WSH"));
                v.push(wl("  At spend: key flashes in mempool = the race."));
                v.push(Line::from(""));
                v.push(hl("HOW CLOSE? — 10s"));
                v.push(wl("Breaking a 256-bit key: ~1,462–2,334 logical qubits,"));
                v.push(wl("~4×10^7–1.3×10^11 Toffoli (2026 → 2017 estimates)."));
                v.push(wl("Win the race needs MINUTES. Best cases: DAYS."));
                v.push(Line::from(""));
                v.push(hl("THE FIXES — 15s"));
                v.push(wl("ML-DSA 2.4–4.6 KB · Falcon ~0.7 KB · SLH-DSA 8–50 KB"));
                v.push(wl("Envelope: BIP 360 P2MR — no exposed key path."));
                v.push(Line::from(""));
                v.push(hl("THE CATCH — 10s"));
                v.push(wl("20–625 PQC inputs/block vs ~14,500 today."));
                v.push(wl("Lost coins can't move. Decide that on purpose."));
                v.push(Line::from(""));
                v.push(yl("No panic. No dates. Measured. Reproducible."));
                v.push(wl("Full tour: github.com/Eskyee/bitcoin-pqc-lab/blob/main/TOUR.md"));
            }
            View::Threat => {
                v.push(bl("Long exposure vs short exposure (BIP 360)"));
                v.push(Line::from(""));
                v.push(rl("LONG  — key published forever, attacker has unlimited time"));
                v.push(wl("  P2PK · P2MS · reused keys · P2TR (Q published)"));
                v.push(hl("SHORT — key revealed in mempool, ~600s to win race"));
                v.push(wl("  Almost every classical spend. Needs PQ signatures."));
                v.push(Line::from(""));
                v.push(wl("Quantum CANNOT: derive keys from hashes alone (Grover ="));
                v.push(wl("quadratic only), rewrite history, inflate supply."));
                v.push(Line::from(""));
                v.push(yl("Diagram: assets/exposure-map.svg in the repo."));
                v.push(wl("Deep: docs/threat-model.md · docs/address-types.md"));
            }
            View::Keys => {
                v.push(bl("2009 → today: every format, its exposure"));
                v.push(Line::from(""));
                v.push(wl("2009  P2PK      pubkey ALWAYS on-chain    [EXPOSED]"));
                v.push(wl("~2010 P2PKH     HASH160(pubkey)         [hidden→spend]"));
                v.push(wl("2012  P2SH      HASH160(script)         [hidden→spend]"));
                v.push(wl("2017  SegWit    P2WPKH / P2WSH witness  [hidden→spend]"));
                v.push(rl("2021  P2TR      tweaked key Q published [EXPOSED]"));
                v.push(hl("Draft P2MR      Merkle root only        [no key]"));
                v.push(Line::from(""));
                v.push(wl("Pattern: exposure was inherited, one upgrade at a time."));
                v.push(wl("Deep: docs/bitcoin-key-history.md"));
            }
            View::Standards => {
                v.push(bl("NIST replacements — verified sizes (FIPS 204/205)"));
                v.push(Line::from(""));
                v.push(wl("ML-DSA-44   pk 1,312 B · sig 2,420 B · cat 2"));
                v.push(wl("ML-DSA-65   pk 1,952 B · sig 3,309 B · cat 3"));
                v.push(wl("ML-DSA-87   pk 2,592 B · sig 4,627 B · cat 5"));
                v.push(wl("SLH-DSA-128s pk 32 B · sig 7,856 B · cat 1"));
                v.push(wl("SLH-DSA-256s pk 64 B · sig 29,792 B · cat 5"));
                v.push(wl("Falcon-512  pk 897 B · sig ~666 B nom. (DRAFT)"));
                v.push(wl("Schnorr today: pk 32 B · sig 64 B"));
                v.push(Line::from(""));
                v.push(yl("All reproduced in code here — issue #6, all MATCH."));
                v.push(wl("Deep: docs/standards.md · research/size-reproduction.md"));
            }
            View::Fees => {
                v.push(bl("What big signatures do to fees & blocks"));
                v.push(Line::from(""));
                v.push(wl("Today: ~14,500 P2WPKH inputs per full block."));
                v.push(wl("Falcon-512:   ~625 inputs/block  (~23× fewer)"));
                v.push(wl("ML-DSA-44:    ~265            (~55×)"));
                v.push(wl("ML-DSA-65:    ~190            (~76×)"));
                v.push(wl("SLH-DSA-128s: ~127            (~114×)"));
                v.push(wl("SLH-DSA-256f:  ~20            (~725×)"));
                v.push(Line::from(""));
                v.push(wl("Assumes witness-v2 P2MR-style inputs, 4M WU blocks."));
                v.push(rl("Small holders priced out first. Plan for it."));
                v.push(wl("Deep: docs/fee-economics.md"));
            }
            View::Bench => {
                v.push(bl("Measured on Apple M4 (issue #5) — median"));
                v.push(Line::from(""));
                v.push(wl("ML-DSA-44   sign 0.111ms · verify 0.031ms"));
                v.push(wl("ML-DSA-65   sign 0.170ms · verify 0.044ms"));
                v.push(wl("SLH-128s    sign ~278ms  · verify ~0.28ms"));
                v.push(wl("SLH-128f    sign ~14ms   · verify ~0.86ms"));
                v.push(wl("Falcon-512  sign ~2.3ms  · verify ~0.012ms"));
                v.push(wl("ECDSA base  sign 0.142ms · verify 0.130ms"));
                v.push(Line::from(""));
                v.push(hl("Verify is never the bottleneck. BYTES are."));
                v.push(wl("Deep: research/benchmarks.md (mixed harnesses — read caveats)"));
            }
            View::Curves => {
                v.push(bl("Bigger curves ≠ quantum-proof. Read this first."));
                v.push(Line::from(""));
                v.push(yl("CLASSICAL threat  → bigger curve helps (more rho)"));
                v.push(rl("QUANTUM threat    → Shor still wins, just needs more qubits"));
                v.push(Line::from(""));
                v.push(wl("bk383: 383-bit Koblitz-style, 48B keys, 96B sigs, rho ~2^190.5"));
                v.push(wl("bk511: 511-bit, 64B keys, 128B sigs, rho ~2^254.5"));
                v.push(wl("  Parity bit in spare top bit — full point, same bytes."));
                v.push(wl("  Lab check: params re-verified (primality, n·G=inf) ✓"));
                v.push(wl("  Lab bench (M4): bk383 2.59× under weight ✓"));
                v.push(rl("  bk511 asm 4.39× — OVER 195 ceiling here ✗ conditional!"));
                v.push(Line::from(""));
                v.push(wl("P-521: bigger, no GLV, 66B encodings. '~75%' claim UNVERIFIED."));
                v.push(wl("SHRINCS: hash-only PQ sigs 548B–5.8KB (stateful+fallback)."));
                v.push(wl("Tripwire: opt-in expectation, NOT a security mechanism."));
                v.push(wl("BN254 post: k=12→3,048-bit ✓ arithmetic; $/power UNVERIFIED;"));
                v.push(rl("  classical NFS ≠ quantum. Never conflate them."));
                v.push(wl("Deep: docs/bk-curves-and-classical-break-claims.md"));
            }
            View::Paper => {
                v.push(bl("Paper: classical bumps vs quantum claims"));
                v.push(wl("Full text in repo: docs/bk-curves-and-classical-break-claims.md"));
                v.push(Line::from(""));
                v.push(wl("VERIFIED: bk params (lab-rechecked), SHRINCS spec v0.2.0,"));
                v.push(wl("Tripwire draft (opt-in), Delving 3338 (186 posts)."));
                v.push(wl("CONDITIONAL: bk511 validation budget (assembly + CPU)."));
                v.push(rl("UNVERIFIED: P-521 ~75% · BN254 $/GW figures ·"));
                v.push(rl("  Lightning 'first PQ tx' screenshot · Vitalik-Bitcoin claim."));
                v.push(wl("CLAIMED, UNDEMONSTRATED: classical secp256k1 break."));
                v.push(Line::from(""));
                v.push(yl("Every premise built on the break = conditional insurance."));
            }
            View::Progress => {
                v.push(bl("Follow along — newest first"));
                v.push(Line::from(""));
                v.push(wl("2026-12-11  Paper: classical bumps vs quantum (bk/SHRINCS/Tripwire/BN254 tested)"));
                v.push(wl("2026-12-10  Tour + framing pack · FAQ/KEM/SQIsign/diagrams"));
                v=user_lines_progress(v);
                v.push(Line::from(""));
                v.push(wl("Full log: PROGRESS.md in repo · Weekly post every Thursday."));
            }
            View::Help => {
                v.push(bl("Keys"));
                v.push(wl("  1–9,0 .... jump to sections (buttons above work too)"));
                v.push(wl("  ↑ / ↓ ..... scroll        PgUp/PgDn . page"));
                v.push(wl("  Home/End .. top / bottom  h ........ home"));
                v.push(wl("  ? ......... this help     q / Esc ... back to Tour"));
                v.push(Line::from(""));
                v.push(bl("Links (real <a> links — click/tap or tab to them)"));
                v.push(hl("Verify before trusting. No slop. Full receipts in repo."));
            }
        }
        let _ = d;
        v
    }
}

fn user_lines_progress(mut v: Vec<Line<'static>>) -> Vec<Line<'static>> {
    let w = Style::default().fg(Color::White);
    let d = Style::default().fg(Color::DarkGray);
    for s in [
        "2026-12-10  Index + fee economics + other candidates",
        "2026-12-10  Deep dives: NIST contest · schemes · Taproot/P2MR",
        "2026-12-10  IR 8547 verified · 2026 ECDLP update in race table",
        "2026-12-10  M2: benchmarks · race maths · inventory script · decision paper",
        "2026-12-10  Sizes reproduced in code · junk package removed",
        "2026-12-10  M1 baseline: FIPS verified · Taproot resolved",
        "2026-12-10  Repo created (public, MIT)",
    ] {
        v.push(Line::from(Span::styled(s.to_string(), w)));
    }
    let _ = d;
    v
}

#[derive(Default)]
struct App {
    view: RefCell<View>,
    scroll: RefCell<u16>,
}

impl Default for View {
    fn default() -> Self { View::Tour }
}

impl App {
    fn set_view(&self, v: View) {
        *self.view.borrow_mut() = v;
        *self.scroll.borrow_mut() = 0;
    }
    fn handle_events(&self, key: KeyEvent) {
        match key.code {
            KeyCode::Char(c) => {
                if let Some(v) = View::from_key(c) {
                    self.set_view(v);
                } else if c == '?' {
                    self.set_view(View::Help);
                } else if c == 'h' || c == 'H' {
                    self.set_view(View::Tour);
                } else if c == 'q' || c == 'Q' {
                    self.set_view(View::Tour);
                } else if c == 'j' {
                    *self.scroll.borrow_mut() = self.scroll.borrow().saturating_add(1);
                } else if c == 'k' {
                    *self.scroll.borrow_mut() = self.scroll.borrow().saturating_sub(1);
                }
            }
            KeyCode::Down => *self.scroll.borrow_mut() = self.scroll.borrow().saturating_add(1),
            KeyCode::Up => *self.scroll.borrow_mut() = self.scroll.borrow().saturating_sub(1),
            KeyCode::PageDown => *self.scroll.borrow_mut() = self.scroll.borrow().saturating_add(5),
            KeyCode::PageUp => *self.scroll.borrow_mut() = self.scroll.borrow().saturating_sub(5),
            KeyCode::Home => *self.scroll.borrow_mut() = 0,
            KeyCode::End => *self.scroll.borrow_mut() = u16::MAX / 2,
            KeyCode::Esc => self.set_view(View::Tour),
            KeyCode::Left => self.set_view(View::Tour),
            KeyCode::Right => self.set_view(View::Tour),
            _ => {}
        }
    }
    fn render(&self, frame: &mut Frame) {
        let view = *self.view.borrow();
        let scroll = *self.scroll.borrow();
        let area = frame.area();
        let chunks = Layout::default()
            .direction(Direction::Vertical)
            .constraints([Constraint::Length(3), Constraint::Min(10), Constraint::Length(3)])
            .split(area);

        let header = Block::bordered()
            .title(" bitcoin-pqc-lab // terminal ")
            .border_type(BorderType::Plain)
            .style(Style::default().fg(Color::White).bg(Color::Black));
        let hp = Paragraph::new("BLACK TERMINAL · ALL DATA INSIDE · verify-before-trusting · no slop")
            .block(header)
            .style(Style::default().fg(Color::LightGreen).bg(Color::Black));
        frame.render_widget(hp, chunks[0]);

        let block = Block::bordered()
            .title(format!(" {} ", view.title()))
            .border_type(BorderType::Rounded)
            .style(Style::default().fg(Color::White).bg(Color::Black));
        let mut lines = view.lines();
        // Footer links inside the scrollable pane (real anchors via Hyperlink widget rows are separate; keep text links here too)
        lines.push(Line::from(""));
        lines.push(Line::from(Span::styled("Repo: ".to_string(), Style::default().fg(Color::DarkGray))));
        let para = Paragraph::new(lines)
            .block(block)
            .wrap(Wrap { trim: false })
            .scroll((scroll, 0))
            .style(Style::default().fg(Color::White).bg(Color::Black));
        frame.render_widget(para, chunks[1]);

        // Footer with real hyperlink widgets (rendered as <a> by DomBackend)
        let footer_block = Block::bordered()
            .title(" links ")
            .border_type(BorderType::Plain)
            .style(Style::default().fg(Color::White).bg(Color::Black));
        let fl = Layout::default()
            .direction(Direction::Horizontal)
            .constraints([Constraint::Percentage(34), Constraint::Percentage(33), Constraint::Percentage(33)])
            .split(chunks[2]);
        frame.render_widget(
            Paragraph::new("keys 1-9,0 · ↑↓ scroll · ? help").block(footer_block.clone()),
            fl[0],
        );
        // Hyperlink widgets occupy full footer cells; text is the URL itself (backend uses cell text as href)
        frame.render_widget(Hyperlink::new(REPO), fl[1]);
        frame.render_widget(Hyperlink::new("Esky Studio ↗ eskystudio.space"), fl[2]);
        let _ = STUDIO;
    }
}

fn main() -> io::Result<()> {
    let backend = DomBackend::new()?;
    let terminal = Terminal::new(backend)?;
    let state = Rc::new(App::default());
    let es = Rc::clone(&state);
    terminal.on_key_event(move |k| es.handle_events(k));
    let rs = Rc::clone(&state);
    terminal.draw_web(move |frame| rs.render(frame));
    Ok(())
}
