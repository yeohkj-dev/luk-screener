"""Shared look for all report pages (close screen, pre-market, paper trading, archive) and the phone app.

Design (2026-12-10 "beautify"): dark gradient masthead with the market state as a glowing light, icon KPI tiles,
setup cards as trade tickets (a bar shows where the last close sits between the stop and the buy trigger),
gradient sector bars, tidy tables. Light and dark mode. Old report pages keep working: publish.py swaps in this CSS,
so every class used by earlier markup (.hero, .badge-xl, .kpi, .plan ...) is still styled here.
"""

CSS = """
:root{
  --bg:#f2f4f9; --card:#ffffff; --ink:#0f172a; --muted:#64748b; --line:#e4e8f1; --soft:#f1f4f9;
  --accent:#2563eb; --accent2:#7c3aed; --green:#15803d; --green-bg:#dcfce7; --amber:#b45309; --amber-bg:#fef3c7;
  --red:#dc2626; --red-bg:#fee2e2; --blue-bg:#e0eaff;
  --shadow:0 1px 2px rgba(15,23,42,.05),0 8px 24px rgba(15,23,42,.06); --shadow-lg:0 12px 32px rgba(15,23,42,.14);
}
@media (prefers-color-scheme: dark){
  :root{ --bg:#070b15; --card:#0f172a; --ink:#e7ecf5; --muted:#8fa0bd; --line:#1c2740; --soft:#151f35;
    --accent:#6ea8ff; --accent2:#a78bfa; --green:#4ade80; --green-bg:#0a2e1a; --amber:#fbbf24; --amber-bg:#35270a;
    --red:#f87171; --red-bg:#3a1114; --blue-bg:#12244a; --shadow:0 1px 0 rgba(255,255,255,.03) inset; --shadow-lg:0 12px 32px rgba(0,0,0,.5); }
}
*{box-sizing:border-box}
html{-webkit-text-size-adjust:100%}
body{margin:0;color:var(--ink);font:14px/1.5 Inter,system-ui,-apple-system,"Segoe UI",Roboto,Arial,sans-serif;
  background:var(--bg) radial-gradient(1100px 380px at 50% -120px,rgba(37,99,235,.10),transparent) no-repeat;
  -webkit-font-smoothing:antialiased;font-variant-numeric:tabular-nums}
a{color:var(--accent);text-decoration:none} a:hover{text-decoration:underline}

/* ---------- top nav (desktop) */
.nav{position:sticky;top:0;z-index:10;background:color-mix(in srgb,var(--card) 86%,transparent);
  -webkit-backdrop-filter:saturate(1.4) blur(12px);backdrop-filter:saturate(1.4) blur(12px);
  border-bottom:1px solid var(--line);padding:10px 24px;display:flex;gap:4px;align-items:center;flex-wrap:wrap}
.nav .brand{font-weight:800;margin-right:16px;letter-spacing:-.01em;display:flex;align-items:center;gap:9px;font-size:15px}
.nav .brand img{width:26px;height:26px;border-radius:7px;display:block}
.nav a{padding:6px 13px;border-radius:999px;color:var(--muted);font-weight:600;transition:background .15s,color .15s}
.nav a.on{background:var(--ink);color:var(--card)} .nav a:hover{background:var(--soft);color:var(--ink);text-decoration:none}
.nav a.on:hover{background:var(--ink);color:var(--card)}
.nav svg{display:none}
.install{display:none;margin-left:auto;border:0;border-radius:999px;padding:6px 14px;font:inherit;font-weight:700;font-size:13px;
  background:var(--accent);color:#fff;cursor:pointer}
.install.show{display:inline-block}

.page{max-width:1200px;margin:0 auto;padding:26px 24px 40px}
h1{font-size:26px;margin:0;letter-spacing:-.025em;line-height:1.2}
h2{font-size:18px;margin:34px 0 14px;letter-spacing:-.015em;display:flex;align-items:center;gap:10px}
h2 .count{font-size:12px;font-weight:700;color:var(--muted);background:var(--soft);border:1px solid var(--line);
  border-radius:999px;padding:1px 9px;letter-spacing:0}
h2::after{content:'';flex:1;height:1px;background:var(--line)}
.sub{color:var(--muted);font-size:13px}
.card{background:var(--card);border:1px solid var(--line);border-radius:16px;box-shadow:var(--shadow)}

/* ---------- masthead */
.mast{--glow:#3b82f6;position:relative;overflow:hidden;border-radius:22px;padding:26px 28px;color:#e8eefc;
  background:linear-gradient(135deg,#0a1020 0%,#141e36 55%,#1c2d5a 100%);border:1px solid rgba(255,255,255,.06);
  display:grid;grid-template-columns:minmax(0,1.35fr) minmax(0,1fr);gap:26px;align-items:center;box-shadow:var(--shadow-lg)}
.mast.one{grid-template-columns:1fr}
.mast::before{content:'';position:absolute;right:-90px;top:-110px;width:380px;height:380px;border-radius:50%;
  background:radial-gradient(closest-side,var(--glow),transparent);opacity:.42;pointer-events:none}
.mast::after{content:'';position:absolute;inset:0;pointer-events:none;opacity:.5;
  background-image:linear-gradient(rgba(255,255,255,.035) 1px,transparent 1px),linear-gradient(90deg,rgba(255,255,255,.035) 1px,transparent 1px);
  background-size:36px 36px;-webkit-mask-image:linear-gradient(90deg,transparent,#000 70%);mask-image:linear-gradient(90deg,transparent,#000 70%)}
.mast>*{position:relative;z-index:1}
.mast.RED{--glow:#ef4444} .mast.GREEN{--glow:#22c55e} .mast.YELLOW{--glow:#f59e0b}
.eyebrow{font-size:11.5px;letter-spacing:.14em;text-transform:uppercase;color:#93a4c7;font-weight:700}
.regime{font-size:36px;font-weight:800;letter-spacing:-.03em;display:flex;align-items:center;gap:14px;margin-top:6px;color:#fff;line-height:1.1}
.regime .dot{width:14px;height:14px;border-radius:50%;background:var(--glow);flex:none;
  box-shadow:0 0 0 6px color-mix(in srgb,var(--glow) 24%,transparent),0 0 26px var(--glow)}
.regime small{font-size:15px;font-weight:700;letter-spacing:0;padding:3px 10px;border-radius:999px;
  background:color-mix(in srgb,var(--glow) 22%,transparent);color:#fff}
.mast-advice{font-size:15px;font-weight:600;margin-top:10px;color:#f1f5ff;max-width:56ch}
.mast-meta{margin-top:14px;font-size:12.5px;color:#93a4c7;display:flex;flex-wrap:wrap;gap:6px}
.mast-meta span{background:rgba(255,255,255,.07);border:1px solid rgba(255,255,255,.08);padding:2px 9px;border-radius:999px;white-space:nowrap}
.mast-side{background:rgba(255,255,255,.06);border:1px solid rgba(255,255,255,.1);border-radius:16px;padding:16px 18px;
  -webkit-backdrop-filter:blur(8px);backdrop-filter:blur(8px)}
.score{font-size:12.5px;color:#93a4c7;display:flex;align-items:baseline;gap:6px}
.score b{font-size:28px;color:#fff;letter-spacing:-.02em;line-height:1} .score b span{color:#93a4c7;font-size:17px;font-weight:700}
.meter{display:grid;grid-auto-flow:column;grid-auto-columns:1fr;gap:5px;margin:10px 0 12px}
.meter i{height:6px;border-radius:4px;background:rgba(255,255,255,.14)} .meter i.on{background:var(--glow);box-shadow:0 0 10px var(--glow)}
.checklist{list-style:none;margin:0;padding:0;display:grid;gap:7px;font-size:13px}
.checklist li{display:flex;gap:9px;align-items:center;color:#cbd5e1}
.checklist li::before{content:'✕';width:18px;height:18px;border-radius:50%;display:grid;place-items:center;font-size:10px;
  font-weight:800;background:rgba(239,68,68,.22);color:#fca5a5;flex:none}
.checklist li.ok{color:#fff} .checklist li.ok::before{content:'✓';background:rgba(34,197,94,.24);color:#86efac}
.big{font-size:40px;font-weight:800;letter-spacing:-.03em;color:#fff;line-height:1.1;margin-top:6px;display:flex;align-items:baseline;gap:12px;flex-wrap:wrap}
.big small{font-size:16px;font-weight:700;padding:3px 10px;border-radius:999px;background:rgba(255,255,255,.1);letter-spacing:0}
.big small.up{background:rgba(34,197,94,.22);color:#86efac} .big small.down{background:rgba(239,68,68,.22);color:#fca5a5}
.mast .track{background:rgba(255,255,255,.14)} .mast .fill{background:linear-gradient(90deg,#60a5fa,#a78bfa)}
.mast .sub{color:#93a4c7}

/* ---------- legacy hero (older reports) */
.hero{display:grid;grid-template-columns:auto 1fr;gap:20px;align-items:center;padding:20px;margin-top:18px}
.badge-xl{font-size:22px;font-weight:800;padding:14px 22px;border-radius:12px;letter-spacing:.04em}
.badge-xl.GREEN,.banner.GREEN{background:var(--green-bg);color:var(--green)}
.badge-xl.YELLOW,.banner.YELLOW{background:var(--amber-bg);color:var(--amber)}
.badge-xl.RED,.banner.RED{background:var(--red-bg);color:var(--red)}
.checks{display:flex;flex-wrap:wrap;gap:6px;margin-top:8px}

/* ---------- pills */
.pill{display:inline-flex;align-items:center;gap:4px;padding:2px 9px;border-radius:999px;font-size:12px;font-weight:600;
  background:var(--soft);color:var(--muted);white-space:nowrap}
.pill.ok{background:var(--green-bg);color:var(--green)} .pill.no{background:var(--red-bg);color:var(--red)}
.pill.warn{background:var(--amber-bg);color:var(--amber)} .pill.info{background:var(--blue-bg);color:var(--accent)}

/* ---------- KPI tiles */
.kpis{display:grid;grid-template-columns:repeat(auto-fit,minmax(190px,1fr));gap:12px;margin-top:14px}
.kpi{padding:14px 16px} .kpi .v{font-size:22px;font-weight:800;letter-spacing:-.02em;line-height:1.25}
.kpi .l{color:var(--muted);font-size:11.5px;text-transform:uppercase;letter-spacing:.06em;font-weight:600}
.kpi.has-ic{display:flex;gap:13px;align-items:center}
.kpi .ic{width:40px;height:40px;border-radius:12px;display:grid;place-items:center;background:var(--blue-bg);color:var(--accent);flex:none}
.kpi .ic.g{background:var(--green-bg);color:var(--green)} .kpi .ic.a{background:var(--amber-bg);color:var(--amber)}
.kpi .ic.r{background:var(--red-bg);color:var(--red)} .kpi .ic.v{background:color-mix(in srgb,var(--accent2) 16%,transparent);color:var(--accent2)}
.kpi .ic svg{width:20px;height:20px;fill:none;stroke:currentColor;stroke-width:1.9;stroke-linecap:round;stroke-linejoin:round}
.kpi .v.sm{font-size:17px}
.kpis4{grid-template-columns:repeat(4,1fr)}
.kpis3{grid-template-columns:repeat(3,1fr)}

/* ---------- setup cards */
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(310px,1fr));gap:14px}
.setup{padding:16px;display:flex;flex-direction:column;gap:11px;position:relative;overflow:hidden;transition:transform .15s,box-shadow .15s}
.setup::before{content:'';position:absolute;left:0;top:0;bottom:0;width:4px;background:linear-gradient(var(--accent),var(--accent2))}
.setup.wide::before,.setup.t-warn::before{background:var(--amber)} .setup.na::before{background:var(--line)}
.setup.t-ok::before{background:var(--green)} .setup.t-no::before{background:var(--red)} .setup.t-::before{background:var(--line)}
@media (hover:hover){ .setup:hover{transform:translateY(-2px);box-shadow:var(--shadow-lg)} }
.setup .top{display:flex;justify-content:space-between;align-items:flex-start;gap:8px}
.tkrow{display:flex;gap:11px;align-items:center;min-width:0}
.rank{width:30px;height:30px;border-radius:9px;background:var(--soft);border:1px solid var(--line);color:var(--muted);
  font-weight:800;font-size:13px;display:grid;place-items:center;flex:none}
.tk{font-size:20px;font-weight:800;letter-spacing:-.02em;line-height:1.15}
.ind{color:var(--muted);font-size:12px}
.px{text-align:right;flex:none} .pxv{font-weight:800;font-size:16px}
.row{display:flex;flex-wrap:wrap;gap:6px;align-items:center}
.ticket{background:var(--soft);border:1px solid var(--line);border-radius:12px;padding:12px 13px 11px}
.range-track{position:relative;height:8px;border-radius:6px;background:linear-gradient(90deg,#f87171,#fbbf24 55%,#4ade80)}
.range-track i{position:absolute;top:50%;width:16px;height:16px;margin:-8px 0 0 -8px;border-radius:50%;background:var(--card);
  border:3px solid var(--ink);box-shadow:0 1px 4px rgba(0,0,0,.25)}
.range-l{display:flex;justify-content:space-between;gap:8px;margin-top:9px;font-size:11px;color:var(--muted);
  text-transform:uppercase;letter-spacing:.05em;font-weight:600}
.range-l b{display:block;color:var(--ink);font-size:16px;letter-spacing:-.01em;text-transform:none;font-weight:800}
.range-l>div:last-child{text-align:right} .range-l>div:nth-child(2){text-align:center}
.range-l .risk{color:var(--red);font-size:13px}
.plan{display:grid;grid-template-columns:1fr 1fr;gap:8px;background:var(--soft);border-radius:10px;padding:10px 12px}
.ticket .plan{background:none;padding:10px 0 0;margin-top:10px;border-top:1px dashed var(--line);border-radius:0}
.plan .l{color:var(--muted);font-size:11px;text-transform:uppercase;letter-spacing:.05em;font-weight:600} .plan .v{font-weight:700;font-size:15px}
.mini{display:grid;grid-template-columns:repeat(3,1fr);gap:6px;text-align:center;margin-top:auto}
.verdict{margin-top:auto}
.plan .v.skip{font-size:13px;font-weight:500;color:var(--muted)}
.mini div{background:var(--soft);border-radius:9px;padding:6px 4px}
.mini b{display:block;font-size:13px} .mini span{font-size:10.5px;color:var(--muted);text-transform:uppercase;letter-spacing:.04em}
.verdict{font-weight:700;font-size:13.5px}
.grp{grid-column:1/-1;display:flex;align-items:center;gap:10px;flex-wrap:wrap;margin-top:10px;padding:10px 14px;border-radius:12px;background:var(--card);border:1px solid var(--line);font-size:14px}
.grp:first-child{margin-top:0}
.grp .count{margin-left:auto;font-size:12px;font-weight:700;color:var(--muted)}

.banner{padding:12px 16px;border-radius:12px;margin:10px 0;font-weight:600}
.note{display:flex;gap:10px;align-items:flex-start;padding:12px 16px;border-radius:12px;margin:0 0 14px;font-weight:600;
  background:var(--red-bg);color:var(--red);border:1px solid color-mix(in srgb,var(--red) 22%,transparent)}
.note.warn{background:var(--amber-bg);color:var(--amber);border-color:color-mix(in srgb,var(--amber) 25%,transparent)}

/* ---------- sector bars */
.bars{padding:8px 18px}
.bar{display:grid;grid-template-columns:210px 1fr 150px;gap:14px;align-items:center;padding:9px 0;border-bottom:1px solid var(--line)}
.bar:last-child{border:0} .track{background:var(--soft);border-radius:6px;height:10px;overflow:hidden}
.fill{height:100%;background:linear-gradient(90deg,var(--accent),var(--accent2));border-radius:6px}
.bar .n{text-align:right;color:var(--muted);font-size:12px}
.bar .chip{font-size:11px;font-weight:700;color:var(--accent);background:var(--blue-bg);border-radius:999px;padding:1px 7px;margin-left:6px}

/* ---------- tables */
.sector{margin-bottom:16px;overflow:hidden}
.sector-h{display:flex;justify-content:space-between;align-items:center;padding:13px 16px;border-bottom:1px solid var(--line)}
.sector-h b{font-size:15px}
table{width:100%;border-collapse:collapse;font-size:13px}
th{text-align:left;color:var(--muted);font-weight:600;font-size:11px;text-transform:uppercase;letter-spacing:.05em;
  padding:9px 12px;background:var(--soft)}
td{padding:10px 12px;border-top:1px solid var(--line);white-space:nowrap}
td.num,th.num{text-align:right;font-variant-numeric:tabular-nums}
tbody tr:hover td{background:var(--soft)}
.pos{color:var(--green);font-weight:600} .neg{color:var(--red);font-weight:600}
.rs{display:inline-block;width:60px;height:6px;background:var(--soft);border-radius:4px;vertical-align:middle;margin-left:6px;overflow:hidden}
.rs i{display:block;height:100%;background:linear-gradient(90deg,#4ade80,#16a34a)}
.search{width:100%;max-width:360px;padding:10px 14px;border-radius:12px;border:1px solid var(--line);background:var(--card);
  color:var(--ink);font:inherit;box-shadow:var(--shadow);outline:none}
.search:focus{border-color:var(--accent);box-shadow:0 0 0 3px color-mix(in srgb,var(--accent) 22%,transparent)}
.foot{margin-top:28px;padding:16px 18px;color:var(--muted);font-size:13px}
.foot b{color:var(--ink)}
.empty{padding:22px 18px;color:var(--muted);text-align:center}
.wrap{overflow-x:auto}

/* ---------- transaction / order history */
.hist-bar{display:flex;flex-wrap:wrap;gap:10px;align-items:center;padding:10px 12px}
.hist-bar .search{max-width:220px;padding:8px 12px;box-shadow:none}
.chips{display:flex;flex-wrap:wrap;gap:6px}
.chip{border:1px solid var(--line);background:var(--soft);color:var(--muted);border-radius:999px;padding:6px 12px;font:inherit;
  font-size:13px;font-weight:700;cursor:pointer}
.chip span{font-weight:800;opacity:.7;margin-left:3px}
.chip.on{background:var(--ink);color:var(--card);border-color:var(--ink)}
details.day{margin-bottom:10px;overflow:hidden}
details.day summary{cursor:pointer;list-style:none;display:flex;flex-wrap:wrap;gap:8px 14px;align-items:center;padding:12px 16px}
details.day summary::-webkit-details-marker{display:none}
details.day summary::before{content:'›';font-size:20px;line-height:1;color:var(--muted);transition:transform .15s;width:10px}
details.day[open] summary::before{transform:rotate(90deg)}
details.day[open] summary{border-bottom:1px solid var(--line)}
td.why{white-space:normal;min-width:220px;color:var(--muted);font-size:12.5px}

/* ---------- segmented control (paper books) */
.seg{display:flex;gap:4px;padding:5px;margin-bottom:18px;background:var(--card);border:1px solid var(--line);border-radius:14px;box-shadow:var(--shadow)}
.seg a{flex:1;text-align:center;padding:9px 12px;border-radius:10px;font-weight:700;color:var(--muted)}
.seg a.on{background:var(--ink);color:var(--card)} .seg a:hover{text-decoration:none}

@media (max-width:900px){ .mast{grid-template-columns:1fr;gap:18px} }
@media (max-width:640px){ .kpis4{grid-template-columns:repeat(2,1fr)} .hero{grid-template-columns:1fr}
  .bar{grid-template-columns:118px 1fr 92px;gap:10px} .bar .chip{display:none} .page{padding:14px 14px 30px} }

/* ---------- phone app: bottom tab bar like the Investment Tracker app */
@media (max-width:760px){
  body{padding-bottom:calc(68px + env(safe-area-inset-bottom))}
  .nav{position:fixed;top:auto;left:0;right:0;bottom:0;padding:0 0 env(safe-area-inset-bottom);gap:0;flex-wrap:nowrap;
    justify-content:center;border-top:1px solid var(--line);border-bottom:0;box-shadow:0 -4px 16px rgba(16,24,40,.06);
    background:color-mix(in srgb,var(--card) 94%,transparent)}
  .nav .brand{display:none}
  .nav a,.nav a.on,.nav a:hover,.nav a.on:hover{flex:1;max-width:190px;display:flex;flex-direction:column;align-items:center;gap:2px;
    border-radius:0;padding:8px 2px 10px;font-size:11.5px;font-weight:600;color:var(--muted);background:none;white-space:nowrap}
  .nav a.on,.nav a.on:hover{color:var(--accent);font-weight:700}
  .nav svg{display:block;box-sizing:content-box;width:20px;height:20px;padding:4px 18px;border-radius:999px;fill:none;
    stroke:currentColor;stroke-width:1.8;stroke-linecap:round;stroke-linejoin:round}
  .nav a.on svg{background:var(--blue-bg)}
  .nav .install{position:fixed;top:10px;right:10px;margin:0;box-shadow:var(--shadow);z-index:11}
  .kpis{grid-template-columns:repeat(2,1fr);gap:10px} .kpi{padding:12px 13px} .kpi .v{font-size:19px} .kpi .v.sm{font-size:15px}
  .kpi.has-ic{gap:10px} .kpi .ic{width:34px;height:34px;border-radius:10px}
  h1{font-size:22px} h2{font-size:17px;margin-top:26px}
  .mast{padding:20px 18px;border-radius:18px} .regime{font-size:29px} .big{font-size:32px}
  .grid{grid-template-columns:1fr}
  td:first-child,th:first-child{position:sticky;left:0;z-index:1} td:first-child{background:var(--card)}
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
    return (f"<div class='nav'><span class='brand'><img src='{root}icons/icon-192.png' alt=''>{APP_NAME}</span>{links}"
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


# ---------------------------------------------------------------- small building blocks used by every page
KPI_ICONS = {
    "trend": "<path d='M3 17l6-6 4 4 8-8'/><path d='M15 7h6v6'/>",
    "target": "<circle cx='12' cy='12' r='8'/><circle cx='12' cy='12' r='3.5'/><path d='M12 2v3M12 19v3M2 12h3M19 12h3'/>",
    "eye": "<path d='M2 12s3.6-7 10-7 10 7 10 7-3.6 7-10 7S2 12 2 12z'/><circle cx='12' cy='12' r='3'/>",
    "crown": "<path d='M4 18h16M4 18 3 8l5 4 4-7 4 7 5-4-1 10'/>",
    "wallet": "<rect x='3' y='6' width='18' height='13' rx='2'/><path d='M16 12.5h2M3 10h18'/>",
    "down": "<path d='M3 7l6 6 4-4 8 8'/><path d='M15 17h6v-6'/>",
    "list": "<path d='M8 6h13M8 12h13M8 18h13M3.5 6h.01M3.5 12h.01M3.5 18h.01'/>",
    "check": "<circle cx='12' cy='12' r='9'/><path d='M8 12.5l2.8 2.8L16 9.5'/>",
    "percent": "<path d='M19 5 5 19'/><circle cx='7' cy='7' r='2.5'/><circle cx='17' cy='17' r='2.5'/>",
    "scale": "<path d='M12 4v16M6 20h12M5 8h14M5 8l-2.5 6a3 3 0 0 0 5 0zM19 8l-2.5 6a3 3 0 0 0 5 0z'/>",
    "clock": "<circle cx='12' cy='12' r='9'/><path d='M12 7v5l3 2'/>",
    "pulse": "<path d='M3 12h4l2.5-6 4 12 2.5-6H21'/>",
}


def kpi(label, value, icon="trend", tone="", small=False):
    """One KPI tile with an icon chip. tone: '' (blue), g, a, r, v."""
    return (f"<div class='card kpi has-ic'><div class='ic {tone}'><svg viewBox='0 0 24 24'>{KPI_ICONS[icon]}</svg></div>"
            f"<div><div class='l'>{label}</div><div class='v{' sm' if small else ''}'>{value}</div></div></div>")


def h2(title, count=None):
    return f"<h2><span>{title}</span>" + (f"<span class='count'>{count}</span>" if count is not None else "") + "</h2>"


def nice_date(iso):
    """'2026-12-09' -> 'Wed 9 Dec 2026' (falls back to the input)."""
    import datetime as dt
    try:
        d = dt.date.fromisoformat(str(iso)[:10])
        return f"{d:%a} {d.day} {d:%b %Y}"
    except ValueError:
        return str(iso)
