"""Curated external-library content discovered through Lopp's open directory.
Descriptors are editorial summaries; no telemetry or third-party content is loaded at runtime."""
from html import escape
from urllib.parse import urlparse

REVIEW_DATE = '2026-12-11'
LOPP_DIRECTORY = 'https://www.lopp.net/bitcoin-information.html'

RESOURCES = [
    # Key security and custody
    ('security', 'Basic facts you need to know', 'https://bitcoin.org/en/you-need-to-know', 'Irreversible payments, key responsibility, volatility, and the practical limits newcomers need to understand.', 'Official guide'),
    ('security', 'Securing your wallet', 'https://bitcoin.org/en/secure-your-wallet', 'Backups, encryption, offline signing, multisig, inheritance planning, and software maintenance.', 'Official guide'),
    ('security', 'Thoughts on secure storage of crypto assets', 'https://blog.lopp.net/thoughts-on-secure-storage-of--bitcoins-and-other-crypto-assets/', 'A threat-model-first examination of custody complexity and real-world failure modes.', 'Analysis'),
    ('security', 'Bitcoin’s security model: a deep dive', 'https://blog.lopp.net/bitcoins-security-model-a-deep-dive/', 'Security assumptions across keys, nodes, mining, and the wider Bitcoin system.', 'Analysis'),
    ('security', 'Smart Custody Book', 'https://github.com/BlockchainCommons/SmartCustodyBook', 'Procedures for designing custody around threats rather than collecting security products.', 'Guide'),
    ('security', 'Casa Wealth Security Protocol', 'https://docs.casa.io/wealth-security-protocol', 'A documented multi-key custody protocol and operational model.', 'Protocol guide'),
    ('security', 'DIY multisig guide', 'https://btcguide.github.io/', 'A guided approach to multi-key custody, configuration, and testing.', 'Guide'),
    ('security', 'Glacier Protocol', 'https://glacierprotocol.org/', 'A highly detailed cold-storage procedure with explicit operational overhead.', 'Guide'),
    ('security', 'Seed Backup Checkup', 'https://knowingbitcoin.com/tools/seed-backup-checkup/', 'Review how a backup was made, tested, and stored without entering the seed words.', 'Interactive guide'),
    ('security', 'Metal Bitcoin storage reviews', 'https://jlopp.github.io/metal-bitcoin-storage-reviews/', 'Physical backup media tested against damage scenarios.', 'Test reports'),
    ('security', 'WalletScrutiny', 'https://walletscrutiny.com/', 'Wallet reproducibility and source-verification reviews.', 'Review project'),
    ('security', 'Cryptocurrency Security Standard', 'https://cryptoconsortium.github.io/CCSS/', 'Security requirements for organizational cryptocurrency key management.', 'Standard'),
    ('security', 'Physical Bitcoin attack records', 'https://github.com/jlopp/physical-bitcoin-attacks/blob/master/README.md', 'Documented physical coercion and attack reports; sensitive operational context.', 'Incident archive'),
    # Protocol, verification, privacy, and development
    ('protocol', 'Running a full node', 'https://bitcoin.org/en/full-node', 'Official Bitcoin Core setup, requirements, costs, warnings, and connection guidance.', 'Official guide'),
    ('protocol', 'Why run a full node?', 'https://blog.lopp.net/securing-your-financial-sovereignty/', 'The relationship between independent verification and financial sovereignty.', 'Analysis'),
    ('protocol', 'Bitcoin Core downloads', 'https://bitcoin.org/en/download', 'Official distribution and release-verification instructions.', 'Official source'),
    ('protocol', 'Bitcoin Developer Guide', 'https://developer.bitcoin.org/', 'Protocol concepts, transactions, contracts, wallets, and implementation guidance.', 'Reference'),
    ('protocol', 'Bitcoin Improvement Proposals', 'https://bips.dev/', 'The readable collection of current and historical Bitcoin proposals.', 'Specification index'),
    ('protocol', 'Bitcoin Optech topics', 'https://bitcoinops.org/en/topics/', 'Technical coverage of protocol primitives, upgrades, wallets, and research.', 'Technical reference'),
    ('protocol', 'Learning Bitcoin from the Command Line', 'https://github.com/BlockchainCommons/Learning-Bitcoin-from-the-Command-Line', 'Hands-on Bitcoin Core exercises rather than abstract protocol summaries.', 'Course'),
    ('protocol', 'Bitcoin Core PR Review Club', 'https://bitcoincore.reviews/', 'Structured reading and discussion of real Bitcoin Core changes.', 'Course'),
    ('protocol', 'The Bitcoin Dev Project', 'https://bitcoindevs.xyz/', 'Paths and material for developers contributing to Bitcoin open-source projects.', 'Developer guide'),
    ('protocol', 'Saving Satoshi', 'https://savingsatoshi.com/', 'A game that teaches technical Bitcoin concepts through exercises.', 'Interactive course'),
    ('protocol', 'Bitcoin Problems', 'https://bitcoinproblems.org/', 'A directory of open technical research questions.', 'Research index'),
    ('protocol', 'Academic Bitcoin research archive', 'https://cdecker.github.io/btcresearch/', 'Collected academic literature on Bitcoin and related systems.', 'Research index'),
    ('protocol', 'Bitcoin privacy guide', 'https://en.bitcoin.it/wiki/Privacy', 'Address reuse, transaction linkage, network metadata, and privacy trade-offs.', 'Reference'),
    ('protocol', 'This Month in Bitcoin Privacy', 'https://enegnei.github.io/This-Month-In-Bitcoin-Privacy/', 'A running review of privacy protocol development and research.', 'Research digest'),
    # Quantum research and tracking
    ('quantum', 'Optech quantum-resistance coverage', 'https://bitcoinops.org/en/topics/quantum-resistance/', 'An explanation of affected primitives plus a chronology of protocol research and discussion.', 'Technical reference'),
    ('quantum', 'BIP 360 · Pay to Merkle Root', 'https://github.com/bitcoin/bips/blob/master/bip-0360.mediawiki', 'Draft output construction that removes the Taproot-style key path.', 'Draft specification'),
    ('quantum', 'BIP 361 · Migration and legacy-signature sunset', 'https://github.com/bitcoin/bips/blob/master/bip-0361.mediawiki', 'Draft staged migration and legacy-signature deprecation proposal; not an activated rule.', 'Draft specification'),
    ('quantum', 'Chaincode post-quantum report', 'https://chaincode.com/bitcoin-post-quantum.pdf', 'Research into quantum threats, protocol considerations, and Bitcoin-specific trade-offs.', 'Research report'),
    ('quantum', 'ECDSA cracking status', 'https://www.ecdsa.fail/', 'Public demonstrations and records relevant to elliptic-curve key recovery.', 'Tracker'),
    ('quantum', 'Bitcoin quantum-readiness report', 'https://github.com/presidiobtc/bitcoin-quantum', 'A broad map of exposure, mitigations, transition scenarios, and migration policy.', 'Research project'),
    ('quantum', 'Roasbeef’s quantum work tracker', 'https://gist.github.com/Roasbeef/563f173fe44e2005e003a082716e586f', 'A developer-maintained collection of quantum-related Bitcoin research and implementations.', 'Tracker'),
    ('quantum', 'Chainquery quantum-exposure dashboard', 'https://chainquery.com/reports/quantum-exposure', 'External exposure estimates; useful as leads until their method is independently reproduced.', 'External dashboard'),
    ('quantum', 'Wicked quantum-exposure dashboard', 'https://wickedsmartbitcoin.com/quantum_exposure', 'Another external view of exposed supply; figures need methodological review before reliance.', 'External dashboard'),
    ('quantum', 'Against quantum recovery of Bitcoin', 'https://blog.lopp.net/against-quantum-recovery-of-bitcoin/', 'Lopp’s analysis and policy argument about recovery of unmigrated coins.', 'Opinion / analysis'),
    ('quantum', 'Nic Carter’s quantum series', 'https://murmurationstwo.substack.com/p/bitcoin-and-the-quantum-problem-part', 'A multi-part analysis of threats, migration incentives, and competing response strategies.', 'Opinion / analysis'),
    ('quantum', 'This lab’s sourced threat model', '/docs/threat-model.html', 'Primary-paper resource estimates and exposure classes, without hardware-timeline guesses.', 'Lab research'),
    ('quantum', 'Migration decision paper', '/docs/decision-paper.html', 'Measured costs, activation risk, recovery policy, and the lost-coin problem.', 'Lab research'),
    # Governance and competing viewpoints
    ('governance', 'Bitcoin’s social contract', 'https://uncommoncore.co/unpacking-bitcoins-social-contract/', 'A framework for discussing the social layer behind protocol rules.', 'Opinion / analysis'),
    ('governance', 'Who controls Bitcoin Core?', 'https://blog.lopp.net/who-controls-bitcoin-core-/', 'An examination of contribution, review, maintainership, nodes, and user choice.', 'Analysis'),
    ('governance', 'Analyzing Bitcoin consensus', 'https://www.lopp.net/pdf/Analyzing_Bitcoin_Consensus.pdf', 'Risks and coordination issues in protocol upgrades.', 'Research paper'),
    ('governance', 'Invalid blocks need not apply', 'https://hackernoon.com/bitcoin-miners-beware-invalid-blocks-need-not-apply-51c293ee278b', 'Why independent validation constrains miner-produced invalid blocks.', 'Analysis'),
]

