"""Self-contained, reproducible content for the Bitcoin key and SHA-256 lab."""
from hashlib import sha256, new as new_hash

PRIVATE_KEY = '0000000000000000000000000000000000000000000000000000000000000001'
PUBLIC_KEY = '0279be667ef9dcbbac55a06295ce870b07029bfcdb2dce28d959f2815b16f81798'
PUBLIC_BYTES = bytes.fromhex(PUBLIC_KEY)
PUBLIC_SHA256 = sha256(PUBLIC_BYTES).hexdigest()
PUBLIC_HASH160 = new_hash('ripemd160', bytes.fromhex(PUBLIC_SHA256)).hexdigest()


def _base58check(payload):
    raw = payload + sha256(sha256(payload).digest()).digest()[:4]
    alphabet = '123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz'
    value = int.from_bytes(raw, 'big')
    result = ''
    while value:
        value, remainder = divmod(value, 58)
        result = alphabet[remainder] + result
    return '1' * (len(raw) - len(raw.lstrip(b'\0'))) + result


ADDRESS = _base58check(b'\x00' + bytes.fromhex(PUBLIC_HASH160))
CORE_COMMIT = 'f3136990412781b6d7e95ee34d405712fe6559a8'
CORE_BASE = f'https://github.com/bitcoin/bitcoin/blob/{CORE_COMMIT}'
DEFAULT_HASH_INPUT = 'Bitcoin'
DEFAULT_DIGEST = sha256(DEFAULT_HASH_INPUT.encode()).hexdigest()
DEFAULT_BINARY = '\n'.join(''.join(f'{int(char, 16):04b}' for char in DEFAULT_DIGEST)[i:i + 64] for i in range(0, 256, 64))
PUBLIC_BLOCK = (PUBLIC_BYTES + b'\x80' + bytes(22) + (len(PUBLIC_BYTES) * 8).to_bytes(8, 'big')).hex()
PUBLIC_BLOCK_BITS = '\n'.join(''.join(f'{int(char, 16):04b}' for char in PUBLIC_BLOCK)[i:i + 64] for i in range(0, 512, 64))
SEARCH_TEXT = 'bitcoin private key public key secp256k1 elliptic curve sha256 ripemd160 hash160 base58check address terminal compression rounds key.cpp sha256.cpp quantum exposure signature transaction block hashing interactive'


