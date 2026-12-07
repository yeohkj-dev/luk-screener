"""Shared look for all report pages (close screen, pre-market, archive)."""

CSS = """
:root{
  --bg:#f5f7fb; --card:#ffffff; --ink:#0f172a; --muted:#64748b; --line:#e2e8f0; --soft:#f1f5f9;
  --accent:#2563eb; --green:#16a34a; --green-bg:#dcfce7; --amber:#b45309; --amber-bg:#fef3c7;
  --red:#dc2626; --red-bg:#fee2e2; --blue-bg:#dbeafe; --shadow:0 1px 2px rgba(15,23,42,.06),0 4px 16px rgba(15,23,42,.05);
}
@media (prefers-color-scheme: dark){
  :root{ --bg:#0b1120; --card:#111827; --ink:#e5e7eb; --muted:#94a3b8; --line:#1f2937; --soft:#1a2234;
    --accent:#60a5fa; --green:#4ade80; --green-bg:#052e16; --amber:#fbbf24; --amber-bg:#3a2a05;
    --red:#f87171; --red-bg:#3b0d0d; --blue-bg:#0c1e3d; --shadow:none; }
}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);font:14px/1.5 Inter,system-ui,-apple-system,"Segoe UI",Roboto,Arial,sans-serif}
a{color:var(--accent);text-decoration:none} a:hover{text-decoration:underline}
.nav{position:sticky;top:0;z-index:10;background:var(--card);border-bottom:1px solid var(--line);padding:10px 24px;
  display:flex;gap:6px;align-items:center;flex-wrap:wrap}
.nav .brand{font-weight:800;margin-right:14px;letter-spacing:-.01em}
.nav a{padding:5px 12px;border-radius:999px;color:var(--muted);font-weight:600}
.nav a.on,.nav a:hover{background:var(--soft);color:var(--ink);text-decoration:none}
.page{max-width:1240px;margin:0 auto;padding:24px}
h1{font-size:26px;margin:0;letter-spacing:-.02em} h2{font-size:18px;margin:32px 0 12px;letter-spacing:-.01em}
.sub{color:var(--muted);font-size:13px}
.card{background:var(--card);border:1px solid var(--line);border-radius:14px;box-shadow:var(--shadow)}
.hero{display:grid;grid-template-columns:auto 1fr;gap:20px;align-items:center;padding:20px;margin-top:18px}
.badge-xl{font-size:22px;font-weight:800;padding:14px 22px;border-radius:12px;letter-spacing:.04em}
.GREEN{background:var(--green-bg);color:var(--green)} .YELLOW{background:var(--amber-bg);color:var(--amber)}
.RED{background:var(--red-bg);color:var(--red)}
.checks{display:flex;flex-wrap:wrap;gap:6px;margin-top:8px}
.pill{display:inline-flex;align-items:center;gap:4px;padding:2px 9px;border-radius:999px;font-size:12px;font-weight:600;
  background:var(--soft);color:var(--muted);white-space:nowrap}
.pill.ok{background:var(--green-bg);color:var(--green)} .pill.no{background:var(--red-bg);color:var(--red)}
.pill.warn{background:var(--amber-bg);color:var(--amber)} .pill.info{background:var(--blue-bg);color:var(--accent)}
.kpis{display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:12px;margin-top:14px}
.kpi{padding:14px 16px} .kpi .v{font-size:22px;font-weight:800} .kpi .l{color:var(--muted);font-size:12px;text-transform:uppercase;letter-spacing:.05em}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(290px,1fr));gap:14px}
.setup{padding:16px;display:flex;flex-direction:column;gap:10px}
.setup .top{display:flex;justify-content:space-between;align-items:flex-start;gap:8px}
.tk{font-size:20px;font-weight:800;letter-spacing:-.01em}
.ind{color:var(--muted);font-size:12px}
.plan{display:grid;grid-template-columns:1fr 1fr;gap:8px;background:var(--soft);border-radius:10px;padding:10px 12px}
.plan .l{color:var(--muted);font-size:11px;text-transform:uppercase;letter-spacing:.05em} .plan .v{font-weight:700;font-size:15px}
.row{display:flex;flex-wrap:wrap;gap:6px}
.banner{padding:12px 16px;border-radius:10px;margin:10px 0;font-weight:600}
.bars{padding:8px 16px}
.bar{display:grid;grid-template-columns:200px 1fr 120px;gap:12px;align-items:center;padding:7px 0;border-bottom:1px solid var(--line)}
.bar:last-child{border:0} .track{background:var(--soft);border-radius:6px;height:10px;overflow:hidden}
.fill{height:100%;background:var(--accent);border-radius:6px} .bar .n{text-align:right;color:var(--muted);font-size:12px}
.sector{margin-bottom:16px;overflow:hidden}
.sector-h{display:flex;justify-content:space-between;align-items:center;padding:12px 16px;border-bottom:1px solid var(--line)}
.sector-h b{font-size:15px}
table{width:100%;border-collapse:collapse;font-size:13px}
th{text-align:left;color:var(--muted);font-weight:600;font-size:11px;text-transform:uppercase;letter-spacing:.05em;
  padding:8px 12px;background:var(--soft)}
td{padding:9px 12px;border-top:1px solid var(--line);white-space:nowrap}
td.num,th.num{text-align:right;font-variant-numeric:tabular-nums}
tr:hover td{background:var(--soft)}
.pos{color:var(--green);font-weight:600} .neg{color:var(--red);font-weight:600}
.rs{display:inline-block;width:60px;height:6px;background:var(--soft);border-radius:4px;vertical-align:middle;margin-left:6px;overflow:hidden}
.rs i{display:block;height:100%;background:var(--green)}
.search{width:100%;max-width:340px;padding:9px 12px;border-radius:10px;border:1px solid var(--line);background:var(--card);color:var(--ink);font:inherit}
.foot{margin-top:28px;padding:16px 18px;color:var(--muted);font-size:13px}
.foot b{color:var(--ink)}
.empty{padding:18px;color:var(--muted)}
.wrap{overflow-x:auto}
.kpis4{grid-template-columns:repeat(4,1fr)}
@media (max-width:640px){ .kpis4{grid-template-columns:repeat(2,1fr)} .hero{grid-template-columns:1fr} .bar{grid-template-columns:120px 1fr 70px} .page{padding:14px} }
"""