TRACKS = [('security', 'Key security'), ('protocol', 'Protocol & nodes'), ('quantum', 'Quantum research'), ('governance', 'Governance')]


def resource_items(track=None, interactive=False):
    items = [item for item in RESOURCES if track is None or item[0] == track]
    output = []
    for item_track, title, url, description, kind in items:
        domain = urlparse(url).netloc.replace('www.', '') if url.startswith('http') else 'bitcoin-pqc-lab'
        attrs = ''
        if interactive:
            searchable = escape(' '.join((title, description, kind, domain, item_track)).lower(), quote=True)
            attrs = f' data-resource-track="{item_track}" data-resource-search="{searchable}"'
        target = ' target="_blank" rel="noopener noreferrer"' if url.startswith('http') else ''
        output.append(f'''<article class="resource-item"{attrs}><div><p class="resource-title"><a href="{escape(url, quote=True)}"{target}>{escape(title)}</a></p><p>{escape(description)}</p><div class="resource-meta"><span>{escape(domain)}</span><span>{escape(kind)}</span></div></div></article>''')
    return '<div class="resource-list">' + ''.join(output) + '</div>'


def discovery_note():
    return f'<p class="discovery-note">Discovery source: <a href="{LOPP_DIRECTORY}">Jameson Lopp’s open Bitcoin directory</a>, with selected primary and project sources added by this lab. Selection and editorial framing are ours. Links are not blanket endorsements. Snapshot reviewed {REVIEW_DATE}; external content can change.</p>'


