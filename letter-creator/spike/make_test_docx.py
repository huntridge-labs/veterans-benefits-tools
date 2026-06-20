"""De-risk spike fixture generator.

Builds a realistic, DEFLATE-compressed Word .docx that mimics a VA
development/notification letter: a letterhead in the header, styled body
paragraphs, and a spread of BM_* bookmarks (some in the dictionary, one not,
plus a header bookmark and Word's own _GoBack). The point is to exercise the
spike's pure-JS inflate + bookmark detection against a *real* Word package,
not a hand-rolled STORE-method zip.

Run:  python make_test_docx.py
Out:  sample-letter.docx
"""
import os
import zipfile
from docx import Document
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "sample-letter.docx")

# Bookmarks we expect the spike to detect, with where they live.
# (name, location) — location is just for our own assertion notes.
BODY_BOOKMARKS = [
    "BM_Today",
    "BM_VetAddress",
    "BM_Salutation",
    "BM_FullVetName",
    "BM_VeteranFile",
    "BM_VetSSN",
    "BM_Body",
    "BM_NotInDictionary",   # deliberately unknown -> should show as "unknown"
]
HEADER_BOOKMARKS = ["BM_RO_Name"]


def add_bookmark(paragraph, name, bid, text):
    """Wrap `text` in a w:bookmarkStart/End pair named `name`."""
    start = OxmlElement("w:bookmarkStart")
    start.set(qn("w:id"), str(bid))
    start.set(qn("w:name"), name)
    end = OxmlElement("w:bookmarkEnd")
    end.set(qn("w:id"), str(bid))
    run = paragraph.add_run(text)
    run._r.addprevious(start)
    run._r.addnext(end)


def main():
    doc = Document()
    bid = 0

    # --- Header / letterhead (tests header*.xml scanning) ---
    sec = doc.sections[0]
    header = sec.header
    header.is_linked_to_previous = False
    hp = header.paragraphs[0]
    r = hp.add_run("DEPARTMENT OF VETERANS AFFAIRS")
    r.bold = True
    hp2 = header.add_paragraph()
    hp2.add_run("In Reply Refer To: ")
    add_bookmark(hp2, "BM_RO_Name", bid, "Regional Office Name")
    bid += 1

    # --- Body (tests document.xml scanning) ---
    p = doc.add_paragraph()
    add_bookmark(p, "BM_Today", bid, "January 1, 2026"); bid += 1

    p = doc.add_paragraph()
    add_bookmark(p, "BM_VetAddress", bid, "123 Main St\nAnytown, ST 00000"); bid += 1

    p = doc.add_paragraph()
    p.add_run("Dear ")
    add_bookmark(p, "BM_Salutation", bid, "Mr."); bid += 1
    p.add_run(" ")
    add_bookmark(p, "BM_FullVetName", bid, "John Q. Veteran"); bid += 1
    p.add_run(":")

    p = doc.add_paragraph()
    p.add_run("File Number: ")
    add_bookmark(p, "BM_VeteranFile", bid, "00 000 000"); bid += 1
    p.add_run("   SSN: ")
    add_bookmark(p, "BM_VetSSN", bid, "000-00-0000"); bid += 1

    p = doc.add_paragraph()
    add_bookmark(p, "BM_Body", bid, "We received your claim and need additional information."); bid += 1

    p = doc.add_paragraph()
    p.add_run("Custom office slot: ")
    add_bookmark(p, "BM_NotInDictionary", bid, "(local field)"); bid += 1

    doc.save(OUT)

    # --- Verify it actually DEFLATE-compressed the parts (method 8) ---
    expected = set(BODY_BOOKMARKS) | set(HEADER_BOOKMARKS)
    with zipfile.ZipFile(OUT) as z:
        methods = {i.filename: i.compress_type for i in z.infolist()}
    doc_method = methods.get("word/document.xml")
    print(f"wrote {OUT} ({os.path.getsize(OUT)} bytes)")
    print(f"word/document.xml compress_type = {doc_method} "
          f"({'DEFLATE' if doc_method == zipfile.ZIP_DEFLATED else 'STORE'})")
    print(f"entries: {len(methods)}  deflated: "
          f"{sum(1 for m in methods.values() if m == zipfile.ZIP_DEFLATED)}")
    print(f"expected bookmarks ({len(expected)}): {sorted(expected)}")
    if doc_method != zipfile.ZIP_DEFLATED:
        raise SystemExit("FAIL: document.xml is not DEFLATE-compressed; "
                         "spike would not exercise inflate")


if __name__ == "__main__":
    main()
