// Step 2 proof: write values back into a .docx without disturbing anything else.
//
//   1. Load the engine out of the built HTML.
//   2. Fill a spread of values (incl. XML-special chars and a multi-line address).
//   3. Re-read the output and assert:
//        - same set of parts, byte-for-byte identical for every UNedited part;
//        - edited parts differ ONLY inside bookmark spans (blankBookmarkSpans
//          equality) — the core "non-bookmark bytes untouched" guarantee;
//        - every requested value is present in its span; markers still there;
//        - XML-special chars escaped; newlines became <w:br/>.
//   4. Write filled.docx for the Python/Word-compat check.
//
// Run:  node verify-write.mjs
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const HERE = path.dirname(fileURLToPath(import.meta.url));
const HTML = path.join(HERE, "docx-bookmark-spike.html");
const DOCX = path.join(HERE, "sample-letter.docx");
const OUT = path.join(HERE, "filled.docx");

let failures = 0;
const ok = (cond, msg) => { console.log((cond ? "  PASS " : "  FAIL ") + msg); if (!cond) failures++; };

const html = fs.readFileSync(HTML, "utf8");
const m = html.match(/\/\*==LC_ENGINE_START==\*\/([\s\S]*?)\/\*==LC_ENGINE_END==\*\//);
if (!m) { console.error("run build.py first"); process.exit(1); }
(0, eval)(m[1]);
const E = globalThis.LCEngine;

const original = new Uint8Array(fs.readFileSync(DOCX));
const values = {
  BM_FullVetName: "Jane A. Veteran-Smith",
  BM_Today: "June 20, 2026",
  BM_VetAddress: "500 Oak Ave\nSuite 12\nMetropolis, ST 11111", // multi-line
  BM_Salutation: "Ms.",
  BM_VeteranFile: "12 345 678",
  BM_VetSSN: "123-45-6789",
  BM_Body: "Updated body with R&D <notes> & “quotes”.",            // XML-special chars
  BM_RO_Name: "Springfield Regional Office",                       // lives in a header
  BM_NotInDictionary: "local office value",
};

const { bytes, report } = E.fillDocx(original, values);
fs.writeFileSync(OUT, Buffer.from(bytes));
console.log(`filled.docx written (${bytes.length} bytes, STORE)\n`);

ok(report.every(r => r.changed), "every requested bookmark was filled (" + report.filter(r => r.changed).length + "/" + report.length + ")");
ok(report.some(r => r.part && r.part.startsWith("header")), "a header bookmark (BM_RO_Name) was filled in its header part");

// Re-read original + filled.
const A = {}, B = {};
for (const e of E.readZip(original)) A[e.name] = e.data;
for (const e of E.readZip(bytes)) B[e.name] = e.data;

const sameNames = JSON.stringify(Object.keys(A).sort()) === JSON.stringify(Object.keys(B).sort());
ok(sameNames, "output contains exactly the same set of parts as the original");

const dec = new TextDecoder("utf-8");
const editedParts = new Set(report.filter(r => r.changed).map(r => "word/" + r.part));
const bytesEqual = (x, y) => x.length === y.length && x.every((v, i) => v === y[i]);

// Every part we did NOT edit must be byte-for-byte identical.
let untouchedOk = true, untouchedCount = 0;
for (const name of Object.keys(A)) {
  if (editedParts.has(name)) continue;
  untouchedCount++;
  if (!bytesEqual(A[name], B[name])) { untouchedOk = false; console.log("    differs: " + name); }
}
ok(untouchedOk, `all ${untouchedCount} unedited parts are byte-for-byte identical`);

// Edited parts: identical everywhere EXCEPT inside bookmark spans.
let outsideOk = true;
for (const name of editedParts) {
  if (E.blankBookmarkSpans(dec.decode(A[name])) !== E.blankBookmarkSpans(dec.decode(B[name]))) {
    outsideOk = false; console.log("    content outside bookmark spans changed in " + name);
  }
}
ok(outsideOk, "edited parts changed ONLY inside bookmark spans (nothing else moved)");

// Marker count preserved (we replace content, never delete the bookmark).
const countStarts = (s) => (s.match(/<w:bookmarkStart\b/g) || []).length;
let markersOk = true;
for (const name of editedParts) {
  if (countStarts(dec.decode(A[name])) !== countStarts(dec.decode(B[name]))) markersOk = false;
}
ok(markersOk, "bookmarkStart markers preserved in edited parts");

// Values present + escaping + line breaks.
const docB = dec.decode(B["word/document.xml"]);
ok(docB.includes("Jane A. Veteran-Smith"), "new veteran name present in document.xml");
ok(docB.includes("R&amp;D &lt;notes&gt;"), "XML-special chars escaped (& < >)");
ok(!/Updated body with R&D <notes>/.test(docB), "no raw unescaped special chars leaked");
ok(docB.includes("<w:br/>"), "multi-line address produced <w:br/> breaks");
ok(docB.includes("500 Oak Ave") && docB.includes("Metropolis, ST 11111"), "all address lines present");
ok(!docB.includes("John Q. Veteran"), "old placeholder text was replaced");

console.log(failures ? `\n${failures} FAILURE(S)` : "\nALL GREEN ✓");
process.exit(failures ? 1 : 0);
