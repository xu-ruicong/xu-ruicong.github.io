"""Refresh scholar.json from the public Google Scholar profile.

Run by .github/workflows/scholar.yml once a day. If Google Scholar refuses the
request (it sometimes shows a CAPTCHA to cloud servers), the script leaves
scholar.json unchanged and exits without error, so the site keeps the last
good numbers.
"""
import datetime, json, pathlib, re, sys
import requests
from bs4 import BeautifulSoup

USER = "9OT8J_sAAAAJ"
URL = f"https://scholar.google.com/citations?hl=en&user={USER}"
OUT = pathlib.Path(__file__).resolve().parent.parent / "scholar.json"

def main():
    try:
        r = requests.get(URL, timeout=30, headers={
            "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 14_0) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Safari/537.36",
            "Accept-Language": "en-US,en;q=0.9"})
        r.raise_for_status()
    except Exception as e:
        print("Scholar request failed, keeping old data:", e); return 0
    soup = BeautifulSoup(r.text, "html.parser")
    cells = [c.get_text(strip=True) for c in soup.select("#gsc_rsb_st td.gsc_rsb_std")]
    if len(cells) < 6:
        print("Profile table not found (blocked or layout changed), keeping old data"); return 0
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
    old = json.loads(OUT.read_text()) if OUT.exists() else {}
    if {k: v for k, v in old.items() if k != "updated"} == {k: v for k, v in data.items() if k != "updated"}:
        print("No change"); return 0
    OUT.write_text(json.dumps(data, indent=2) + "\n")
    print("Updated", data)
    return 0

if __name__ == "__main__":
    sys.exit(main())
