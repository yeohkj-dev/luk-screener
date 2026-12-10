"""
Copy reports into docs/ for GitHub Pages:
  docs/index.html       latest close screen
  docs/premarket.html   latest pre-market check
  docs/archive.html     list of every past report
  docs/reports/...      all reports
  docs/manifest.webmanifest, sw.js, icons/   phone app (PWA) files, copied from app/
Pages are built with theme.py, so they already carry the nav bar; copies in reports/ get "../" links.
Every page (including older reports and the paper pages) is refreshed with the current CSS, nav / tab bar and app tags,
so the whole site looks and behaves the same in the "Martin Screener" phone app.
"""
import glob
import os
import re
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from theme import CSS, app_head, app_script, h2, nav, nice_date, page  # noqa: E402

OUT = os.path.join(HERE, "output")
DOCS = os.path.join(HERE, "docs")
APP = os.path.join(HERE, "app")
NAV_RE = re.compile(r"<div class='nav'>.*?</div>", re.S)
STYLE_RE = re.compile(r"<style>.*?</style>", re.S)


def refresh(html, root, active):
    """Current CSS + nav/tab bar + phone-app tags, whatever version of theme.py wrote the page."""
    if NAV_RE.search(html):
        html = NAV_RE.sub(lambda _: nav(root, active), html, count=1)
    if STYLE_RE.search(html):
        html = STYLE_RE.sub(lambda _: f"<style>{CSS}</style>", html, count=1)
    if "manifest.webmanifest" not in html:
        html = html.replace("<style>", app_head(root) + "<style>", 1)
        html = html.replace("initial-scale=1'>", "initial-scale=1,viewport-fit=cover'>", 1)
    if "serviceWorker" not in html:
        html = html.replace("</body>", app_script(root) + "</body>", 1)
    return html


def copy(src, dst, root, active):
    with open(src, encoding="utf-8") as f:
        html = f.read()
    with open(dst, "w", encoding="utf-8") as f:
        f.write(refresh(html, root, active))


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
        f"<tr><td><b>{nice_date(d)}</b></td><td>" + " ".join(
            f"<a class='pill {'info' if k == 'screen' else ''}' href='reports/{r}'>"
            f"{'📊 Close screen' if k == 'screen' else '🌅 Pre-market'}</a>" for k, r in sorted(items, reverse=True))
        + "</td></tr>" for d, items in sorted(by_date.items(), reverse=True))
    body = (f"<div class='mast one'><div><div class='eyebrow'>Archive</div><div class='regime'>Every past report</div>"
            f"<div class='mast-meta'><span>{len(reports)} reports</span><span>{len(by_date)} days</span></div></div></div>"
            + h2("All runs", len(by_date)) +
            f"<div class='card'><table><thead><tr><th>Date</th><th>Reports</th></tr></thead><tbody>{rows}</tbody></table></div>")
    with open(os.path.join(DOCS, "archive.html"), "w", encoding="utf-8") as f:
        f.write(page("Archive", body, "", "archive.html"))
    # paper pages are written straight into docs/ by paper_trade.py: refresh them in place
    for name in ("paper.html", "paper-all.html"):
        f = os.path.join(DOCS, name)
        if os.path.exists(f):
            copy(f, f, "", "paper.html")
    # phone app files
    shutil.copytree(APP, DOCS, dirs_exist_ok=True)
    open(os.path.join(DOCS, ".nojekyll"), "w").close()
    print(f"Published {len(reports)} reports to {DOCS}")


if __name__ == "__main__":
    main()
