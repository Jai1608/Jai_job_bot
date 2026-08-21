"""
Generates direct Google search links for job categories.
These never 'break' since they're just URLs - always shows fresh live results
when tapped. Used as a reliable fallback/supplement alongside API + scraped jobs.
"""
from urllib.parse import quote_plus

SEARCH_QUERIES = [
    {"label": "Crypto Quant/Analyst (Remote)", "query": "remote crypto quant analyst jobs India"},
    {"label": "Options Trading Analyst (Remote)", "query": "remote options trading analyst jobs India"},
    {"label": "Meta Ads / Performance Marketing (Remote)", "query": "remote Meta ads performance marketing jobs India"},
    {"label": "Crypto Data Analyst (Remote)", "query": "remote crypto data analyst jobs"},
]

# LinkedIn direct search links (manual check, not scraped)
LINKEDIN_QUERIES = [
    {"label": "LinkedIn: Crypto/Quant Remote", "query": "crypto quant analyst", "remote": True},
    {"label": "LinkedIn: Meta Ads Remote", "query": "meta ads performance marketing", "remote": True},
]


def get_google_jobs_links():
    links = []
    for item in SEARCH_QUERIES:
        url = f"https://www.google.com/search?q={quote_plus(item['query'])}&ibp=htl;jobs"
        links.append({"label": item["label"], "link": url})
    return links


def get_linkedin_links():
    links = []
    for item in LINKEDIN_QUERIES:
        base = "https://www.linkedin.com/jobs/search/?keywords=" + quote_plus(item["query"])
        if item.get("remote"):
            base += "&f_WT=2"  # remote filter
        links.append({"label": item["label"], "link": base})
    return links


if __name__ == "__main__":
    for l in get_google_jobs_links():
        print(l)
    for l in get_linkedin_links():
        print(l)
