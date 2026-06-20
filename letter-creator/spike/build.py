"""Bake the field dictionary into the spike HTML.

Reads the extracted Bookmarks sheet, builds a {name: {label, arrayId}} map,
and substitutes it for the __DICTIONARY_JSON__ token in the template, producing
a single self-contained docx-bookmark-spike.html.

Run:  python build.py
"""
import os
import re
import csv
import json

HERE = os.path.dirname(os.path.abspath(__file__))
CSV = os.path.join(HERE, "..", "..", ".tmp_letter_extract", "sheets", "Bookmarks.csv")
TEMPLATE = os.path.join(HERE, "docx-bookmark-spike.template.html")
OUT = os.path.join(HERE, "docx-bookmark-spike.html")
TOKEN = "__DICTIONARY_JSON__"

# Allowed vocabularies — verify-dict.mjs asserts every entry stays inside these.
WIDGETS = {"date", "salutation", "branch", "ssn", "filenumber",
           "number", "fragment", "multiline", "text"}
CATEGORIES = {"Veteran", "Addressee", "Dates", "Letter"}


def clean_label(raw):
    """'<Veteran_Full_Name>' -> 'Veteran Full Name'."""
    s = (raw or "").strip().strip("<>").strip()
    return s.replace("_", " ")


def classify(name, label):
    """First-pass curated widget/category/validator for a BM_ bookmark.

    Heuristic by name; meant to be hand-tuned over time. verify-dict.mjs prints
    the full assignment + distribution so it can be reviewed.
    """
    low = name.lower()

    # --- widget + validator ---
    if re.search(r"missinginfo", low):
        widget, validator = "fragment", None          # dev-paragraph slots (step 4)
    elif re.search(r"date|_dt\b|dt$|today|\beod\b|\brad\b|dob", low):
        widget, validator = "date", "date"
    elif re.search(r"salutation|prefix|\bsal\b", low):
        widget, validator = "salutation", None
    elif re.search(r"branch", low):
        widget, validator = "branch", None
    elif re.search(r"ssn", low):
        widget, validator = "ssn", "ssn"
    elif re.search(r"file(_)?number|veteranfile|vetfile|foreignnumber|\bfile\b", low):
        widget, validator = "filenumber", "filenumber"
    elif re.search(r"amount|percent|\bdays\b|number|\bnum\b|phone|fiscal|year|table", low):
        widget, validator = "number", None
    elif re.search(r"address|header|para|paragraph|intro|body|reason|notification|"
                   r"bullets|list|description|language|\blang\b|text|contention|"
                   r"enclosure|introduction|records|exclusion|withheld|response|"
                   r"limitations|status|action", low):
        widget, validator = "multiline", None
    else:
        widget, validator = "text", None

    # --- category (grouping panel) ---
    if re.search(r"vet|veteran|claimant|ssn|file|dob|branch|\beod\b|\brad\b|gender|"
                 r"character|service|incarc", low):
        category = "Veteran"
    elif re.search(r"poa|attorney|custodian|apportion|address|salutation|agency|bank|"
                   r"federal|institution|congr|cngrs|third|dod|recordsholder", low):
        category = "Addressee"
    elif widget == "date":
        category = "Dates"
    else:
        category = "Letter"

    return widget, category, validator


def build_dict():
    out = {}
    with open(CSV, encoding="utf-8") as f:
        reader = csv.reader(f)
        next(reader, None)  # header
        for row in reader:
            if not row:
                continue
            name = (row[0] or "").strip()
            if not name or not name.startswith(("BM_", "PM_")):
                continue
            label = clean_label(row[2] if len(row) > 2 else "")
            array_id = (row[3] if len(row) > 3 else "").strip()
            widget, category, validator = classify(name, label)
            entry = {"label": label, "arrayId": array_id,
                     "widget": widget, "category": category}
            if validator:
                entry["validator"] = validator
            out[name] = entry
    return out


def main():
    d = build_dict()
    with open(TEMPLATE, encoding="utf-8") as f:
        html = f.read()
    if TOKEN not in html:
        raise SystemExit(f"FAIL: token {TOKEN} not found in template")
    html = html.replace(TOKEN, json.dumps(d, ensure_ascii=False))
    with open(OUT, "w", encoding="utf-8", newline="\n") as f:
        f.write(html)
    print(f"baked {len(d)} dictionary entries -> {OUT} ({os.path.getsize(OUT)} bytes)")


if __name__ == "__main__":
    main()
