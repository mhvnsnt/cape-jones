// Approved-quality floor (Marq, Dec 18 2026: "when I approve, make a gate that never regresses ...
// We never drop beneath any of them."). Exits 1 (FAIL) if any locked line in APPROVED-FLOOR.json is
// missing or changed in its gate file, or any locked gate is dropped from .mspawn/still_works.txt.
// To raise the bar: tighten the gate and update APPROVED-FLOOR.json in the same commit. Never loosen.
// Self-test: a loosened copy (one threshold changed) must fail.
//   node mspawn-world/tools/check_floor.mjs
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const here = path.dirname(fileURLToPath(import.meta.url));
const REPO = path.resolve(here, '..', '..');
const floor = JSON.parse(fs.readFileSync(path.join(REPO, 'mspawn-world/APPROVED-FLOOR.json'), 'utf8'));
const read = (f) => fs.readFileSync(path.join(REPO, f), 'utf8');

function problems(readFile) {
  const out = [];
  const sw = readFile('.mspawn/still_works.txt').split('\n').map((l) => l.trim());
  for (const g of floor.still_works) if (!sw.includes(g)) out.push(`still_works.txt no longer runs: ${g}`);
  for (const [f, lines] of Object.entries(floor.lines)) {
    const src = readFile(f).split('\n').map((l) => l.trim());
    for (const l of lines) if (!src.includes(l)) out.push(`${f}: approved line missing or changed: ${l.slice(0, 90)}`);
  }
  return out;
}

const bad = problems(read);
for (const p of bad) console.log('FAIL ' + p);
const n = Object.values(floor.lines).reduce((a, l) => a + l.length, 0);
if (!bad.length) console.log(`ok   ${n} approved gate lines and ${floor.still_works.length} gates in place (${floor.levels.length} approved levels)`);
// self-test: loosen one value in memory, the floor must catch it
const loose = problems((f) => f.endsWith('check_3d.mjs') ? read(f).replace("worst('pen') < 0.012", "worst('pen') < 0.05") : read(f));
const caught = loose.length > bad.length;
console.log((caught ? 'ok   ' : 'FAIL ') + 'self-test: a loosened cloth threshold is caught');
const fail = bad.length || !caught;
console.log(fail ? 'FLOOR GATE: FAIL' : 'FLOOR GATE: PASS');
process.exit(fail ? 1 : 0);
