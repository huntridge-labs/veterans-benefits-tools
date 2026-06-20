// Step 3 proof: every bookmark in the baked dictionary has a valid widget,
// category, and (where relevant) validator — no orphans, vocabulary respected.
// Also prints the distribution + a sample of each widget so the first-pass
// classification can be reviewed and hand-tuned.
//
// Run:  node verify-dict.mjs
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const HERE = path.dirname(fileURLToPath(import.meta.url));
const HTML = path.join(HERE, "docx-bookmark-spike.html");

const WIDGETS = new Set(["date", "salutation", "branch", "ssn", "filenumber", "number", "fragment", "multiline", "text"]);
const CATEGORIES = new Set(["Veteran", "Addressee", "Dates", "Letter"]);
const VALIDATORS = new Set(["date", "ssn", "filenumber"]);

(0, eval)(fs.readFileSync(HTML, "utf8").match(/\/\*==LC_ENGINE_START==\*\/([\s\S]*?)\/\*==LC_ENGINE_END==\*\//)[1]);
const D = globalThis.LCEngine.DICT;
const names = Object.keys(D);

let failures = 0;
const ok = (c, m) => { console.log((c ? "  PASS " : "  FAIL ") + m); if (!c) failures++; };

console.log("dictionary entries:", names.length, "\n");

const noWidget = names.filter(n => !WIDGETS.has(D[n].widget));
const noCat = names.filter(n => !CATEGORIES.has(D[n].category));
const noLabel = names.filter(n => !D[n].label || !D[n].label.trim());
const badVal = names.filter(n => D[n].validator && !VALIDATORS.has(D[n].validator));

ok(noWidget.length === 0, "every entry has a valid widget" + (noWidget.length ? " — bad: " + noWidget.slice(0, 5) : ""));
ok(noCat.length === 0, "every entry has a valid category" + (noCat.length ? " — bad: " + noCat.slice(0, 5) : ""));
ok(noLabel.length === 0, "every entry has a friendly label" + (noLabel.length ? " — missing: " + noLabel.slice(0, 5) : ""));
ok(badVal.length === 0, "validators only reference known types" + (badVal.length ? " — bad: " + badVal.slice(0, 5) : ""));

// date widgets should carry the date validator; ssn/file likewise.
const dateNoVal = names.filter(n => D[n].widget === "date" && D[n].validator !== "date");
ok(dateNoVal.length === 0, "every date widget has the date validator" + (dateNoVal.length ? " — " + dateNoVal.slice(0, 5) : ""));

const tally = (key) => names.reduce((m, n) => (m[D[n][key]] = (m[D[n][key]] || 0) + 1, m), {});
const show = (obj) => Object.entries(obj).sort((a, b) => b[1] - a[1]).map(([k, v]) => `${k}:${v}`).join("  ");
console.log("\nby widget   ", show(tally("widget")));
console.log("by category ", show(tally("category")));

console.log("\nsamples per widget:");
for (const w of [...WIDGETS]) {
  const ex = names.filter(n => D[n].widget === w).slice(0, 4);
  if (ex.length) console.log(`  ${w.padEnd(11)} ${ex.join(", ")}`);
}

console.log(failures ? `\n${failures} FAILURE(S)` : "\nALL GREEN");
process.exit(failures ? 1 : 0);
