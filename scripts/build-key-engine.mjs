import { build } from 'esbuild';
import { readFile, writeFile } from 'node:fs/promises';

await build({
  entryPoints: ['scripts/key-engine.js'],
  outfile: 'static/key-engine.js',
  bundle: true,
  minify: true,
  format: 'iife',
  target: ['es2020'],
  legalComments: 'eof',
  banner: { js: '/* Educational only. Generated from scripts/key-engine.js; see package-lock.json. */' },
});

const bundles = [
  ['@noble/curves', '2.5.0'],
  ['@noble/hashes', '2.5.0'],
];
const notices = [];
for (const [name, version] of bundles) {
  const license = await readFile(`node_modules/${name}/LICENSE`, 'utf8');
  notices.push(`${name} ${version}\n${license}`);
}
await writeFile('static/key-engine-LICENSES.txt', notices.join('\n\n'));
console.log('Built static/key-engine.js and bundled Noble license notices');