def topic_links():
    return '''<nav class="resource-topic-links" aria-label="Library sections"><a href="/resources/security.html"><span>Security</span><strong>Protect the keys</strong><small>Custody, backups, recovery, and threat models.</small></a><a href="/resources/protocol.html"><span>Protocol</span><strong>Verify the protocol</strong><small>Nodes, implementation, privacy, and development.</small></a><a href="/resources/quantum.html"><span>Quantum</span><strong>Research the migration</strong><small>Specifications, evidence, trackers, and debate.</small></a></nav>'''


def library_body():
    filters = ''.join(f'<button type="button" data-resource-filter="{value}" aria-pressed="{str(value == "all").lower()}">{label}</button>' for value, label in [('all', 'All resources'), *TRACKS])
    return f'''<h1 id="research-library">The Bitcoin workbench</h1>
<p><strong>A small library for doing the work.</strong> Learn the protocol, protect keys, verify claims, and inspect competing post-quantum migration ideas.</p>
<p>This is a curated companion to the lab’s original research, not a replacement for it. Choose a track or search every title, description, source, and resource type.</p>
{topic_links()}
<div class="resource-browser"><div class="resource-tools"><label for="resource-query">Filter this library</label><input id="resource-query" type="search" placeholder="Try “multisig”, “BIP 360”, or “full node”…" autocomplete="off"/><div class="resource-filters" role="group" aria-label="Resource track">{filters}</div><p class="resource-count" data-resource-count aria-live="polite"></p></div>
{resource_items(interactive=True)}
<noscript><p>All resources are visible. JavaScript only adds local filtering.</p></noscript></div>
{discovery_note()}'''