NAV_LINKS = [("index.html", "Close screen"), ("premarket.html", "Pre-market"), ("paper.html", "Paper trading"),
             ("archive.html", "Archive")]


def nav(root="", active=""):
    links = "".join(
        f"<a href='{root}{href}' class='{'on' if href == active else ''}'>{label}</a>" for href, label in NAV_LINKS)
    return f"<div class='nav'><span class='brand'>📈 Luk screener</span>{links}</div>"


def page(title, body, root="", active=""):
    return (f"<!DOCTYPE html><html lang='en'><head><meta charset='utf-8'>"
            f"<meta name='viewport' content='width=device-width,initial-scale=1'><title>{title}</title>"
            f"<style>{CSS}</style></head><body>{nav(root, active)}<div class='page'>{body}</div></body></html>")


def tv_url(t):
    sym = str(t)
    for suf, ex in ((".KL", "MYX"), (".HK", "HKEX"), (".SI", "SGX"), (".T", "TSE")):
        if sym.endswith(suf):
            code = sym[: -len(suf)]
            sym = f"{ex}:{code.lstrip('0') if ex == 'HKEX' else code}"
            break
    return f"https://www.tradingview.com/chart/?symbol={sym}"


def signed(v, suffix="%"):
    try:
        v = float(v)
    except (TypeError, ValueError):
        return "–"
    cls = "pos" if v > 0 else ("neg" if v < 0 else "")
    return f"<span class='{cls}'>{v:+.1f}{suffix}</span>"
