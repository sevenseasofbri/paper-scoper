import csv

INPUT_FILE = "papers_abs_fixed.csv"
OUTPUT_FILE = "filtered_papers.csv"

WEARABLE_KEYWORD = ["wearable", "on-body"]

DOMAIN_KEYWORDS = [
    "wrist-worn", "smartwatch",
    "fitness tracker", "biosensing", "physiological",
    "biosignal", "heart rate", "ecg", "ppg", "eda",
    "skin conductance", "activity sensing", "imu",
    "accelerometer"
]



EXCLUDE_KEYWORDS = [
    "systematic review", "literature review",
    "meta-analysis", "survey paper"
]


def classify(text):
    text = (text or "").lower()

    # scores
    wearable_score = sum(k in text for k in WEARABLE_KEYWORD) 
    domain_score = sum(k in text for k in DOMAIN_KEYWORDS)
    exclude = any(k in text for k in EXCLUDE_KEYWORDS)

    if exclude:
        return "Exclude"

    # must be somewhat relevant to domain
    if wearable_score >=1 and domain_score >= 1: 
        return "Hardware"

    else:
        return "Other"


# counters
counts = {
    "Hardware": 0,
    "Both": 0,
    "Other": 0,
    "Exclude": 0
}

with open(INPUT_FILE, newline="", encoding="utf-8") as infile, \
     open(OUTPUT_FILE, "w", newline="", encoding="utf-8") as outfile:

    reader = csv.DictReader(infile)

    # clean headers
    reader.fieldnames = [h.strip() for h in reader.fieldnames]

    fieldnames = reader.fieldnames + ["Category"]
    writer = csv.DictWriter(outfile, fieldnames=fieldnames)
    writer.writeheader()

    for i, row in enumerate(reader):
        # clean row
        row = {k.strip(): (v.strip() if v else "") for k, v in row.items()}

        abstract = row.get("Abstract", "")

        category = classify(abstract)
        counts[category] += 1

        row["Category"] = category

        
        if category in ["Hardware", "Both"]: 
            writer.writerow(row)

        if i % 50 == 0:
            print(f"Processed {i} papers...")

# print stats
print("\n=== SUMMARY ===")
for k, v in counts.items():
    print(f"{k}: {v}")