import asyncio
from playwright.async_api import async_playwright
import csv
from datetime import date, timedelta

START_DATE = date(1991, 1, 7)
END_DATE = date.today()
BASE_URL = "https://www.gocomics.com/bignate/{:%Y/%m/%d}"
CONCURRENCY = 8

async def fetch_image(playwright, cur_date):
    """Fetch single day's image URL"""
    page_url = BASE_URL.format(cur_date)
    try:
        browser = await playwright.firefox.launch(headless=True)
        page = await browser.new_page()
        await page.goto(page_url, timeout=60000)
        await page.wait_for_timeout(2000)
        img = await page.query_selector("img[src*='featureassets.gocomics.com/assets/']")
        src = await img.get_attribute("src") if img else None
        await browser.close()
        if src:
            print(f"[{cur_date}] {src}")
            return [cur_date.isoformat(), page_url, src]
        else:
            print(f"[{cur_date}] No image found")
            return None
    except Exception as e:
        print(f"[{cur_date}] Error: {e}")
        return None

async def main():
    async with async_playwright() as p:
        tasks = []
        cur = START_DATE
        while cur <= END_DATE:
            tasks.append(fetch_image(p, cur))
            cur += timedelta(days=1)

        results = []
        # process in batches to avoid overload
        for i in range(0, len(tasks), CONCURRENCY):
            batch = tasks[i:i + CONCURRENCY]
            batch_results = await asyncio.gather(*batch)
            results.extend([r for r in batch_results if r])

        with open("bignate_urls.csv", "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["date", "page_url", "image_url"])
            writer.writerows(results)
        print("Done! Saved to bignate_urls.csv")

if __name__ == "__main__":
    asyncio.run(main())
