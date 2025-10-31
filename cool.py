from playwright.sync_api import sync_playwright
import csv
from datetime import date, timedelta
from concurrent.futures import ThreadPoolExecutor, as_completed
import time

START_DATE = date(1991, 1, 7)
END_DATE = date.today()
BASE_URL = "https://www.gocomics.com/bignate/{:%Y/%m/%d}"
THREADS = 8  # you can tune this based on your CPU/network

def scrape_range(p, start_date, end_date):
    """Scrape a range of dates in one browser context"""
    results = []
    browser = p.firefox.launch(headless=True)
    page = browser.new_page()
    cur = start_date
    while cur <= end_date:
        page_url = BASE_URL.format(cur)
        try:
            page.goto(page_url, timeout=60000)
            page.wait_for_timeout(2000)
            img = page.query_selector("img[src*='featureassets.gocomics.com/assets/']")
            if img:
                src = img.get_attribute("src")
                print(f"[{cur}] ✅ {src}")
                results.append([cur.isoformat(), page_url, src])
            else:
                print(f"[{cur}]  No image found")
        except Exception as e:
            print(f"[{cur}] Error: {e}")
        cur += timedelta(days=1)
        time.sleep(0.2)
    browser.close()
    return results

def daterange_chunks(start, end, chunks):
    total_days = (end - start).days + 1
    chunk_size = total_days // chunks
    dates = []
    cur = start
    for i in range(chunks):
        chunk_end = min(end, cur + timedelta(days=chunk_size - 1))
        dates.append((cur, chunk_end))
        cur = chunk_end + timedelta(days=1)
    return dates

def main():
    with sync_playwright() as p:
        ranges = daterange_chunks(START_DATE, END_DATE, THREADS)
        all_results = []
        with ThreadPoolExecutor(max_workers=THREADS) as executor:
            futures = [executor.submit(scrape_range, p, s, e) for s, e in ranges]
            for f in as_completed(futures):
                all_results.extend(f.result())

        all_results.sort(key=lambda r: r[0])
        with open("bignate_urls.csv", "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["date", "page_url", "image_url"])
            writer.writerows(all_results)
    print("✅ Done! Saved to bignate_urls.csv")

if __name__ == "__main__":
    main()
