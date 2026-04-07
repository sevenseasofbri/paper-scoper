import csv
import requests
import time
import re

INPUT_FILE = "papers_aggr.csv"
OUTPUT_FILE = "papers_with_abstracts.csv"

headers = {
    "User-Agent": "research-script"
}

def clean_abstract(raw):
    if not raw:
        return ""
    return re.sub(r"<.*?>", "", raw)

def get_abstract(doi):
    url = f"https://api.crossref.org/works/{doi}"
    try:
        res = requests.get(url, headers=headers, timeout=10)
        data = res.json()
        abstract = data["message"].get("abstract", "")
        return clean_abstract(abstract)
    except:
        return ""

with open(INPUT_FILE, newline="", encoding="utf-8") as infile, \
     open(OUTPUT_FILE, "w", newline="", encoding="utf-8") as outfile:

    reader = csv.DictReader(infile)

    
    reader.fieldnames = [h.strip() for h in reader.fieldnames]

    fieldnames = reader.fieldnames + ["Abstract"]
    writer = csv.DictWriter(outfile, fieldnames=fieldnames)
    writer.writeheader()

    for i, row in enumerate(reader):
        
        row = {k.strip(): v.strip() for k, v in row.items()}

        doi = row.get("DOI", "")

        abstract = get_abstract(doi) if doi else ""

        row["Abstract"] = abstract
        writer.writerow(row)

        print(f"{i}: {doi}")

        time.sleep(0.1)