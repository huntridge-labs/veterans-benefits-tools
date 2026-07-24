"""Word-compatibility check for the filled docx (run after verify-write.mjs).

Opening with python-docx is a strict OOXML parse: if our STORE-zip + edited
document.xml were malformed, this throws. We then confirm the new values are
present, the old placeholders are gone, the bookmarks survived, and the parts
we didn't touch are byte-identical to the original.

Run:  python verify-write.py
"""
import os
import sys
import zipfile
from docx import Document

HERE = os.path.dirname(os.path.abspath(__file__))
ORIG = os.path.join(HERE, "sample-letter.docx")
FILLED = os.path.join(HERE, "filled.docx")

fails = 0


def ok(cond, msg):
    global fails
    print(("  PASS " if cond else "  FAIL ") + msg)
    if not cond:
        fails += 1


if not os.path.exists(FILLED):
    sys.exit("filled.docx not found — run `node verify-write.mjs` first")

# 1. Strict parse (also reads headers).
doc = Document(FILLED)
ok(True, "python-docx opened filled.docx (valid OOXML package)")

# Gather all text: body + every header.
texts = [p.text for p in doc.paragraphs]
for sec in doc.sections:
    texts += [p.text for p in sec.header.paragraphs]
all_text = "\n".join(texts)

ok("Jane A. Veteran-Smith" in all_text, "new veteran name present")
ok("Springfield Regional Office" in all_text, "new header value (BM_RO_Name) present")
ok("Ms." in all_text, "new salutation present")
ok("John Q. Veteran" not in all_text, "old placeholder text gone")

# Special chars round-trip back to literal text via the parser.
raw_doc = zipfile.ZipFile(FILLED).read("word/document.xml").decode("utf-8")
ok("R&amp;D &lt;notes&gt;" in raw_doc, "special chars stored escaped in XML")
ok("R&D <notes>" in all_text, "special chars decode back to literal text")
ok("<w:br/>" in raw_doc, "multi-line address uses <w:br/>")
for line in ("500 Oak Ave", "Suite 12", "Metropolis, ST 11111"):
    ok(line in raw_doc, f"address line present: {line!r}")

# Bookmarks survived.
orig_doc = zipfile.ZipFile(ORIG).read("word/document.xml").decode("utf-8")
ok(raw_doc.count("<w:bookmarkStart") == orig_doc.count("<w:bookmarkStart"),
   "bookmarkStart count unchanged vs original")

# Untouched parts identical (spot-check styles + content types).
zo, zf = zipfile.ZipFile(ORIG), zipfile.ZipFile(FILLED)
for part in ("word/styles.xml", "[Content_Types].xml"):
    if part in zo.namelist():
        ok(zo.read(part) == zf.read(part), f"unedited part identical: {part}")

print(f"\n{fails} FAILURE(S)" if fails else "\nALL GREEN")
sys.exit(1 if fails else 0)
