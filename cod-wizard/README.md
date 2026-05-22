# COD Wizard

A single-file, offline job aid for VBA reviewers preparing **Character of Discharge** determinations under 38 CFR § 3.12, 38 CFR § 3.354, and M21-1.

> Part of [Huntridge Labs · Veterans Benefits Tools](../README.md).

## What it does

Walks the reviewer through:

1. **FSM identification** and issuing office (regional office letterhead, signature block).
2. **Periods of service** from the DD-214, including the character on Block 24.
3. **Statutory bars** under § 3.12(c)(1)–(6).
4. **AWOL 180+ compelling-circumstances** analysis under § 3.12(c)(6), when applicable — the step auto-hides when AWOL 180+ is not checked, auto-reveals when it is.
5. **Regulatory bars** under § 3.12(d)(1)–(4).
6. **Insanity exception** under § 3.354 — only required when a bar has been identified.
7. **Evidence of record** — itemized list rendered into the memo's bulleted EVIDENCE section.
8. **Review & generate** — auto-applied determination with citations, reviewer Reasons-and-Bases narrative (with a reusable template library), live memo preview, and export.

The output is a Word `.docx` Administrative Decision memorandum matching the M21-1 structure (ISSUE → PERIOD(S) OF SERVICE → EVIDENCE → PERTINENT LAWS AND REGULATIONS → DECISION → REASONS AND BASES). PDF export via the browser print dialog is also available.

## Running it

```text
Download cod-wizard.html → double-click → use.
```

No install. No admin rights. No network. Tested on Microsoft Edge and Google Chrome on Windows GFE.

## Security posture

| Property | Implementation |
|---|---|
| **Network** | CSP `default-src 'none'`, `connect-src 'none'`, `form-action 'none'`, `base-uri 'none'`. No `'unsafe-eval'`. Inline CSS/JS only — necessary for a single-file deliverable. |
| **External assets** | None. All CSS, JS, brand textures, and the Huntridge mark are inlined as data URIs. |
| **Veteran PII persistence** | None. Case state lives only in JS memory; explicit **Save draft** writes a local JSON file the user names and places. The `beforeunload` warning guards against accidental tab close with unsaved data. |
| **Reviewer-owned persistence** | Reviewer **name / title / regional office** and reusable Reasons-and-Bases **templates** persist to `localStorage` under two allow-listed keys (`cod-wizard.profile.v1`, `cod-wizard.templates.v1`). Both are audited by the L4 test layer (no veteran tokens may appear in either blob). |
| **Output** | Hand-rolled OOXML + STORE-method ZIP for `.docx` (no bundled library). PDF via the browser print dialog (no PDF library). Both download via the standard browser flow to a location the user chooses. |

The full security narrative lives in the comment block at the top of [`cod-wizard.html`](./cod-wizard.html) — hand it to IT / ISO as the audit artifact.

## Running the tests

Open `cod-wizard.html?test=1` in any browser. The wizard never paints — a results panel renders instead. Roughly 40 assertions across four layers:

- **L1 — Determination engine**: every statutory bar individually, every regulatory bar individually, AWOL 180+ with and without compelling-circumstances, statutory + regulatory combined, insanity override (insane → eligible; not insane → preserved).
- **L2 — Memo composition + `.docx` round-trip**: every required section present, letterhead carries FSM name + file number, date formatter produces VA's MM/DD/YYYY, generated blob starts with PK signature, parses as a valid ZIP back, every entry's CRC32 verifies, `document.xml` parses with `DOMParser` and contains the expected content.
- **L3 — Wizard navigation**: `skipIf` correctly toggles the compelling-circumstances step, validators on each step reject empty / reversed-date / contradictory inputs.
- **L4 — Security posture**: CSP directives present and correctly configured, no unexpected remote URLs in source (XML namespace URIs and documented user-clickable links are allow-listed), `localStorage` audit confirms only allow-listed keys exist and that neither contains veteran tokens.

The L4 `localStorage` audit snapshots and restores any pre-existing keys, so running the tests does not wipe a real reviewer's profile.

## Decision logic reference

The wizard ships with a built-in **Decision Logic Reference** tab covering the full 38 CFR § 3.12 decision flow as a visual flowchart, the outcome matrix (every combination of bar status × insanity finding that the engine recognizes), and six worked scenarios. Open `cod-wizard.html?view=reference` for a fresh browser tab into it.

The reference is **the canonical specification** for what the engine does. The L1 tests assert against the same matrix — single source of truth.

## Project structure

```text
cod-wizard/
├── README.md          ← you are here
└── cod-wizard.html    ← the entire tool, ~700 KB single file
```

The single-file constraint is deliberate. Reviews are easier (one file to audit), distribution is trivial (attach it to an email), and locked-down GFE will run it without an exception request.

## Contributing

Before opening a PR:

- Run the embedded test harness (`?test=1`). Every assertion must be green.
- If you change a rule in the determination engine in `cod-wizard.html`, **also** update the Outcome Matrix and Worked Scenarios in the Decision Logic Reference tab — they are the documentation-as-spec.
- Keep the strict Content-Security-Policy intact. If your change appears to require a CSP relaxation, the PR description must justify it; the L4 tests will catch most regressions automatically.

## License

[PolyForm Noncommercial 1.0.0](https://polyformproject.org/licenses/noncommercial/1.0.0/). See [`LICENSE`](../LICENSE) in the repo root.

Free for U.S. government use, research, education, personal use, and nonprofit work. Commercial use requires written permission from Huntridge Labs LLC.

## Disclaimer

COD Wizard is a job aid. It is **not** a system of record, is **not** produced or endorsed by the U.S. Department of Veterans Affairs, and does **not** substitute for the reviewer's independent application of the controlling statutes, regulations, and manuals. The reviewer remains responsible for the determination.

---

Copyright © 2026 Huntridge Labs LLC · Licensed PolyForm Noncommercial 1.0.0
