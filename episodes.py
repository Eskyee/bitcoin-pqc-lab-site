"""Plain-English editorial briefs for selected media, with explicit evidence boundaries."""

EPISODE_URL = 'https://bitcoin-takeover.com/s17-e57-vitalik-buterin-quantum-privacy/'
TRANSCRIPT_URL = 'https://bitcoin-takeover.com/transcripts/s17-e57-vitalik-buterin-quantum-privacy/'
AUDIO_URL = 'https://bitcoin-takeover.com/audio/media/2026-12-09_s17_e57_vitalik_buterin_on_quantum_and_privacy.mp3'
YOUTUBE_ID = 'uEYoRThBq7k'


def chapter(seconds, label):
    return f'<a href="https://www.youtube.com/watch?v={YOUTUBE_ID}&t={seconds}s" target="_blank" rel="noopener noreferrer">{label}</a>'


def episode_brief_body():
    return f'''<h1 id="vitalik-brief">Vitalik on quantum, privacy, and real upgrades</h1>
<p>A plain-English guide to a sprawling conversation between Vlad Costea and Vitalik Buterin. The useful part is not a countdown. It is how cryptography, privacy, implementation, and governance fit together.</p>
<div class="episode-meta"><dl><div><dt>Episode</dt><dd>S17 E57 · Bitcoin Takeover Podcast</dd></div><div><dt>Guest</dt><dd>Vitalik Buterin</dd></div><div><dt>Published</dt><dd>9 December 2026</dd></div><div><dt>Duration</dt><dd>1:55:36</dd></div></dl><div class="media-links"><a href="{EPISODE_URL}" target="_blank" rel="noopener noreferrer">Original episode</a><a href="{TRANSCRIPT_URL}" target="_blank" rel="noopener noreferrer">Original transcript</a><a href="{AUDIO_URL}" target="_blank" rel="noopener noreferrer">Audio</a><a href="https://www.youtube.com/watch?v={YOUTUBE_ID}" target="_blank" rel="noopener noreferrer">YouTube</a></div></div>
<div class="lab-warning"><strong>Read this as an interview guide, not a research verdict.</strong> The original transcript is AI-assisted and corrected by a language model. I paraphrase rather than reproduce unverified quotations. Check the audio before quoting. Technical rumors, speculative timelines, and forward-looking claims are explicitly labelled below.</div>
<h2 id="episode-summary">The short version</h2>
<p>Quantum computers do not magically undo every Bitcoin operation. The serious threat is recovering a private scalar from an exposed public key. Migration is difficult because bigger signatures and dormant coins meet real protocol and political constraints. AI may accelerate the response, but it cannot replace verification.</p>
<h2 id="two-minute-episode">If you only have two minutes</h2>
<ul><li>A public key and its hash are not equivalent attack surfaces.</li><li>Quantum Shor attacks exposed elliptic-curve keys, not every hash.</li><li>Larger signatures create genuine block-space and coordination costs.</li><li>Proof aggregation could help, but introduces new assumptions.</li><li>Private data collected today may be decrypted later.</li><li>No interview establishes a reliable quantum-break date.</li></ul>
<h2 id="exposure-distinction">Start with the exposure distinction</h2>
<ul><li>A Bitcoin private key is a secret scalar. The public key is a point on secp256k1.</li><li>A legacy address may expose only a hash until its owner spends.</li><li>Shor needs the public point, not merely an address string.</li><li>Reused keys, P2PK outputs, and Taproot outputs can already qualify as long-exposure targets.</li></ul>
<p>{chapter(236, 'Hear the opening attack discussion')}.</p>
<h2 id="signature-cost">Big signatures are a real engineering problem</h2>
<ul><li>Post-quantum signatures can be far larger than today’s compact ECDSA signatures.</li><li>More bytes affect fees, propagation, validation, and migration usability.</li><li>Aggregation could replace many signature witnesses with one proof, but security and integration need real verification.</li><li>No block-size increase is automatically required or automatically avoided.</li></ul>
<p>Our lab keeps these trade-offs measurable rather than rhetorical. Compare the <a href="/docs/fee-economics.html">fee analysis</a> and <a href="/research/benchmarks.html">signature benchmarks</a>.</p>
<h2 id="quantum-not-magic">Quantum is powerful in specific places, not everywhere</h2>
<ul><li>Shor’s family of techniques exploits algebraic structure to recover discrete logarithms efficiently.</li><li>Grover’s generic search offers at most a quadratic speedup. That is different from reversing a hash.</li><li>A recovered key can authorize theft from that key’s exposed outputs.</li><li>That does not itself rewrite old blocks, change supply, or capture consensus.</li></ul>
<p>{chapter(3327, 'Listen to the cycle-finding explanation')} · {chapter(3461, 'Listen behind the Grover distinction')}.</p>
<h2 id="privacy-long-memory">Privacy has a longer memory</h2>
<ul><li>An attacker can record encrypted communications today and try to decrypt them later.</li><li>That makes “harvest now, decrypt later” different from stealing a currently exposed coin.</li><li>Privacy also goes beyond payload encryption to metadata, addresses, and network patterns.</li><li>Vitalik’s protocol examples mostly concern Ethereum. Bitcoin’s output model and activation constraints are different.</li></ul>
<h2 id="ai-and-verification">AI changes the work, not the need to verify</h2>
<ul><li>Vitalik argues AI can accelerate mathematical exploration, implementation, and formal verification.</li><li>He also describes complex “galactic” algorithms whose theoretical speedups may be unusable in practice.</li><li>That is a useful distinction: asymptotic improvement does not guarantee an efficient attack on real hardware.</li><li>Our position remains simple. AI-generated claims and code are drafts until independently verified.</li></ul>
<p>Read our <a href="/docs/ai-invitation.html">rules for AI-assisted research</a>. Faster analysis is welcome; unsourced certainty is not.</p>
<h2 id="migration-politics">Migration is still a social problem</h2>
<ul><li>Wallet developers must expose something understandable, not merely add a cryptographic function.</li><li>Users and institutions need time to coordinate without making existing funds unsafe.</li><li>Owners of dormant or lost keys may never arrive for an upgrade.</li><li>Bitcoin has no central “upgrade button.” That is a feature of its governance and a migration constraint.</li></ul>
<p>These are policy questions, not just math. See our <a href="/docs/decision-paper.html">migration decision paper</a> and <a href="/resources/quantum.html">quantum research directory</a>.</p>
<h2 id="not-established">What this episode does not establish</h2>
<ul><li>No primary paper or demonstration for the rumored partial elliptic-curve break is included in the conversation.</li><li>Interview estimates such as “seconds,” specific calendar years, or dollar costs are not independently verified here.</li><li>Pairing-friendly BN254 attacks and secp256k1 key recovery are different threat classes.</li><li>Claims about private agencies, AI labs, or imminent network upgrades should never become proof by repetition.</li></ul>
<p>Our existing <a href="/docs/bk-curves-and-classical-break-claims.html">classical-versus-quantum evidence review</a> applies the same distinction: conditional insurance is not evidence of a completed break.</p>
<h2 id="opinion-rabbit-holes">Opinions worth a second look</h2>
<ul><li>Aggregation could matter as much as the signature algorithm choice. That is a design hypothesis to test, not a settled answer.</li><li>Multisig and social recovery can spread risk, but they also change who can authorize recovery.</li><li>Formal verification and reproducible examples may make better cryptography more accessible.</li><li>Buterin’s optimism about more secure software is a prediction, not a guarantee.</li></ul>
<h2 id="episode-sources">Source and thanks</h2>
<p>Thank you to <strong>Vlad Costea</strong> for the conversation and archive, <strong>Vitalik Buterin</strong> for sharing his thinking, and the open-source educators whose work makes deeper public learning possible.</p>
<p>Thanks also to Jameson Lopp for the open directory that helped inspire this library. Curating knowledge does not mean endorsing every viewpoint.</p>
<div class="media-links"><a href="{EPISODE_URL}" target="_blank" rel="noopener noreferrer">Listen to the full episode</a><a href="{TRANSCRIPT_URL}" target="_blank" rel="noopener noreferrer">Read the original AI-assisted transcript</a><a href="/resources/chill.html">Back to the chill-out room</a></div>'''
