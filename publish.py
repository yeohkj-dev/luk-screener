"""
Copy reports into docs/ for GitHub Pages:
  docs/index.html       latest close screen
  docs/premarket.html   latest pre-market check
  docs/archive.html     list of every past report
  docs/reports/...      all reports
"""
import glob
import os
import shutil

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "output")
DOCS = os.path.join(HERE, "docs")
NAV = ("<div style='font-family:system-ui,Arial;font-size:14px;padding:10px 24px;background:#f6f8fa;"
       "border-bottom:1px solid #d0d7de'><a href='{root}index.html'>Latest close screen</a> · "
       "<a href='{root}premarket.html'>Latest pre-market</a> · <a href='{root}archive.html'>Archive</a></div>")


def with_nav(src, dst, root):
    with open(src, encoding="utf-8") as f:
        html = f.read()
    html = html.replace("<body>", "<body style='margin:0'>" + NAV.format(root=root), 1)
    with open(dst, "w", encoding="utf-8") as f:
        f.write(html)


def main():
    os.makedirs(os.path.join(DOCS, "reports"), exist_ok=True)
    for f in glob.glob(os.path.join(OUT, "*.html")):
        with_nav(f, os.path.join(DOCS, "reports", os.path.basename(f)), "../")

    screens = sorted(glob.glob(os.path.join(OUT, "screen_*.html")))
    pms = sorted(glob.glob(os.path.join(OUT, "premarket_*.html")))
    if screens:
        with_nav(screens[-1], os.path.join(DOCS, "index.html"), "")
    if pms:
        with_nav(pms[-1], os.path.join(DOCS, "premarket.html"), "")
    else:
        with open(os.path.join(DOCS, "premarket.html"), "w", encoding="utf-8") as f:
            f.write("<!DOCTYPE html><html><body>" + NAV.format(root="") + "<p style='margin:24px'>No pre-market run yet.</p></body></html>")

    reports = sorted((os.path.basename(f) for f in glob.glob(os.path.join(DOCS, "reports", "*.html"))), reverse=True)
    items = "".join(f"<li><a href='reports/{r}'>{r[:-5].replace('_', ' ')}</a></li>" for r in reports)
    with open(os.path.join(DOCS, "archive.html"), "w", encoding="utf-8") as f:
        f.write("<!DOCTYPE html><html><head><meta charset='utf-8'><title>Archive</title></head>"
                "<body style='margin:0;font-family:system-ui,Arial'>" + NAV.format(root="") +
                f"<div style='margin:24px'><h1>Archive</h1><ul>{items}</ul></div></body></html>")
    open(os.path.join(DOCS, ".nojekyll"), "w").close()
    print(f"Published {len(reports)} reports to {DOCS}")


if __name__ == "__main__":
    main()
