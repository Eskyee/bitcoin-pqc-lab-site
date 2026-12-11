import '../static/key-engine.js';

const engine = globalThis.PqcKeyEngine;
if (!engine) throw new Error('Bundled key engine was not registered');

function assert(condition, message) {
  if (!condition) throw new Error(message);
}

function trace(publicHex) {
  let last;
  let rounds = 0;
  for (const step of engine.traceSha256(publicHex)) {
    if (step.round === 0) {
      assert(step.paddedHex.length === 128, 'Padded block must contain 64 bytes');
      assert(step.paddedHex.endsWith('00000108'), '33-byte input length must encode 264 bits');
    }
    if (step.round > 0) rounds += 1;
    assert(step.state.length === 8 && step.state.every((word) => word.length === 8), 'Eight 32-bit registers required');
    last = step;
  }
  assert(rounds === 64, 'Trace must execute exactly 64 rounds');
  return last.digest;
}

const secret = '0000000000000000000000000000000000000000000000000000000000000001';
const publicKey = engine.derivePublic(secret);
assert(publicKey.hex === '0279be667ef9dcbbac55a06295ce870b07029bfcdb2dce28d959f2815b16f81798', 'secp256k1 G vector mismatch');
const digest = trace(publicKey.hex);
assert(digest === '0f715baf5d4c2ed329785cef29e562f73488c8a2bb9dbc5700b361d54b9b0554', 'SHA-256 vector mismatch');
assert(engine.traceDigest(publicKey.hex) === digest, 'Single-call trace helper mismatch');
assert(Array.from(engine.hashBytes(publicKey.bytes), (byte) => byte.toString(16).padStart(2, '0')).join('') === digest, 'Raw byte hash helper mismatch');
const address = engine.deriveAddress(publicKey.hex);
assert(address.hash160 === '751e76e8199196d454941c45d1b3a323f1433bd6', 'HASH160 vector mismatch');
assert(address.address === '1BgGZ9tcN4rm9KBzDn7KprQz87SZ26SAMH', 'Base58Check vector mismatch');

const secrets = new Set();
for (let i = 0; i < 10; i++) {
  const randomSecret = engine.generateSecret();
  assert(randomSecret.length === 64, 'Random scalar must be 32 bytes');
  secrets.add(randomSecret);
  const randomPublic = engine.derivePublic(randomSecret).hex;
  assert(randomPublic.length === 66 && /^(02|03)/.test(randomPublic), 'Compressed public key must be 33 bytes');
  const randomDigest = trace(randomPublic);
  const randomAddress = engine.deriveAddress(randomPublic);
  assert(randomDigest === randomAddress.sha256, 'Traced random digest must match Noble');
  assert(/^1[1-9A-HJ-NP-Za-km-z]+$/.test(randomAddress.address), 'P2PKH address must use Base58Check form');
}
assert(secrets.size === 10, 'Random scalar generation repeated a value');

console.log('PASS fixed vector and 10 fresh local key pipelines; 11 × 64 SHA-256 rounds verified');
