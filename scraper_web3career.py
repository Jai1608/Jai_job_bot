"""
Scrapes web3.career for crypto/trading/quant/marketing roles.
Free, no login needed.
"""
import requests
from bs4 import BeautifulSoup
import re

BASE_URL = "https://web3.career"

# Search terms mapped to web3.career filter tags
SEARCHES = [
    {"label": "Crypto/Quant/Trading", "url": f"{BASE_URL}/quant-jobs"},
    {"label": "Crypto Analyst", "url": f"{BASE_URL}/crypto-analyst-jobs"},
    {"label": "Marketing/Growth", "url": f"{BASE_URL}/marketing-jobs"},
    {"label": "Remote India", "url": f"{BASE_URL}/india-jobs"},
]

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                  "(KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
}


def fetch_jobs_for_search(search, limit=8):
    """Fetch and parse job listings for one search category."""
    jobs = []
    try:
        resp = requests.get(search["url"], headers=HEADERS, timeout=15)
        resp.raise_for_status()
        soup = BeautifulSoup(resp.text, "html.parser")

        # web3.career job rows are typically <tr> with class 'table_row'
        rows = soup.select("tr.table_row")[:limit]
        if not rows:
            # fallback selector pattern
            rows = soup.select("a.job-link")[:limit]

        for row in rows:
            title_el = row.select_one("h2, .job-title, td a")
            company_el = row.select_one(".job-company, .company_name")
            link_el = row.select_one("a[href]")

            title = title_el.get_text(strip=True) if title_el else None
            company = company_el.get_text(strip=True) if company_el else None
            link = link_el["href"] if link_el else None

            if link and not link.startswith("http"):
                link = BASE_URL + link

            if title and link:
                jobs.append({
                    "title": title,
                    "company": company or "—",
                    "link": link,
                    "category": search["label"],
                })
    except Exception as e:
        print(f"[web3.career] Error fetching {search['label']}: {e}")

    return jobs


def get_all_jobs():
    all_jobs = []
    for search in SEARCHES:
        all_jobs.extend(fetch_jobs_for_search(search))
    return all_jobs


if __name__ == "__main__":
    jobs = get_all_jobs()
    for j in jobs:
        print(j)
