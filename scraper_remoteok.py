"""
Fetches remote jobs from RemoteOK's free public API.
Filters for crypto/trading/quant/marketing roles.
"""
import requests

API_URL = "https://remoteok.com/api"

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                  "(KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
}

# Keywords to match against job title/tags/description
KEYWORD_GROUPS = {
    "Crypto/Trading/Quant": [
        "crypto", "trading", "trader", "quant", "quantitative",
        "defi", "web3", "blockchain analyst", "options"
    ],
    "Marketing/Meta Ads": [
        "meta ads", "facebook ads", "performance marketing",
        "growth marketing", "digital marketing", "paid social", "ppc"
    ],
}


def fetch_remoteok_jobs(limit_per_group=8):
    results = {label: [] for label in KEYWORD_GROUPS}
    try:
        resp = requests.get(API_URL, headers=HEADERS, timeout=15)
        resp.raise_for_status()
        jobs = resp.json()

        # First element is metadata, skip it
        jobs = [j for j in jobs if isinstance(j, dict) and j.get("position")]

        for job in jobs:
            title = (job.get("position") or "").lower()
            tags = " ".join(job.get("tags", [])).lower()
            description = (job.get("description") or "").lower()[:500]
            combined = f"{title} {tags} {description}"

            for label, keywords in KEYWORD_GROUPS.items():
                if len(results[label]) >= limit_per_group:
                    continue
                if any(kw in combined for kw in keywords):
                    results[label].append({
                        "title": job.get("position"),
                        "company": job.get("company", "—"),
                        "link": f"https://remoteok.com{job.get('url', '')}" if job.get("url", "").startswith("/") else job.get("url"),
                        "location": job.get("location", "Remote"),
                        "category": label,
                        "source": "RemoteOK",
                    })
    except Exception as e:
        print(f"[RemoteOK] Error: {e}")

    # Flatten
    all_jobs = []
    for label, jobs in results.items():
        all_jobs.extend(jobs)
    return all_jobs


if __name__ == "__main__":
    jobs = fetch_remoteok_jobs()
    for j in jobs:
        print(j)