def security_body():
    return f'''<h1 id="custody-system">Custody is a system, not a product</h1>
<p>A hardware device can reduce online-key theft; it cannot fix a lost backup, an untested recovery process, coercive disclosure, or an unnecessarily complex setup. Start with the threats and the people who must operate the system.</p>
<div class="lab-warning"><strong>No seed words here.</strong> This site never needs your recovery phrase, password, descriptor, xpub, or real private key. Test restores using dedicated educational material or a controlled wallet—not funds you cannot replace.</div>
<h2 id="custody-baseline">A practical baseline</h2>
<ul><li><strong>Understand who holds the keys.</strong> A custodial balance has different failure modes from self-custody.</li><li><strong>Back up the whole wallet.</strong> Confirm how your wallet handles deterministic recovery and metadata.</li><li><strong>Test recovery before depending on it.</strong> Use separate locations and durable media as appropriate.</li><li><strong>Keep the process operable.</strong> Redundancy and multisig can remove single failures while adding coordination and recovery complexity.</li><li><strong>Plan for people.</strong> Updates, inheritance, mistakes, physical threats, and loss of access belong in the threat model.</li></ul>
<h2 id="custody-tradeoffs">Choose by failure mode</h2>
<div class="tablewrap"><table><thead><tr><th>Failure mode</th><th>Question to answer</th></tr></thead><tbody><tr><td>Online compromise</td><td>Which devices can sign, and are they isolated?</td></tr><tr><td>Device loss or damage</td><td>Can you perform a complete restore from the documented backup?</td></tr><tr><td>Insider or single-device theft</td><td>Does spending require independent approvals?</td></tr><tr><td>Physical coercion</td><td>What information and authority is exposed under pressure?</td></tr><tr><td>Death or incapacity</td><td>Can the intended people recover access without weakening everyday security?</td></tr></tbody></table></div>
<p>Post-quantum planning does not remove these baseline requirements. A different signature algorithm is still only one part of a custody system.</p>
<h2 id="custody-resources">Reviewed security resources</h2>
{resource_items('security')}
{discovery_note()}'''


def protocol_body():
    return f'''<h1 id="verify-protocol">Verify the protocol yourself</h1>
<p>Self-custody controls keys. A full node independently enforces consensus rules and verifies payments. Running one changes what you need to trust other people about; it does not make an unsafe wallet safe.</p>
<h2 id="protocol-route">A practical research route</h2>
<ol><li>Work through our <a href="/docs/key-lab.html">live key and hash lab</a> to understand bytes, signatures, hashes, and output exposure.</li><li>Use the official full-node guide and release-verification instructions before installing Bitcoin Core.</li><li>Explore raw concepts through command-line exercises or an interactive course.</li><li>Read the BIP, implementation, review discussion, and opposition—not only a social summary.</li><li>When a guide—or your own implementation—makes a claim, reproduce it against a public artifact where possible.</li></ol>
<h2 id="validation-boundaries">Keep the boundaries clear</h2>
<div class="tablewrap"><table><thead><tr><th>Layer</th><th>What it proves</th><th>What it does not prove</th></tr></thead><tbody><tr><td>Key ownership</td><td>The ability to produce authorized signatures</td><td>That a transaction follows every consensus rule</td></tr><tr><td>Full-node verification</td><td>Independent validation of the chain you accept</td><td>That your key backup or wallet process is safe</td></tr><tr><td>BIP text</td><td>A proposed design and rationale</td><td>Consensus adoption or safe production readiness</td></tr><tr><td>Prototype execution</td><td>A construction can run in its stated environment</td><td>Mainnet activation, ecosystem support, or migration success</td></tr></tbody></table></div>
<p>Privacy is part of the same research surface. Address reuse, wallet fingerprints, transport metadata, and public exposure can reveal information even when the cryptography remains sound.</p>
<h2 id="protocol-resources">Protocol, node, privacy, and research resources</h2>
{resource_items('protocol')}
{discovery_note()}'''