def key_pipeline(instance):
    initial_state = ['6a09e667', 'bb67ae85', '3c6ef372', 'a54ff53a', '510e527f', '9b05688c', '1f83d9ab', '5be0cd19']
    register_cells = ''.join(f'<span><b>{chr(97 + i)}</b><code data-sha-register="{i}">{value}</code></span>' for i, value in enumerate(initial_state))
    panels = [
        ('private', 'Private key', f'''<p class="terminal-command" data-private-command><span>lab$</span> inspect --scalar --example k=1</p>
<div class="terminal-block"><span class="terminal-label" data-key-label>PRIVATE SCALAR · 256 BITS · DEMO ONLY</span><code data-key-private>{PRIVATE_KEY}</code><p>A private key is a secret integer. Real wallets must generate it securely in the valid secp256k1 scalar range.</p></div>
<p class="terminal-note">This is not an account and it does not contain BTC. It is the secret used to authorize spending.</p>'''),
        ('public', 'Public key', f'''<p class="terminal-command"><span>lab$</span> derive --curve secp256k1</p>
<div class="terminal-formula">P = k × G</div>
<div class="terminal-block"><span class="terminal-label">COMPRESSED PUBLIC KEY · 33 BYTES</span><code data-key-public>{PUBLIC_KEY}</code><p data-public-note>Bitcoin Core calls <code>secp256k1_ec_pubkey_create</code>, then serializes the point. Here, k = 1 means P = G.</p></div>
<div class="terminal-splits"><span data-key-parity><b>02</b> even y-coordinate</span><span data-key-x><b>79be…f81798</b> x-coordinate</span></div>'''),
        ('sha', 'SHA-256', f'''<p class="terminal-command"><span>lab$</span> hash --algorithm sha256 --bytes 33 --trace</p>
<div class="terminal-code"><span>unsigned char digest[32];</span><span>CSHA256().Write(pubkey, 33).Finalize(digest);</span></div>
<div class="sha-monitor" data-sha-monitor>
<div class="sha-round-heading"><span>Round <strong data-sha-round>0</strong> / 64</span><span data-sha-status>Ready · press Start</span></div>
<div class="sha-round-track" aria-hidden="true"><span data-sha-meter></span></div>
<div class="sha-register-grid" aria-label="Working registers">{register_cells}</div>
<div class="sha-word-grid"><div><span>W[t]</span><code data-sha-word>—</code></div><div><span>K[t]</span><code data-sha-constant>—</code></div><div><span>T1</span><code data-sha-t1>—</code></div><div><span>T2</span><code data-sha-t2>—</code></div></div></div>
<details class="sha-bits"><summary>Inspect padded block · hex + all 512 bits</summary><span>Hex · 64 bytes</span><code data-sha-padded-hex>{PUBLIC_BLOCK}</code><span>Binary · 512 bits</span><code data-sha-padded-bits>{PUBLIC_BLOCK_BITS}</code></details>
<div class="terminal-block"><span class="terminal-label">SHA-256 DIGEST · 32 BYTES</span><code data-key-sha>{PUBLIC_SHA256}</code></div>
<div class="terminal-splits"><span><b>64</b> compression rounds</span><span><b>512</b> bits in the padded block</span><span><b>264</b> input bits in the length field</span></div>
<p class="terminal-note">Padding: 33 data bytes + 0x80 + 22 zero bytes + 8-byte length = one 64-byte block. The trace is checked against Noble SHA-256.</p>'''),
        ('address', 'Address', f'''<p class="terminal-command"><span>lab$</span> hash160 --then base58check --p2pkh</p>
<div class="terminal-formula">HASH160 = RIPEMD160(SHA256(pubkey))</div>
<div class="terminal-block compact"><span class="terminal-label">HASH160 · 20 BYTES</span><code data-key-hash160>{PUBLIC_HASH160}</code></div>
<div class="terminal-result"><span class="terminal-label" data-key-address-label>LEGACY P2PKH ADDRESS · REPRODUCIBLE DEMO</span><code data-key-address>{ADDRESS}</code></div>
<p class="terminal-note">Base58Check adds a version byte and four-byte double-SHA256 checksum. Other output types use different scripts and encodings.</p>'''),
    ]
    tabs = ''.join(f'<button id="{instance}-tab-{slug}" type="button" role="tab" aria-selected="{str(i == 0).lower()}" aria-controls="{instance}-panel-{slug}" aria-label="Stage {i + 1}: {label}" tabindex="{0 if i == 0 else -1}" data-lab-tab="{i}">{i + 1}<span>{label}</span></button>' for i, (slug, label, _content) in enumerate(panels))
    content = ''.join(f'<section class="terminal-panel" id="{instance}-panel-{slug}" role="tabpanel" aria-labelledby="{instance}-tab-{slug}" data-terminal-panel="{i}"{'' if i == 0 else ' hidden'}>{body}</section>' for i, (slug, _label, body) in enumerate(panels))
    return f'''<div class="terminal-window key-terminal" data-key-lab>
<div class="terminal-titlebar"><div class="terminal-dots" aria-hidden="true"><span></span><span></span><span></span></div><span data-terminal-context>key-lab — fixed educational vector</span><span class="terminal-local">LOCAL</span></div>
<div class="terminal-tabs" role="tablist" aria-label="Bitcoin key pipeline">{tabs}</div>
<div class="terminal-output">{content}</div>
<div class="terminal-footer"><span class="terminal-stage" aria-live="polite">Stage 1 of 4</span><div class="terminal-actions"><button type="button" class="terminal-generate" data-lab-generate>Start live key run</button><button type="button" class="terminal-next" data-lab-next>Next stage</button></div></div>
<noscript><style>.terminal-panel[hidden]{{display:block}}</style><p class="terminal-note">All stages are shown. Interactive controls require JavaScript.</p></noscript></div>'''


