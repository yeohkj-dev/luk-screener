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
/* nav icons: hidden on desktop, shown in the phone tab bar */
.nav svg{display:none}
.install{display:none;margin-left:auto;border:0;border-radius:999px;padding:6px 14px;font:inherit;font-weight:700;font-size:13px;
  background:var(--accent);color:#fff;cursor:pointer}
.install.show{display:inline-block}
/* phone app: bottom tab bar like the Investment Tracker app */
@media (max-width:760px){
  body{padding-bottom:calc(68px + env(safe-area-inset-bottom))}
  .nav{position:fixed;top:auto;left:0;right:0;bottom:0;padding:0 0 env(safe-area-inset-bottom);gap:0;flex-wrap:nowrap;
    justify-content:center;border-top:1px solid var(--line);border-bottom:0;box-shadow:0 -4px 16px rgba(16,24,40,.06)}
  .nav .brand{display:none}
  .nav a{flex:1;max-width:190px;display:flex;flex-direction:column;align-items:center;gap:2px;border-radius:0;
    padding:8px 2px 10px;font-size:11.5px;font-weight:600;color:var(--muted);background:none!important;white-space:nowrap}
  .nav a.on{color:var(--accent);font-weight:700}
  .nav svg{display:block;box-sizing:content-box;width:20px;height:20px;padding:4px 18px;border-radius:999px;fill:none;
    stroke:currentColor;stroke-width:1.8;stroke-linecap:round;stroke-linejoin:round}
  .nav a.on svg{background:var(--blue-bg)}
  .nav .install{position:fixed;top:10px;right:10px;margin:0;box-shadow:var(--shadow);z-index:11}
  .page{padding-top:14px}
  .kpis{grid-template-columns:repeat(2,1fr);gap:10px} .kpi{padding:12px 14px} .kpi .v{font-size:19px}
  h1{font-size:22px} h2{font-size:17px;margin-top:24px}
}
@media (display-mode: standalone){ .nav .install{display:none!important} }
"""

APP_NAME = "Martin Screener"
# line icons (24x24, stroke) for the phone tab bar
ICONS = {
    "index.html": "<path d='M4 19V5'/><path d='M4 19h16'/><path d='M8 15l3-4 3 2 5-6'/>",
    "premarket.html": "<circle cx='12' cy='13' r='4'/><path d='M12 3v3M4.9 6.9l2.1 2.1M19.1 6.9 17 9M3 20h18'/>",
    "paper.html": "<rect x='3' y='6' width='18' height='13' rx='2'/><path d='M3 10h18M7 15h4'/>",
    "archive.html": "<rect x='3' y='4' width='18' height='5' rx='1'/><path d='M5 9v10a1 1 0 0 0 1 1h12a1 1 0 0 0 1-1V9M10 13h4'/>",
}

NAV_LINKS = [("index.html", "Close screen"), ("premarket.html", "Pre-market"), ("paper.html", "Paper trading"),
             ("archive.html", "Archive")]


def nav(root="", active=""):
    links = "".join(
        f"<a href='{root}{href}' class='{'on' if href == active else ''}'>"
        f"<svg viewBox='0 0 24 24'>{ICONS[href]}</svg>{label}</a>" for href, label in NAV_LINKS)
    return (f"<div class='nav'><span class='brand'>📈 {APP_NAME}</span>{links}"
            f"<button class='install' id='install' type='button'>📲 Install app</button></div>")


def app_head(root=""):
    """Phone-app (PWA) tags for <head>: manifest, icons, theme colour. root = '' or '../' for pages in reports/."""
    return (f"<link rel='manifest' href='{root}manifest.webmanifest'>"
            f"<meta name='theme-color' content='#0f172a'>"
            f"<meta name='mobile-web-app-capable' content='yes'><meta name='apple-mobile-web-app-capable' content='yes'>"
            f"<meta name='apple-mobile-web-app-title' content='{APP_NAME}'>"
            f"<meta name='apple-mobile-web-app-status-bar-style' content='black-translucent'>"
            f"<link rel='apple-touch-icon' href='{root}icons/apple-touch-icon.png'>"
            f"<link rel='icon' type='image/png' href='{root}icons/favicon-32.png'>")


def app_script(root=""):
    """Registers the service worker (offline + updates) and shows the Install button when Chrome offers it."""
    return ("<script>"
            f"if('serviceWorker' in navigator&&location.protocol==='https:')navigator.serviceWorker.register('{root}sw.js',{{scope:'{root or './'}'}}).catch(function(){{}});"
            "var ip;addEventListener('beforeinstallprompt',function(e){e.preventDefault();ip=e;"
            "var b=document.getElementById('install');if(b)b.classList.add('show');});"
            "document.addEventListener('click',function(e){if(e.target&&e.target.id==='install'&&ip){ip.prompt();"
            "ip.userChoice.then(function(){e.target.classList.remove('show');ip=null;});}});"
            "</script>")


def page(title, body, root="", active=""):
    return (f"<!DOCTYPE html><html lang='en'><head><meta charset='utf-8'>"
            f"<meta name='viewport' content='width=device-width,initial-scale=1,viewport-fit=cover'><title>{title}</title>"
            f"{app_head(root)}<style>{CSS}</style></head><body>{nav(root, active)}<div class='page'>{body}</div>"
            f"{app_script(root)}</body></html>")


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
