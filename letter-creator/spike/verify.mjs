// Headless proof that the spike's pure-JS inflate is correct and that bookmark
// detection works — no browser needed.
//
//   1. Extract the DOM-free engine from the built HTML and load it.
//   2. Read sample-letter.docx, parse the zip with the engine.
//   3. For EVERY DEFLATE entry, compare engine.inflateRaw(...) byte-for-byte
//      against Node's zlib.inflateRawSync(...)  <- the gold standard.
//   4. Assert the expected BM_* bookmarks (incl. the header one) were detected.
//
// Run:  node verify.mjs
import fs from "node:fs";
import path from "node:path";
import zlib from "node:zlib";
import { fileURLToPath } from "node:url";

const HERE = path.dirname(fileURLToPath(import.meta.url));
const HTML = path.join(HERE, "docx-bookmark-spike.html");
const DOCX = path.join(HERE, "sample-letter.docx");

let failures = 0;
const ok = (cond, msg) => { console.log((cond ? "  PASS " : "  FAIL ") + msg); if (!cond) failures++; };

// 1. Load the engine straight out of the shipped HTML (proves we test real code).
const html = fs.readFileSync(HTML, "utf8");
const m = html.match(/\/\*==LC_ENGINE_START==\*\/([\s\S]*?)\/\*==LC_ENGINE_END==\*\//);
if (!m) { console.error("Could not find engine markers in HTML — run build.py first"); process.exit(1); }
(0, eval)(m[1]);                       // defines globalThis.LCEngine
const E = globalThis.LCEngine;

console.log("engine loaded; dictionary entries:", Object.keys(E.DICT).length);

// 2. Parse the docx.
const bytes = new Uint8Array(fs.readFileSync(DOCX));
const entries = E.readZip(bytes);
const deflated = entries.filter(e => e.method === 8);
console.log(`zip: ${entries.length} entries, ${deflated.length} DEFLATE\n`);

// 3. Byte-for-byte inflate comparison on every compressed part.
let allMatch = true, checked = 0;
for (const e of deflated) {
  const mine = E.inflateRaw(e.compressed);
  const ref = zlib.inflateRawSync(Buffer.from(e.compressed));
  const same = mine.length === ref.length && Buffer.compare(Buffer.from(mine), ref) === 0;
  if (!same) { allMatch = false; console.log(`    mismatch in ${e.name} (mine ${mine.length} vs zlib ${ref.length})`); }
  checked++;
}
ok(checked > 0, `exercised inflate on ${checked} DEFLATE part(s)`);
ok(allMatch, "every inflated part matches Node zlib byte-for-byte");

// 4. Bookmark detection.
const parts = E.wordXmlParts(entries);
const hits = E.findBookmarks(parts);
const names = new Set(hits.map(h => h.name));
console.log("\ndetected bookmarks:", [...names].sort().join(", "));

const expected = [
  "BM_Today", "BM_VetAddress", "BM_Salutation", "BM_FullVetName",
  "BM_VeteranFile", "BM_VetSSN", "BM_Body", "BM_NotInDictionary", "BM_RO_Name",
];
for (const name of expected) ok(names.has(name), `detected ${name}`);

ok(hits.some(h => h.part.startsWith("header")), "detected a bookmark inside a header part");
ok(E.DICT["BM_FullVetName"] && !E.DICT["BM_NotInDictionary"],
   "dictionary cross-ref: known vs unknown distinguished");

console.log(failures ? `\n${failures} FAILURE(S)` : "\nALL GREEN ✓");
process.exit(failures ? 1 : 0);
