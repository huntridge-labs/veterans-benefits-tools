"""Build letter-creator.html by baking the extracted VA reference data into the
template. Mirrors cod-wizard's single-file philosophy: the committed .html is the
self-contained deliverable; this script + the (gitignored) extracted sources are
how it's regenerated.

Sources (all under ../.tmp_letter_extract/, gitignored):
  sheets/Bookmarks.csv     -> 327-entry bookmark dictionary (+ widget/category/validator/options)
  sheets/OptionLists.json  -> authentic dropdown option lists
  sheets/Fragments.csv     -> 18 dev-paragraph fragments
  sheets/LetterCatalog.csv -> 178-letter catalog (reference)

Run:  python build.py
"""
import os
import re
import csv
import json

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "..", ".tmp_letter_extract", "sheets")
TEMPLATE = os.path.join(HERE, "letter-creator.template.html")
OUT = os.path.join(HERE, "letter-creator.html")

WIDGETS = {"date", "select", "ssn", "filenumber", "number", "fragment", "multiline", "text"}
CATEGORIES = {"Veteran", "Addressee", "Dates", "Letter"}


def clean_label(raw):
    return (raw or "").strip().strip("<>").strip().replace("_", " ")


def classify(name):
    """Widget / category / validator / options for a bookmark (first-pass,
    hand-tunable). `options` keys into the bundled OptionLists when widget=select."""
    low = name.lower()
    widget = validator = options = None

    if re.search(r"missinginfo", low):
        widget = "fragment"
    elif re.search(r"salutation|prefix|\bsal\b", low):
        widget, options = "select", "prefix"
    elif re.search(r"branch", low):
        widget, options = "select", "branch"
    elif re.search(r"hlrorsupp", low):
        widget, options = "select", "rampLane"
    elif re.search(r"percent", low):
        widget, options = "select", "percent"
    elif low == "bm_mediatype":
        widget, options = "select", "media"
    elif re.search(r"rmc_?records", low):
        widget, options = "select", "rmcRecords"
    elif re.search(r"date|_dt\b|dt$|today|\beod\b|\brad\b|dob", low):
        widget, validator = "date", "date"
    elif re.search(r"ssn", low):
        widget, validator = "ssn", "ssn"
    elif re.search(r"file(_)?number|veteranfile|vetfile|foreignnumber|\bfile\b", low):
        widget, validator = "filenumber", "filenumber"
    elif re.search(r"amount|\bdays\b|number|\bnum\b|phone|fiscal|year|table", low):
        widget = "number"
    elif re.search(r"address|header|para|paragraph|intro|body|reason|notification|"
                   r"bullets|list|description|language|\blang\b|text|contention|"
                   r"enclosure|introduction|records|exclusion|withheld|response|"
                   r"limitations|status|action", low):
        widget = "multiline"
    else:
        widget = "text"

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

    return widget, category, validator, options


def build_dictionary():
    out = {}
    with open(os.path.join(SRC, "Bookmarks.csv"), encoding="utf-8") as f:
        rd = csv.reader(f)
        next(rd, None)
        for row in rd:
            if not row:
                continue
            name = (row[0] or "").strip()
            if not name or not name.startswith(("BM_", "PM_")):
                continue
            widget, category, validator, options = classify(name)
            e = {"label": clean_label(row[2] if len(row) > 2 else ""),
                 "widget": widget, "category": category}
            if validator:
                e["validator"] = validator
            if options:
                e["options"] = options
            out[name] = e
    return out


def build_options():
    with open(os.path.join(SRC, "OptionLists.json"), encoding="utf-8") as f:
        return json.load(f)


def build_fragments():
    out = []
    with open(os.path.join(SRC, "Fragments.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            name = (r.get("Fragment_Name") or "").strip()
            if not name:
                continue
            out.append({
                "name": name,
                "type": (r.get("Type") or "").strip(),
                "description": (r.get("Description") or "").strip(),
                "text": (r.get("Generated_Text") or "").strip(),
                "form": (r.get("Form") or "").strip(),
            })
    return out


def build_catalog():
    out = []
    with open(os.path.join(SRC, "LetterCatalog.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            name = (r.get("Linked_Letter_Name") or "").strip()
            area = (r.get("Linked_Letter_Area") or "").strip()
            if not name or not area:
                continue
            if (r.get("Retired") or "").strip().lower() == "true":
                continue
            out.append({
                "name": name, "area": area,
                "file": (r.get("File_Name") or "").strip(),
                "enclosures": (r.get("Enclosures") or "").strip(),
                "vet": (r.get("Veteran_Claimant_Letter") or "").strip().lower() == "true",
            })
    return out


def main():
    data = {
        "__DICTIONARY_JSON__": build_dictionary(),
        "__OPTIONS_JSON__": build_options(),
        "__FRAGMENTS_JSON__": build_fragments(),
        "__CATALOG_JSON__": build_catalog(),
    }
    with open(TEMPLATE, encoding="utf-8") as f:
        html = f.read()
    for token, obj in data.items():
        if token not in html:
            raise SystemExit(f"FAIL: token {token} not in template")
        html = html.replace(token, json.dumps(obj, ensure_ascii=False))
    with open(OUT, "w", encoding="utf-8", newline="\n") as f:
        f.write(html)
    print(f"built {OUT} ({os.path.getsize(OUT):,} bytes)")
    print(f"  dictionary: {len(data['__DICTIONARY_JSON__'])} bookmarks")
    print(f"  options:    {len(data['__OPTIONS_JSON__'])} lists")
    print(f"  fragments:  {len(data['__FRAGMENTS_JSON__'])}")
    print(f"  catalog:    {len(data['__CATALOG_JSON__'])} letters")


if __name__ == "__main__":
    main()
