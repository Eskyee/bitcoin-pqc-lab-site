import { secp256k1 } from '@noble/curves/secp256k1.js';
import { sha256 } from '@noble/hashes/sha2.js';
import { ripemd160 } from '@noble/hashes/legacy.js';
import { bytesToHex, hexToBytes } from '@noble/hashes/utils.js';

const INITIAL_STATE = [0x6a09e667, 0xbb67ae85, 0x3c6ef372, 0xa54ff53a, 0x510e527f, 0x9b05688c, 0x1f83d9ab, 0x5be0cd19];
const ROUND_CONSTANTS = new Uint32Array([
  0x428a2f98, 0x71374491, 0xb5c0fbcf, 0xe9b5dba5, 0x3956c25b, 0x59f111f1, 0x923f82a4, 0xab1c5ed5,
  0xd807aa98, 0x12835b01, 0x243185be, 0x550c7dc3, 0x72be5d74, 0x80deb1fe, 0x9bdc06a7, 0xc19bf174,
  0xe49b69c1, 0xefbe4786, 0x0fc19dc6, 0x240ca1cc, 0x2de92c6f, 0x4a7484aa, 0x5cb0a9dc, 0x76f988da,
  0x983e5152, 0xa831c66d, 0xb00327c8, 0xbf597fc7, 0xc6e00bf3, 0xd5a79147, 0x06ca6351, 0x14292967,
  0x27b70a85, 0x2e1b2138, 0x4d2c6dfc, 0x53380d13, 0x650a7354, 0x766a0abb, 0x81c2c92e, 0x92722c85,
  0xa2bfe8a1, 0xa81a664b, 0xc24b8b70, 0xc76c51a3, 0xd192e819, 0xd6990624, 0xf40e3585, 0x106aa070,
  0x19a4c116, 0x1e376c08, 0x2748774c, 0x34b0bcb5, 0x391c0cb3, 0x4ed8aa4a, 0x5b9cca4f, 0x682e6ff3,
  0x748f82ee, 0x78a5636f, 0x84c87814, 0x8cc70208, 0x90befffa, 0xa4506ceb, 0xbef9a3f7, 0xc67178f2,
]);
const BASE58 = '123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz';
const hex32 = (value) => value.toString(16).padStart(8, '0');
const rotateRight = (value, shift) => ((value >>> shift) | (value << (32 - shift))) >>> 0;
const bigSigma0 = (value) => (rotateRight(value, 2) ^ rotateRight(value, 13) ^ rotateRight(value, 22)) >>> 0;
const bigSigma1 = (value) => (rotateRight(value, 6) ^ rotateRight(value, 11) ^ rotateRight(value, 25)) >>> 0;
const smallSigma0 = (value) => (rotateRight(value, 7) ^ rotateRight(value, 18) ^ (value >>> 3)) >>> 0;
const smallSigma1 = (value) => (rotateRight(value, 17) ^ rotateRight(value, 19) ^ (value >>> 10)) >>> 0;

function generateSecret() {
  return bytesToHex(secp256k1.utils.randomSecretKey());
}

function derivePublic(secret) {
  const secretBytes = hexToBytes(secret);
  if (!secp256k1.utils.isValidSecretKey(secretBytes)) throw new Error('Invalid secp256k1 scalar');
  const publicKey = secp256k1.getPublicKey(secretBytes, true);
  const hex = bytesToHex(publicKey);
  return { hex, parity: hex.slice(0, 2), x: hex.slice(2), bytes: publicKey };
}

function* traceSha256(publicHex) {
  const publicKey = hexToBytes(publicHex);
  if (publicKey.length !== 33) throw new Error('The traced example expects a 33-byte compressed public key');

  const block = new Uint8Array(64);
  block.set(publicKey, 0);
  block[33] = 0x80;
  new DataView(block.buffer).setUint32(60, publicKey.length * 8, false);
  const paddedHex = bytesToHex(block);
  const words = new Uint32Array(64);
  for (let i = 0; i < 16; i++) words[i] = new DataView(block.buffer).getUint32(i * 4, false);
  let [a, b, c, d, e, f, g, h] = INITIAL_STATE;

  yield {
    round: 0,
    digest: '',
    paddedHex,
    state: INITIAL_STATE.map(hex32),
    word: '—',
    constant: '—',
    t1: '—',
    t2: '—',
  };

  for (let round = 0; round < 64; round++) {
    if (round >= 16) {
      words[round] = (words[round - 16] + smallSigma0(words[round - 15]) + words[round - 7] + smallSigma1(words[round - 2])) >>> 0;
    }
    const ch = ((e & f) ^ (~e & g)) >>> 0;
    const maj = ((a & b) ^ (a & c) ^ (b & c)) >>> 0;
    const t1 = (h + bigSigma1(e) + ch + ROUND_CONSTANTS[round] + words[round]) >>> 0;
    const t2 = (bigSigma0(a) + maj) >>> 0;
    [a, b, c, d, e, f, g, h] = [(t1 + t2) >>> 0, a, b, c, (d + t1) >>> 0, e, f, g];
    const working = [a, b, c, d, e, f, g, h];
    let digest = '';

    if (round === 63) {
      const finalState = INITIAL_STATE.map((initial, i) => (initial + working[i]) >>> 0);
      digest = finalState.map(hex32).join('');
      const independentDigest = bytesToHex(sha256(publicKey));
      if (digest !== independentDigest) throw new Error('SHA-256 trace self-check failed');
    }

    yield {
      round: round + 1,
      digest,
      paddedHex,
      state: working.map(hex32),
      word: hex32(words[round]),
      constant: hex32(ROUND_CONSTANTS[round]),
      t1: hex32(t1),
      t2: hex32(t2),
    };
  }
}

function deriveAddress(publicHex) {
  const publicKey = hexToBytes(publicHex);
  const digest = sha256(publicKey);
  const hash = ripemd160(digest);
  const payload = new Uint8Array(21);
  payload[0] = 0;
  payload.set(hash, 1);
  const checksum = sha256(sha256(payload)).slice(0, 4);
  const checked = new Uint8Array(25);
  checked.set(payload, 0);
  checked.set(checksum, 21);

  let value = 0n;
  for (const byte of checked) value = (value << 8n) | BigInt(byte);
  let encoded = '';
  while (value > 0n) {
    const remainder = Number(value % 58n);
    encoded = BASE58[remainder] + encoded;
    value /= 58n;
  }
  for (const byte of checked) {
    if (byte !== 0) break;
    encoded = '1' + encoded;
  }

  return {
    sha256: bytesToHex(digest),
    hash160: bytesToHex(hash),
    address: encoded,
  };
}

function hashBytes(input) {
  return sha256(input);
}

function traceDigest(publicHex) {
  let digest = '';
  for (const step of traceSha256(publicHex)) {
    if (step.digest) digest = step.digest;
  }
  return digest;
}

globalThis.PqcKeyEngine = Object.freeze({ generateSecret, derivePublic, traceSha256, deriveAddress, hashBytes, traceDigest });