def quantum_body():
    return f'''<h1 id="quantum-research-map">Quantum research, without the countdown</h1>
<p>Use primary papers for resource estimates, specifications for proposed rules, validators and reproducible scripts for measurements, and attributed essays for policy preferences. A dashboard or persuasive essay is not automatically evidence.</p>
<h2 id="proposal-boundaries">Current proposal boundaries</h2>
<ul><li><strong>BIP 360 / P2MR</strong> is a draft construction that removes the output key path. It addresses long exposure; it does not by itself provide post-quantum signatures at spend time.</li><li><strong>BIP 361</strong> is a draft migration and legacy-signature sunset proposal. Its phases and policy choices are subjects for review, not scheduled network rules.</li><li><strong>Optech’s topic archive</strong> tracks the active design discussion across signature schemes, output types, Lightning, recovery, and migration.</li></ul>
<p>Our <a href="/docs/threat-model.html">threat model</a> and <a href="/research/mempool-race.html">race analysis</a> derive estimates from named papers. External exposure dashboards and expert essays remain separate evidence classes.</p>
<h2 id="quantum-resources">Specifications, research, and tracking</h2>
{resource_items('quantum')}
<h2 id="social-layer">Consensus and the social layer</h2>
<p>There is no central product team that can declare migration complete. Review the implementation, the social contract, independent node validation, and the cost to coins whose owners cannot or do not migrate.</p>
{resource_items('governance')}
{discovery_note()}'''


MEDIA = [
    ('quantum', 'Vitalik Buterin on Quantum & Privacy', 'uEYoRThBq7k', 'A recent conversation about quantum timelines, privacy systems, and protocol upgrades. Timeline statements are interview claims, not lab forecasts.', 'Bitcoin Takeover · S17 E57', 'https://bitcoin-takeover.com/s17-e57-vitalik-buterin-quantum-privacy/', 'https://bitcoin-takeover.com/transcripts/s17-e57-vitalik-buterin-quantum-privacy/'),
    ('quantum', 'Hunter Beast on BIP 360', 'O6PZ-dquuwE', 'The BIP 360 author discusses output exposure and the proposed P2MR construction. Pair the interview with the current draft, not a headline.', 'Bitcoin Takeover · S16 E35', 'https://bitcoin-takeover.com/s16-e35-hunter-beast-on-bitcoin-s-quantum-resistance-bip-360/', 'https://bitcoin-takeover.com/transcripts/'),
    ('quantum', 'Christopher Smith on Quantus & quantum resistance', '4wKQ_eJJJyk', 'A discussion of exposed keys, mining, lattice signatures, and the distinction between research and deployed migration.', 'Bitcoin Takeover · S16 E48', 'https://bitcoin-takeover.com/s16-e48-christopher-smith-on-quantus-bitcoin-quantum-resistance/', 'https://bitcoin-takeover.com/transcripts/'),
    ('custody', 'Trezor Safe 7 setup & quantum-readiness claims', 'NBi59EP27zY', 'Trezor’s team discusses the Safe 7, TROPIC01, SLIP-39, and what “quantum ready” means. Product claims are not independent lab validation.', 'Bitcoin Takeover · S16 E57', 'https://bitcoin-takeover.com/s16-e57-trezor-safe-7-setup-with-matej-zak-tomas-susanka/', 'https://bitcoin-takeover.com/transcripts/'),
    ('custody', 'Mike Belshe on multisig and self-custody', 'OGuF7NKCs4g', 'BitGo’s 2-of-3 custody design, MPC risks, operational approvals, and why multisig changes but does not eliminate trust assumptions.', 'Bitcoin Takeover · S16 E1', 'https://bitcoin-takeover.com/s16-e1-mike-belshe-on-bitgo-self-custody-the-future-of-bitcoin/', 'https://bitcoin-takeover.com/transcripts/s16-e1-mike-belshe-on-bitgo-self-custody-the-future-of-bitcoin/'),
    ('governance', 'Jameson Lopp on ossification', 'oH4rGA83-e4', 'Protocol change, immutability, ossification, and the social challenge behind deciding what Bitcoin should become.', 'Bitcoin Takeover · S15 E66', 'https://bitcoin-takeover.com/s15-e66-jameson-lopp-saylor-ossification-crypto-anarchism/', 'https://bitcoin-takeover.com/transcripts/'),
    ('standards', 'NIST’s PQC standardization explained', 'E5GrgcyoA3o', 'A standards-process conversation from SandboxAQ. Useful context for understanding the standards—not a Bitcoin migration specification.', 'SandboxAQ', 'https://www.nist.gov/post-quantum-cryptography', ''),
    ('standards', 'Post Quantum Cryptography · Computerphile', '_MoRcYLN-7U', 'A general introduction to post-quantum cryptography and the algorithm families being standardized.', 'Computerphile', 'https://www.nist.gov/post-quantum-cryptography', ''),
]

