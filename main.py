import requests, csv
from bs4 import BeautifulSoup
from datetime import date, timedelta

START_DATE = date(1991, 1, 7)
END_DATE = date.today()
BASE_URL = "https://www.gocomics.com/bignate/{:%Y/%m/%d}"

with open("bignate_urls.csv", "w", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)
    writer.writerow(["date", "page_url", "image_url"])
    cur = START_DATE
    while cur <= END_DATE:
        page_url = BASE_URL.format(cur)
        try:
            r = requests.get(page_url, timeout=20)
            soup = BeautifulSoup(r.text, "html.parser")
            img = soup.select_one("img[src*='featureassets.gocomics.com/assets/']")
            src = img["src"] if img else ""
            print(f"[{cur}] {src or 'No image found'}", flush=True)
            writer.writerow([cur.isoformat(), page_url, src])
        except Exception as e:
            print(f"[{cur}] Error: {e}", flush=True)
        cur += timedelta(days=1)
