# Veterans Benefits Tools

Open-source job aids for the U.S. Department of Veterans Affairs, by [Huntridge Labs](https://huntridgelabs.com).

## Why these tools exist

Veterans Benefits Administration (VBA) reviewers, RAA staff, and other VA personnel routinely build Word macros, Excel workbooks, and informal "shadow IT" tools to fill gaps in the official workflow. Those tools rarely survive IT review, can't be audited, and quietly accumulate PII risk.

This repo collects open, auditable replacements with three commitments baked in:

- **Single file. No install. No network.** Every tool is one self-contained HTML file that opens by double-click on locked-down GFE Windows. No npm, no node, no admin rights.
- **Auditable by design.** Strict `Content-Security-Policy`, no telemetry, no persistent storage of veteran data, every dependency inlined and reviewable in a single pass.
- **Reviewable rules.** The decision logic ships alongside a built-in reference document (the rules in plain English with an outcome matrix and worked scenarios) and an embedded test harness that runs in the browser.

## Tools

| Tool | Purpose | Folder | Status |
|---|---|---|---|
| **COD Wizard** | Character of Discharge determinations under 38 CFR § 3.12 and § 3.354 | [`cod-wizard/`](./cod-wizard/) | Released |
| **Letter Creator** | Bring-your-own-template mail-merge for VA development and notification letters | [`letter-creator/`](./letter-creator/) | Beta |

More to come.

## Using a tool

1. Open the tool's folder.
2. Download the `.html` file (right-click → Save link as…, or clone the repo).
3. Double-click the file. It opens in your default browser. That's the install.

Tested on Microsoft Edge and Google Chrome on Windows. No browser plugins required.

## Security posture

Every tool in this repo follows the same rules:

| Property | Implementation |
|---|---|
| Network | CSP `default-src 'none'` + `connect-src 'none'` blocks all `fetch`, `XHR`, `WebSocket`, `EventSource`, and `sendBeacon` calls |
| External assets | None. CSS, JS, images, fonts — all inlined |
| Veteran PII persistence | None. Case state lives only in memory; exports require an explicit click |
| Reviewer-owned persistence | Reviewer profile and reusable templates are stored locally and audited by the tool's own test harness |
| Output | Browser-native downloads only (`.docx` built in-browser, PDF via the browser print dialog) |

For each tool, the same posture is enforced by an embedded test harness — open the tool's HTML file with `?test=1` appended to the URL.

## License

Licensed under the **[PolyForm Noncommercial 1.0.0](https://polyformproject.org/licenses/noncommercial/1.0.0/)** license.

- **Free for noncommercial use**, including U.S. government use, research, education, personal use, and nonprofit work. PolyForm Noncommercial explicitly names government institutions as a permitted purpose regardless of funding.
- **Free to modify, fork, and redistribute** for those same noncommercial purposes — keep the LICENSE file and the required notice with any copy.
- **Commercial use requires written permission** from Huntridge Labs LLC — selling the software, selling access to it as a hosted service, or bundling it into a paid product. Reach out at [huntridgelabs.com](https://huntridgelabs.com).
- The license grants no warranty. Use at your own risk; the reviewer remains responsible for the determination.

See [`LICENSE`](./LICENSE) for the full text.

## Trademarks

"Huntridge Labs," the north-star device, and the tool names ("COD Wizard," and any future names introduced in this repo) are trademarks of Huntridge Labs LLC. The license grants **no** trademark rights — derivative works may not use these marks in a way likely to cause confusion or to suggest endorsement by Huntridge Labs LLC.

## Contributing

Issues and pull requests are welcome. Each tool has its own `README.md` with development and testing notes. Before opening a PR:

- Run the tool's embedded test harness (`<tool>.html?test=1`). All assertions must be green.
- If you change a rule in a decision engine, update the corresponding reference documentation in the same change — these tools treat the user-facing reference page as the documentation-as-spec.

## Disclaimer

These tools are job aids. They are **not** systems of record, are **not** produced or endorsed by the U.S. Department of Veterans Affairs, and do **not** substitute for the reviewer's independent application of the controlling statutes, regulations, and manuals. The reviewer remains responsible for any determination.

References to 38 U.S.C., 38 CFR, M21-1, the DD Form 214, and any other VA materials are references to public U.S. government materials and are not owned by Huntridge Labs LLC.

---

Copyright © 2026 Huntridge Labs LLC · Licensed PolyForm Noncommercial 1.0.0