MEDIA_TRACKS = [('quantum', 'Quantum'), ('custody', 'Keys & custody'), ('governance', 'Governance'), ('standards', 'PQC standards')]


def media_items():
    output = []
    for track, title, video_id, description, source, notes_url, transcript_url in MEDIA:
        search = escape(' '.join((track, title, description, source)).lower(), quote=True)
        transcript = f'<a href="{escape(transcript_url, quote=True)}" target="_blank" rel="noopener noreferrer">Transcript</a>' if transcript_url else ''
        guide = '<a href="/resources/vitalik-quantum-privacy.html">Plain-English guide</a>' if video_id == 'uEYoRThBq7k' else ''
        output.append(f'''<article class="media-card" data-media-track="{track}" data-media-search="{search}"><button type="button" class="media-facade ytfacade" data-yt="{video_id}" aria-label="Play video: {escape(title, quote=True)}"><img src="https://i.ytimg.com/vi/{video_id}/hqdefault.jpg" alt="" loading="lazy" width="480" height="360"/><span class="media-play" aria-hidden="true">Play</span></button><div class="media-copy"><div class="resource-meta"><span>{escape(track)}</span><span>{escape(source)}</span></div><p class="media-title">{escape(title)}</p><p>{escape(description)}</p><div class="media-links"><a href="{escape(notes_url, quote=True)}" target="_blank" rel="noopener noreferrer">Episode notes</a>{transcript}{guide}<a href="https://www.youtube.com/watch?v={video_id}" target="_blank" rel="noopener noreferrer">YouTube</a></div></div></article>''')
    return '<div class="media-grid">' + ''.join(output) + '</div>'


def chill_body():
    filters = ''.join(f'<button type="button" data-media-filter="{value}" aria-pressed="{str(value == "all").lower()}">{label}</button>' for value, label in [('all', 'All selections'), *MEDIA_TRACKS])
    return f'''<h1 id="chill-room">The chill-out room</h1>
<p><strong>Long-form signal. No autoplay.</strong> A focused set of interviews and explainers on the subjects this lab actually covers: keys, custody, quantum resistance, protocol governance, and PQC standards.</p>
<p>Media adds context and competing viewpoints; it does not replace specifications or reproducible measurements. Episode notes and transcripts sit beside every selection.</p>
<div class="resource-tools"><label for="media-query">Filter the screenings</label><input id="media-query" type="search" placeholder="Try “BIP 360”, “Trezor”, or “standards”…" autocomplete="off"/><div class="resource-filters" role="group" aria-label="Media topic">{filters}</div><p class="resource-count" data-media-count aria-live="polite"></p></div>
{media_items()}
<p class="discovery-note">Video thumbnails come from YouTube. Clicking Play loads a privacy-enhanced <code>youtube-nocookie.com</code> player. Nothing autoplays. Curated from <a href="https://bitcoin-takeover.com/">Bitcoin Takeover’s archive</a> and the lab’s standards sources; reviewed {REVIEW_DATE}.</p>'''