def live_hasher(instance):
    nibbles = ''.join(f'<span>{char}</span>' for char in DEFAULT_DIGEST)
    return f'''<div class="terminal-window hasher-terminal" data-live-hasher>
<div class="terminal-titlebar"><div class="terminal-dots" aria-hidden="true"><span></span><span></span><span></span></div><span>hasher — UTF-8 → SHA-256</span><span class="terminal-local">WEB CRYPTO</span></div>
<div class="hasher-body">
<label for="{instance}-input">Input data <span>UTF-8 text, hashed locally</span></label>
<textarea id="{instance}-input" rows="3" spellcheck="false" autocomplete="off">{DEFAULT_HASH_INPUT}</textarea>
<div class="hasher-meta"><span data-input-size>7 bytes</span><span class="live-indicator"><i></i> Live hashing</span></div>
<div class="hasher-result-heading"><span>SHA-256 output · 256 bits</span><button type="button" data-copy-digest>Copy digest</button></div>
<div class="nibble-grid" data-nibbles aria-hidden="true">{nibbles}</div>
<output class="sr-only" data-digest-text>{DEFAULT_DIGEST}</output>
<div class="binary-heading">Binary representation</div>
<code class="binary-output" data-binary aria-hidden="true">{DEFAULT_BINARY}</code>
<p class="hasher-privacy">Computed in your browser. Nothing is sent anywhere. Never paste a real seed phrase or private key.</p>
</div></div>'''


def quantum_exposure_map():
    return '''<div class="terminal-window quantum-terminal" data-quantum-map>
<div class="terminal-titlebar"><div class="terminal-dots" aria-hidden="true"><span></span><span></span><span></span></div><span>threat-map — exposure model · no attack execution</span><span class="terminal-local">CONCEPTUAL</span></div>
<div class="quantum-body"><div class="quantum-scenarios" role="group" aria-label="Output exposure scenario">
<button type="button" data-exposure="hidden" aria-pressed="false">Hash-hidden, unspent</button><button type="button" data-exposure="exposed" aria-pressed="true">Exposed on-chain</button><button type="button" data-exposure="race" aria-pressed="false">In mempool now</button></div>
<div class="quantum-flow"><code>P = kG  →  Shor / ECDLP  →  recover k  →  produce signature</code></div>
<dl class="quantum-state"><div><dt>Public-key input</dt><dd data-quantum-field="public">Published: P = kG, or Taproot’s tweaked Q</dd></div><div><dt>Shor applicability</dt><dd data-quantum-field="shor">Mathematically applicable once a CRQC exists</dd></div><div><dt>What recovery enables</dt><dd data-quantum-field="result">A valid signature under the recovered scalar</dd></div><div><dt>Time constraint</dt><dd data-quantum-field="window">Long exposure: as long as that key still controls an unspent output</dd></div></dl>
<p class="quantum-note">This map executes no quantum algorithm and attacks no key. It shows which input Shor needs and how the exposure window changes the threat.</p></div></div>'''


def performance_lab():
    return '''<div class="terminal-window benchmark-terminal" data-benchmark>
<div class="terminal-titlebar"><div class="terminal-dots" aria-hidden="true"><span></span><span></span><span></span></div><span>benchmark — this device · fixed 33-byte input</span><span class="terminal-local">NO ANIMATION</span></div>
<div class="benchmark-body"><p class="terminal-command"><span>lab$</span> measure --median-of 5 --warmup</p>
<div class="benchmark-controls"><span data-benchmark-status aria-live="polite">Ready to measure local JavaScript execution</span><button type="button" class="terminal-generate" data-benchmark-run>Measure this device</button></div>
<div class="benchmark-table-wrap"><table class="benchmark-table"><thead><tr><th>Operation</th><th>Median time</th><th>Operations / second</th></tr></thead><tbody>
<tr><th scope="row">secp256k1 derive + serialize</th><td data-bench-key-time>—</td><td data-bench-key-rate>—</td></tr>
<tr><th scope="row">SHA-256 · 33 bytes</th><td data-bench-hash-time>—</td><td data-bench-hash-rate>—</td></tr>
<tr><th scope="row">HASH160 + Base58Check</th><td data-bench-address-time>—</td><td data-bench-address-rate>—</td></tr>
<tr><th scope="row">64-round trace + verify</th><td data-bench-trace-time>—</td><td data-bench-trace-rate>—</td></tr>
</tbody></table></div>
<p class="benchmark-estimate" data-preimage-estimate>After the SHA-256 measurement, compare its rate with the generic 2^256 preimage-search space.</p></div></div>'''


