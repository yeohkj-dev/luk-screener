"""
Copy reports into docs/ for GitHub Pages:
  docs/index.html       latest close screen
  docs/premarket.html   latest pre-market check
  docs/archive.html     list of every past report
  docs/reports/...      all reports
Pages are built with theme.py, so they already carry the nav bar; copies in reports/ get "../" links.
"""
import glob
import os
import re
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from theme import nav, page  # noqa: E402

OUT = os.path.join(HERE, "output")
DOCS = os.path.join(HERE, "docs")
NAV_RE = re.compile(r"<div class='nav'>.*?</div>", re.S)


def copy(src, dst, root, active):
    with open(src, encoding="utf-8") as f:
        html = f.read()
    if NAV_RE.search(html):
        html = NAV_RE.sub(lambda _: nav(root, active), html, count=1)
    with open(dst, "w", encoding="utf-8") as f:
        f.write(html)


def main():
    os.makedirs(os.path.join(DOCS, "reports"), exist_ok=True)
    for f in glob.glob(os.path.join(OUT, "*.html")):
        copy(f, os.path.join(DOCS, "reports", os.path.basename(f)), "../", "archive.html")

    screens = sorted(glob.glob(os.path.join(OUT, "screen_*.html")))
    pms = sorted(glob.glob(os.path.join(OUT, "premarket_*.html")))
    if screens:
        copy(screens[-1], os.path.join(DOCS, "index.html"), "", "index.html")
    if pms:
        copy(pms[-1], os.path.join(DOCS, "premarket.html"), "", "premarket.html")
    else:
        with open(os.path.join(DOCS, "premarket.html"), "w", encoding="utf-8") as f:
            f.write(page("Pre-market", "<div class='card empty'>No pre-market run yet.</div>", "", "premarket.html"))

    reports = sorted((os.path.basename(f) for f in glob.glob(os.path.join(DOCS, "reports", "*.html"))), reverse=True)
    by_date = {}
    for r in reports:
        kind, date = r[:-5].split("_", 1)
        by_date.setdefault(date, []).append((kind, r))
    rows = "".join(
        f"<tr><td><b>{d}</b></td><td>" + " ".join(
            f"<a class='pill {'info' if k == 'screen' else ''}' href='reports/{r}'>"
            f"{'📊 Close screen' if k == 'screen' else '🌅 Pre-market'}</a>" for k, r in sorted(items, reverse=True))
        + "</td></tr>" for d, items in sorted(by_date.items(), reverse=True))
    body = (f"<h1>Archive</h1><div class='sub'>{len(reports)} reports</div><h2>All runs</h2>"
            f"<div class='card'><table><thead><tr><th>Date</th><th>Reports</th></tr></thead><tbody>{rows}</tbody></table></div>")
    with open(os.path.join(DOCS, "archive.html"), "w", encoding="utf-8") as f:
        f.write(page("Archive", body, "", "archive.html"))
    open(os.path.join(DOCS, ".nojekyll"), "w").close()
    print(f"Published {len(reports)} reports to {DOCS}")


if __name__ == "__main__":
    main()
