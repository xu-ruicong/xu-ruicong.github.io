"""Refresh scholar.json from the public Google Scholar profile.

Run by .github/workflows/scholar.yml once a day. If Google Scholar refuses the
request (it sometimes shows a CAPTCHA to cloud servers), the script leaves
scholar.json unchanged, so the site keeps the last good numbers.

Every run leaves a one-line annotation on the public Actions run page saying
what happened (updated / no change / blocked). If Scholar has been blocked for
more than STALE_DAYS since the last good update, the run fails, so GitHub sends
the repository owner a failure e-mail.
"""
import datetime, json, os, pathlib, re, sys, time
import requests
from bs4 import BeautifulSoup

USER = "9OT8J_sAAAAJ"
URL = f"https://scholar.google.com/citations?hl=en&user={USER}"
OUT = pathlib.Path(__file__).resolve().parent.parent / "scholar.json"
STALE_DAYS = 14
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 14_0) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "en-US,en;q=0.9"}

def note(level, title, msg):
    """Annotation on the Actions run page plus a line in the job summary."""
    print(f"::{level} title={title}::{msg}")
    summ = os.environ.get("GITHUB_STEP_SUMMARY")
    if summ:
        with open(summ, "a") as f:
            f.write(f"**{title}**: {msg}\n")

def fetch():
    """Return the profile table cells and the parsed page, or (None, reason)."""
    reason = "unknown"
    for attempt in range(3):
        if attempt:
            time.sleep(30 * attempt)
        try:
            r = requests.get(URL, timeout=30, headers=HEADERS)
        except Exception as e:
            reason = f"request error: {e}"; continue
        if r.status_code != 200 or "/sorry/" in r.url:
            reason = f"HTTP {r.status_code} ({r.url[:60]})"; continue
        soup = BeautifulSoup(r.text, "html.parser")
        cells = [c.get_text(strip=True) for c in soup.select("#gsc_rsb_st td.gsc_rsb_std")]
        if len(cells) >= 6:
            return cells, soup
        reason = "profile table missing (CAPTCHA page or layout change)"
    return None, reason

def main():
    old = json.loads(OUT.read_text()) if OUT.exists() else {}
    cells, soup = fetch()
    if cells is None:
        last = old.get("updated", "unknown")
        try:
            age = (datetime.date.today() - datetime.date.fromisoformat(last)).days
        except ValueError:
            age = None
        msg = f"Google Scholar refused the request ({soup}). scholar.json kept as of {last}."
        if age is not None and age > STALE_DAYS:
            note("error", "Scholar stats stale", msg + f" The numbers have not changed for {age} days, so please check the site.")
            return 1
        note("warning", "Scholar blocked", msg)
        return 0
    n = [int(c.replace(",", "")) for c in cells[:6]]
    head = soup.select("#gsc_rsb_st th.gsc_rsb_sth")
    since = re.search(r"(\d{4})", head[-1].get_text()) if head else None
    def right(el):
        m = re.search(r"right:\s*(-?\d+)px", el.get("style", ""))
        return int(m.group(1)) if m else None
    spans = [(int(y.get_text()), right(y)) for y in soup.select(".gsc_g_t")]
    years = [y for y, _ in spans]
    by_year = {str(y): 0 for y in years}
    for a in soup.select(".gsc_g_a"):
        r, cnt = right(a), int(a.get_text(strip=True) or 0)
        if r is not None and all(x is not None for _, x in spans):
            # a bar sits a few pixels right of its year label: match the nearest label
            y = min(spans, key=lambda s: abs((r - 5) - s[1]))[0]
            by_year[str(y)] = cnt
    data = {"source": URL, "updated": datetime.date.today().isoformat(),
            "citations": n[0], "citations_recent": n[1], "recent_since": int(since.group(1)) if since else None,
            "h_index": n[2], "h_index_recent": n[3], "i10_index": n[4], "i10_index_recent": n[5],
            "by_year": by_year}
    if {k: v for k, v in old.items() if k != "updated"} == {k: v for k, v in data.items() if k != "updated"}:
        note("notice", "Scholar checked", f"No change: {data['citations']} citations, h-index {data['h_index']}.")
        return 0
    OUT.write_text(json.dumps(data, indent=2) + "\n")
    note("notice", "Scholar updated", f"Citations {old.get('citations')} -> {data['citations']}, h-index {old.get('h_index')} -> {data['h_index']}.")
    return 0

if __name__ == "__main__":
    sys.exit(main())
