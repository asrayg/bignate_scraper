from playwright.sync_api import sync_playwright
import csv
from datetime import date, timedelta
import time

START_DATE = date(1991, 1, 7)
END_DATE = date.today()
BASE_URL = "https://www.gocomics.com/bignate/{:%Y/%m/%d}"

def main():
    with sync_playwright() as p:
        browser = p.firefox.launch(headless=True)
        page = browser.new_page()

        with open("bignate_urls.csv", "a", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            if f.tell() == 0:
                writer.writerow(["date", "page_url", "image_url"])

            cur = START_DATE
            while cur <= END_DATE:
                page_url = BASE_URL.format(cur)
                try:
                    page.goto(page_url, timeout=60000)
                    page.wait_for_timeout(2000)
                    img = page.query_selector("img[src*='featureassets.gocomics.com/assets/']")
                    if img:
                        src = img.get_attribute("src")
                        print(f"[{cur}] {src}", flush=True)
                        writer.writerow([cur.isoformat(), page_url, src])
                    else:
                        print(f"[{cur}]  No image found", flush=True)
                except Exception as e:
                    print(f"[{cur}] Error: {e}", flush=True)
                    try:
                        browser.close()
                    except:
                        pass
                    browser = p.firefox.launch(headless=True)
                    page = browser.new_page()
                cur += timedelta(days=1)
                time.sleep(0.5)

        browser.close()
    print("Done! Saved to bignate_urls.csv", flush=True)

if __name__ == "__main__":
    main()