def home_key_lab():
    return f'''<section class="home-key-lab" aria-labelledby="key-lab-preview-title"><div class="home-key-layout"><div class="home-key-copy"><div class="badge"><span class="status-dot"></span>Interactive deep dive</div><h2 id="key-lab-preview-title">Peeling back the layers.</h2><p>Explore the math that secures the network. Press Start to generate a fresh local key and watch its real 64-round SHA-256 computation, from bytes and bits to HASH160 and Base58Check.</p><a class="button button-secondary" href="/docs/key-lab.html">Open the complete lab</a></div>{key_pipeline('home-key')}</div></section>'''


def deep_dive_body():
    return f'''<h1 id="inside-a-bitcoin-key">Inside a Bitcoin key</h1>
<p><strong>Peeling back the layers of the Bitcoin protocol.</strong> Explore the math that secures the network—one reproducible step at a time.</p>
<p>A private key, a public key, a hash, an address, and a signature are different things. Start with the reproducible <code>k = 1</code> vector, or press Start to generate a fresh local key and execute the actual SHA-256 trace in your browser.</p>
{key_pipeline('core-key')}
<div class="lab-warning"><strong>Educational examples only—never use them with funds.</strong> The fixed k = 1 vector is public. Random keys from this demo are exposed on-screen, never persisted, and must not be used as wallets. Use real wallet software for real keys.</div>
<h2 id="what-each-layer-does">What each layer does</h2>
<div class="tablewrap"><table><thead><tr><th>Layer</th><th>Operation</th><th>Reversible?</th><th>Purpose</th></tr></thead><tbody>
<tr><td>Private scalar</td><td>Secure random generation</td><td>Not applicable</td><td>Secret used to create signatures</td></tr>
<tr><td>Public key</td><td><code>P = kG</code> on secp256k1</td><td>Not practically by classical computing</td><td>Public verification material</td></tr>
<tr><td>SHA-256</td><td>64 compression rounds per 512-bit block</td><td>No known practical reversal</td><td>A deterministic 256-bit fingerprint</td></tr>
<tr><td>HASH160</td><td>RIPEMD-160 over the SHA-256 digest</td><td>No known practical reversal</td><td>20-byte legacy payload</td></tr>
<tr><td>Address</td><td>Version, payload, checksum, base58 encoding</td><td>Encoding is reversible</td><td>Human-shareable legacy receiving format</td></tr>
</tbody></table></div>
<h2 id="inside-sha256-cpp">Inside <code>sha256.cpp</code></h2>
<p>Bitcoin Core does not hash an entire key in one abstract operation. Its implementation follows the SHA-256 construction directly:</p>
<ul><li><strong>Initialize:</strong> eight 32-bit state words, starting with <code>6a09e667</code>.</li><li><strong>Write:</strong> buffer input and transform every complete 64-byte block.</li><li><strong>Compress:</strong> mix the state through 64 rounds using <code>Ch</code>, <code>Maj</code>, rotations, shifts, and round constants.</li><li><strong>Finalize:</strong> append <code>0x80</code>, zero padding, and the original bit length as a 64-bit big-endian integer; emit eight big-endian words.</li></ul>
<div class="terminal-code-source"><pre><code>uint32_t t1 = h + Sigma1(e) + Ch(e, f, g) + k;
uint32_t t2 = Sigma0(a) + Maj(a, b, c);
d += t1;
h = t1 + t2;</code></pre></div>
<p>For our 33-byte compressed public key, only one padded block is needed. Its final eight bytes are <code>0000000000000108</code>: 264 bits, exactly 33 × 8. The same source also dispatches optimized SSE4, AVX2, and SHA-NI implementations where supported, and runs a self-test.</p>
<h2 id="how-fast">How fast is the forward path?</h2>
<p>Generating a scalar, deriving a public point, and hashing 33 bytes are small operations on a modern computer. Rather than publish a guessed timing, press Measure to record this browser on this device.</p>
{performance_lab()}
<p>These are local <strong>Noble JavaScript</strong> measurements, not Bitcoin Core benchmarks. Core can use optimized SSE4, AVX2, or SHA-NI paths where supported. The walkthrough is deliberately paced for learning; benchmark measurements exclude those presentation delays. A single hash is cheap—mining is expensive because proof-of-work difficulty requires many attempts.</p>
<h2 id="how-long-reverse">How long the other way?</h2>
<p>There is no single “reverse” operation. The answer depends on what an attacker can see and what they are trying to recover.</p>
<div class="tablewrap"><table><thead><tr><th>Attacker’s target</th><th>Generic classical work</th><th>Illustration at 10<sup>12</sup> operations/s</th></tr></thead><tbody>
<tr><td>Exposed secp256k1 public key → private scalar</td><td>About <code>2^128</code> group operations</td><td>About <code>1.1 × 10^19</code> years</td></tr>
<tr><td>SHA-256 digest → matching preimage</td><td>About <code>2^256</code> hash attempts without a practical shortcut</td><td>About <code>3.7 × 10^57</code> years</td></tr>
<tr><td>P2PKH HASH160 → address-matching public-key hash</td><td>About <code>2^160</code> trials; not necessarily the original key</td><td>About <code>4.6 × 10^28</code> years</td></tr>
</tbody></table></div>
<p>These are order-of-magnitude classical illustrations using an assumed trillion operations per second—not claims about a particular machine or forecasts. Attack costs, memory, parallelism, and implementation matter.</p>
<p>Quantum computing changes the exposed-key problem: Shor’s algorithm targets elliptic-curve keys in polynomial time on a sufficiently capable fault-tolerant quantum computer. It is not a method for extracting a public key from a hash that has not been revealed. Idealized Grover search gives hashes only a quadratic generic speedup, still with enormous implementation costs and no defensible arrival date. See the lab’s <a href="/docs/threat-model.html">threat model</a> for sourced constraints rather than timeline guesses.</p>
<h2 id="how-quantum-breaks">How quantum could break it one day</h2>
<p><strong>No defensible year can be assigned.</strong> A sufficiently capable cryptographically relevant quantum computer would not “reverse SHA-256.” It would take an available public point and solve the elliptic-curve discrete-log problem: given <code>P = kG</code>, recover the secret scalar <code>k</code>.</p>
{quantum_exposure_map()}
<ol><li><strong>Obtain the public key.</strong> P2PK publishes it in the output. Taproot publishes the tweaked output key <code>Q</code>. Reused addresses and spent-from keys can remain exposed. A previously hash-hidden key is normally revealed while spending.</li><li><strong>Run Shor’s algorithm on fault-tolerant hardware.</strong> Quantum arithmetic evaluates the group operation in superposition; interference and quantum Fourier/period-finding techniques recover the discrete-log relation. This is not a conventional machine trying every scalar one by one.</li><li><strong>Use the recovered scalar like the owner would.</strong> The attacker can produce an otherwise valid signature for a spending transaction. Verification has no way to label that signature “quantum.” There is no need to reverse the address encoding, break the block hash, rewrite history, or control the network.</li></ol>
<h3 id="why-error-correction-matters">Why error correction matters</h3>
<p>Physical qubits are noisy. A practical attack needs quantum error correction, reliable logical qubits, synthesized non-Clifford gates, and enough coherent runtime to finish the circuit. More physical qubits alone do not imply a successful attack, and circuit size does not directly tell wall-clock speed.</p>
<div class="tablewrap"><table><thead><tr><th>Published model</th><th>Logical / gate resources</th><th>Physical wall-clock context</th></tr></thead><tbody><tr><td>Roetteler et al. 2017 · P-256</td><td>2,330 logical qubits; ≈126 billion Toffoli gates</td><td>No wall-clock estimate</td></tr><tr><td>Häner et al. 2026 · secp256k1</td><td>1,462 logical qubits; ≈40 million Toffoli gates</td><td>≈25.7 days on their trapped-ion mapping, at ≈19,397 physical qubits and stated success assumptions</td></tr></tbody></table></div>
<p>These models are not direct measurements of an existing secp256k1 break, and their resources are not interchangeable across architectures. Read the <a href="/research/mempool-race.html">sourced race analysis</a> for newer configurations, alternative mappings, and why optimistic physical estimates can still change by orders of magnitude.</p>
<h3 id="long-versus-short-exposure">Long versus short exposure</h3>
<p>An already exposed unspent key gives an attacker time until the owner moves the coin. The mempool race is harder: the public key appears in the unconfirmed spend, so the attacker must recover the scalar and get a competing spend confirmed first—normally a minutes-scale requirement. Hash hiding only delays exposure; it is not a post-quantum signature scheme.</p>
<p>A quantum attack on exposed keys would be theft from those keys, not a takeover of Bitcoin consensus or proof-of-work. Grover-style generic hash search gets only a quadratic speedup and does not collapse address hashing into an immediate break. For mitigation boundaries, see the <a href="/docs/address-types.html">address guide</a>, <a href="/docs/threat-model.html">threat model</a>, and <a href="/docs/migration-options.html">migration options</a>.</p>
<h2 id="try-the-hasher">Try SHA-256 yourself</h2>
<p>This hasher encodes your input as UTF-8 and uses the browser’s Web Crypto implementation. Change one character and compare the 64 hexadecimal nibbles and 256 output bits.</p>
{live_hasher('lab-hasher')}
<h2 id="from-key-to-authorization">From key to authorization</h2>
<p>An address does not spend anything. To authorize a transaction, Bitcoin first constructs the relevant signature hash for that output and transaction. The key owner then produces an ECDSA or Schnorr signature, depending on the output type. Nodes independently verify that signature and the transaction’s other consensus rules.</p>
<p>Hashing alone is not proof of ownership. A signature demonstrates that the signer had the private scalar without putting that scalar in the transaction.</p>
<h2 id="not-the-same-as-mining">Not the same operation as mining</h2>
<p>Legacy P2PKH address construction uses SHA-256 once followed by RIPEMD-160; Base58Check also uses a double-SHA256 checksum. Bitcoin block-header hashing uses <strong>double-SHA256</strong> over the 80-byte header while miners vary fields including the nonce. Those are different inputs and purposes.</p>
<p>The related hardware project and Python miner provided for comparison visualize this block-hashing path. They do not describe private/public key derivation.</p>
<h2 id="quantum-boundary">Where the quantum boundary begins</h2>
<p>A sufficiently capable quantum computer running Shor’s algorithm targets the elliptic-curve public key, not the SHA-256 digest. When a public key is exposed—such as in P2PK, reused-address histories, Taproot outputs, or while spending—the relevant problem is recovering the private scalar from that public key.</p>
<p>A hash-hidden output can conceal the public key until spending, but that does not make an exposed public key safe. Address encoding is not post-quantum protection. Read the <a href="/docs/threat-model.html">threat model</a> and <a href="/docs/address-types.html">address exposure guide</a> for the distinctions.</p>
<h2 id="source-and-reproduction">Source and reproduction</h2>
<ul><li>Bitcoin Core <a href="{CORE_BASE}/src/crypto/sha256.cpp">sha256.cpp at commit {CORE_COMMIT[:12]}</a>: rounds, buffering, padding, finalization, optimization dispatch, and self-test.</li><li>Bitcoin Core <a href="{CORE_BASE}/src/key.cpp#L184-L194">key.cpp, GetPubKey</a>: public-key creation and compressed serialization through libsecp256k1.</li><li>Bitcoin Core <a href="{CORE_BASE}/src/hash.h#L56-L79">hash.h, CHash160</a>: SHA-256 followed by RIPEMD-160.</li><li>Secondary learning implementations: <a href="https://github.com/Serenity0204/Sha256-Bitcoin-Hash">SystemVerilog SHA-256/Bitcoin miner</a> and <a href="https://gist.github.com/nanvel/799aa409c3254877655f4ebb9fb09882">Python mining hash walkthrough</a>. Review secondary implementations independently.</li></ul>
<div class="terminal-code-source"><pre><code>pubkey = bytes.fromhex("{PUBLIC_KEY}")
digest = hashlib.sha256(pubkey).hexdigest()
assert digest == "{PUBLIC_SHA256}"
assert hashlib.new("ripemd160", bytes.fromhex(digest)).hexdigest() == "{PUBLIC_HASH160}"</code></pre></div>'''
