import requests
import csv

url = "https://api.crossref.org/works"

cursor = "*"
rows = 1000

queries = [
    "wearable",
    "on-body",
    "biosensing",
    "activity sensing"
]


with open("papers.csv", "w", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)
    writer.writerow(["Title", "Venue", "Year", "DOI"])

        print(f"querying:{query}")
        while True:
            params = {
            "query.bibliographic": query,
            "filter": "from-pub-date:2022-01-01,until-pub-date:2025-12-31",
            "rows": rows,
            "cursor": cursor
            }

            res = requests.get(url, params=params)
            data = res.json()

            items = data["message"]["items"]
            if not items:
                break

            for item in items:
                title = item.get("title", [""])[0]
                venue_list = item.get("container-title", [])
                doi = item.get("DOI", "")

                venue_str = venue_list[0] if venue_list else ""

                date_parts = item.get("issued", {}).get("date-parts", [[None]])
                year = date_parts[0][0]

                writer.writerow([title, venue_str, year, doi])
        
            cursor = data["message"]["next-cursor"]
