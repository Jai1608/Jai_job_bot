"""
Jai Jobs Bot - Main runner
Pulls jobs from RemoteOK API + web3.career scrape (best-effort) + Google/LinkedIn
search links, formats into a daily digest, sends via Telegram.

Scheduled to run daily via GitHub Actions (see .github/workflows/daily-jobs.yml).
"""
import datetime
from scraper_remoteok import fetch_remoteok_jobs
from scraper_web3career import get_all_jobs as fetch_web3career_jobs
from search_links import get_google_jobs_links, get_linkedin_links
from telegram_sender import send_long_message


def escape_html(text):
    if not text:
        return ""
    return (text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;"))


def format_digest(remoteok_jobs, web3career_jobs, google_links, linkedin_links):
    today = datetime.date.today().strftime("%d %b %Y")
    lines = [f"<b>💼 Jai Jobs — Daily Digest ({today})</b>", ""]

    # Live listings section
    all_listed = remoteok_jobs + web3career_jobs
    if all_listed:
        lines.append("<b>🔴 Live Openings</b>")
        # group by category
        seen_categories = {}
        for job in all_listed:
            cat = job.get("category", "Other")
            seen_categories.setdefault(cat, []).append(job)

        for cat, jobs in seen_categories.items():
            lines.append(f"\n<b>{escape_html(cat)}</b>")
            for j in jobs[:6]:
                title = escape_html(j.get("title", "—"))
                company = escape_html(j.get("company", "—"))
                link = j.get("link", "")
                src = j.get("source", "web3.career")
                lines.append(f'• <a href="{link}">{title}</a> — {company} <i>({src})</i>')
    else:
        lines.append("<b>🔴 Live Openings</b>")
        lines.append("No live listings pulled today (sources may be down) — check search links below 👇")

    # Search links section (always works)
    lines.append("\n<b>🔎 Fresh Search Links (tap to check today's results)</b>")
    for l in google_links:
        lines.append(f'• <a href="{l["link"]}">{escape_html(l["label"])}</a>')
    for l in linkedin_links:
        lines.append(f'• <a href="{l["link"]}">{escape_html(l["label"])}</a>')

    lines.append("\n<i>— Jai Jobs Bot 🤖</i>")
    return "\n".join(lines)


def main():
    print("Fetching RemoteOK jobs...")
    remoteok_jobs = []
    try:
        remoteok_jobs = fetch_remoteok_jobs()
    except Exception as e:
        print(f"RemoteOK fetch failed entirely: {e}")

    print("Fetching web3.career jobs...")
    web3career_jobs = []
    try:
        web3career_jobs = fetch_web3career_jobs()
    except Exception as e:
        print(f"web3.career fetch failed entirely: {e}")

    print("Building search links...")
    google_links = get_google_jobs_links()
    linkedin_links = get_linkedin_links()

    print(f"RemoteOK: {len(remoteok_jobs)} jobs, web3.career: {len(web3career_jobs)} jobs")

    digest = format_digest(remoteok_jobs, web3career_jobs, google_links, linkedin_links)
    print("\n--- DIGEST PREVIEW ---\n")
    print(digest)
    print("\n--- SENDING ---\n")

    success = send_long_message(digest)
    print("Sent successfully." if success else "Send failed — check bot token/chat id.")


if __name__ == "__main__":
    main()
