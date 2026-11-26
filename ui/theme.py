"""CineMatch Studio design system with a light editorial canvas and cinematic spotlight."""

GENRE_COLORS = ["#6557df", "#c9f16a", "#ffbd75", "#4c86d6", "#b56ee8", "#ef829b", "#43ad9f",
                "#d98d51", "#629ed1", "#9a72ca", "#76a94f", "#db718d", "#55a8bd", "#c3a440"]

CSS = r"""
@import url('https://fonts.googleapis.com/css2?family=Figtree:wght@400;500;600;700&family=Fraunces:ital,opsz,wght@0,9..144,500;0,9..144,640;1,9..144,520&display=swap');

:root {
  --bg:#201f31; --deep:#171626; --panel:#2a2c31; --panel2:#34363d;
  --line:rgba(255,255,255,.08); --line2:rgba(255,255,255,.18);
  --text:#ffffff; --muted:#aaaaaa; --dim:#808089;
  --pink:#ffbade; --pink2:#ffd0e9; --pinkdeep:#c0558c;
  --green:#b0e3af; --blue:#b9e7ff; --lime:#cae962;
  --sans:'Poppins','Segoe UI',system-ui,-apple-system,Arial,sans-serif;
}

/* ---------- canvas ---------- */
html, body, .stApp, [class*="css"] { font-family:var(--sans); }
.stApp { background:var(--bg); color:var(--text); }
[class^="cm-"], [class*=" cm-"] { box-sizing:border-box; }
[data-testid="stHeader"] { background:transparent; }
[data-testid="stToolbar"], [data-testid="stDecoration"], #MainMenu, footer,
.stAppDeployButton, [data-testid="stStatusWidget"] { display:none !important; }
.block-container, [data-testid="stMainBlockContainer"] { max-width:1500px; padding:0.8rem 2.6rem 3rem; }
::selection { background:rgba(255,186,222,.35); }
html { scrollbar-width:none; }
::-webkit-scrollbar { width:0; height:0; }
section.stMain { scrollbar-width:none; }
section.stMain::-webkit-scrollbar { display:none; width:0; height:0; }
::-webkit-scrollbar-thumb { background:#44455a; border-radius:10px; }

/* ---------- header: logo, search, account; then page tabs ---------- */
.st-key-nav { padding:6px 0 16px; margin-bottom:8px; border-bottom:1px solid var(--line); }
.cm-brand { display:flex; align-items:center; }
.cm-wordmark { font-size:30px; font-weight:800; letter-spacing:-1px; color:#fff; line-height:1; }
.cm-wordmark em { font-style:normal; color:var(--pink); }

/* search: pill with a magnifier (works with both old and new Streamlit input markup) */
.st-key-global_search [data-testid="stTextInputRootElement"],
.st-key-global_search div[data-baseweb="base-input"],
.st-key-global_search div[data-baseweb="input"] {
  background:#fff !important; border:0 !important; border-radius:999px !important; min-height:46px;
}
.st-key-global_search div[data-baseweb="base-input"], .st-key-global_search div[data-baseweb="input"] { box-shadow:none !important; }
.st-key-global_search input {
  color:#15141f !important; background:transparent !important; font-weight:500; font-size:14.5px;
  padding-left:48px !important; height:46px;
  background-image:url("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='20' height='20' viewBox='0 0 24 24' fill='none' stroke='%23777' stroke-width='2.4' stroke-linecap='round'><circle cx='11' cy='11' r='7'/><path d='M20 20l-3.5-3.5'/></svg>") !important;
  background-repeat:no-repeat !important; background-position:18px center !important; background-size:20px !important;
}
.st-key-global_search input::placeholder { color:#7b7b88 !important; opacity:1; }
.st-key-global_search [data-testid="stTextInputRootElement"]:focus-within { box-shadow:0 0 0 3px rgba(255,186,222,.55) !important; }

/* account: round icon buttons on the right of the header */
.cm-user { display:flex; justify-content:flex-end; }
.cm-avatar { width:46px; height:46px; border-radius:50%; display:grid; place-items:center; background:var(--pink); color:#111; font-weight:800; font-size:18px; cursor:default; box-shadow:0 0 0 3px rgba(255,186,222,.25); }
[class*="st-key-acct_"] { display:flex; justify-content:flex-end; }
[class*="st-key-acct_"] button {
  width:46px !important; min-width:46px; height:46px; min-height:46px; padding:0 !important; border-radius:50% !important; border:0 !important;
  background:rgba(255,255,255,.10); color:#fff; display:flex; align-items:center; justify-content:center;
  transition:transform .18s, background-color .18s, box-shadow .18s;
}
[class*="st-key-acct_"] button > div { display:flex; align-items:center; justify-content:center; gap:0; margin:0; }
[class*="st-key-acct_"] button [data-testid="stIconMaterial"] { font-size:24px; margin:0; color:inherit; }
[class*="st-key-acct_"] button p { display:none; }                          /* icon only: the label stays as a tooltip */
[class*="st-key-acct_"] button:hover { transform:scale(1.06); box-shadow:0 0 0 3px rgba(255,186,222,.35); background:rgba(255,255,255,.18); }
.st-key-acct_login button, .st-key-acct_user button { background:var(--pink); color:#17151f; }
.st-key-acct_login button:hover, .st-key-acct_user button:hover { background:var(--pink2); }
.st-key-acct_user button p { display:block; margin:0; font-size:18px; font-weight:800; line-height:1; color:#17151f; }
/* never draw a focus rectangle around layout containers (some browsers make scroll areas focusable) */
div[tabindex]:focus, div[tabindex]:focus-visible, section[tabindex]:focus, section[tabindex]:focus-visible { outline:none !important; box-shadow:none; }

/* page tabs are buttons in a row of auto-width columns */
.st-key-navtabs [data-testid="stHorizontalBlock"] { gap:8px; flex-wrap:nowrap; overflow-x:auto; padding-bottom:2px; }
.st-key-navtabs [data-testid="stColumn"], .st-key-navtabs [data-testid="column"] { flex:0 0 auto !important; width:auto !important; min-width:0 !important; }
[class*="st-key-nav_"] button { min-height:38px; padding:0 20px; font-size:13.5px; font-weight:500; white-space:nowrap; background:rgba(255,255,255,.07); color:#dcdcdc; }
[class*="st-key-nav_"] button:hover { background:rgba(255,255,255,.14); color:#fff; }
[class*="st-key-nav_"] button[kind="primary"], [class*="st-key-nav_"] [data-testid="stBaseButton-primary"] { background:var(--pink); color:#111; font-weight:700; box-shadow:none; }

/* ---------- type ---------- */
.cm-kicker { display:inline-flex; align-items:center; gap:8px; font-size:12px; font-weight:700; letter-spacing:2.4px; text-transform:uppercase; color:var(--pink); }
.cm-dot { width:4px; height:16px; border-radius:2px; background:var(--pink); }
.cm-h2 { font-weight:800; font-size:clamp(34px,4vw,56px); line-height:1.05; letter-spacing:-1.5px; margin:12px 0 10px; }
.cm-h2 em { font-style:normal; color:var(--pink); }
.cm-lead { color:#d5d5de; font-size:14.5px; line-height:1.7; max-width:560px; margin:0 0 6px; }
.cm-muted { color:var(--muted); font-size:13px; }
.cm-section { display:flex; align-items:baseline; justify-content:space-between; gap:16px; margin:30px 0 14px; }
.cm-section-title { font-size:24px; font-weight:700; color:var(--pink); letter-spacing:-.3px; }
.cm-section-sub { color:var(--dim); font-size:12.5px; font-weight:500; }
.cm-page-hero { padding:6px 0 8px; margin-bottom:4px; }

/* ---------- spotlight banner ---------- */
.st-key-hero {
  --c1:#2a2340; --c2:#6a4c93; --letter:"C";
  position:relative; overflow:hidden; border-radius:14px; min-height:440px; padding:clamp(22px,3.6vw,54px);
  display:flex; flex-direction:column; justify-content:flex-end; background:#191828;
}
.st-key-hero > * { position:relative; z-index:2; }
.st-key-hero::before {            /* gradient art on the right, fading to the left */
  content:""; position:absolute; top:0; bottom:0; right:0; width:68%; z-index:0;
  background-color:#191828;
  background-image:linear-gradient(90deg,#201f31 0%,rgba(32,31,49,.72) 30%,rgba(32,31,49,.08) 100%),radial-gradient(70% 70% at 70% 30%,var(--c2),transparent 70%),linear-gradient(160deg,var(--c1),#12111c 110%);
  background-position:center,right center;
  background-size:100% 100%,auto 100%,auto 100%;
  background-repeat:no-repeat;
}
.st-key-hero::after {             /* big letter + bottom fade */
  content:var(--letter); position:absolute; inset:0; z-index:1; pointer-events:none;
  display:flex; align-items:center; justify-content:flex-end; padding-right:8%;
  font-size:clamp(220px,28vw,420px); font-weight:800; line-height:1; letter-spacing:-10px; color:rgba(255,255,255,.10);
  background:linear-gradient(180deg,transparent 68%,rgba(32,31,49,.9) 100%);
}
@keyframes cmFade { from { opacity:0; transform:translateY(10px); } to { opacity:1; transform:none; } }
.cm-spot-rank, .cm-bb-title, .cm-bb-meta, .st-key-hero .cm-lead { animation:cmFade .55s ease both; }
.cm-bb-title { animation-delay:.05s; } .cm-bb-meta { animation-delay:.1s; } .st-key-hero .cm-lead { animation-delay:.15s; }
.cm-spot-rank { color:var(--pink); font-weight:700; font-size:15px; margin-bottom:8px; }
.cm-bb-title { font-weight:800; font-size:clamp(36px,5vw,68px); line-height:1.02; letter-spacing:-2px; margin:0 0 14px; max-width:62%; text-shadow:0 4px 24px rgba(0,0,0,.45); }
.cm-bb-meta { display:flex; align-items:center; flex-wrap:wrap; gap:14px; margin:0 0 14px; font-size:13.5px; font-weight:500; color:#e8e8ee; }
.cm-pill { padding:2px 9px; border-radius:6px; font-size:12px; font-weight:700; color:#111; }
.cm-pill-hd { background:var(--pink); }
.cm-pill-star { background:var(--green); }
.cm-dots { display:flex; gap:7px; margin:6px 0 14px; }
.cm-dots i { width:8px; height:8px; border-radius:99px; background:rgba(255,255,255,.28); transition:all .3s; }
.cm-dots i.on { width:26px; background:var(--pink); }

/* ---------- image-free movie cards ---------- */
.cm-card {
  position:relative; display:flex; flex-direction:column; justify-content:space-between;
  width:100%; max-width:200px; aspect-ratio:2/2.7; padding:10px; border-radius:12px; overflow:hidden;
  box-shadow:0 6px 16px rgba(0,0,0,.3); transition:transform .2s,box-shadow .2s;
}
.cm-card::before {
  content:""; position:absolute; width:90px; height:90px; border-radius:50%;
  background:radial-gradient(circle,rgba(228,181,106,.46) 0%,rgba(139,91,36,.2) 48%,transparent 76%);
  top:-34px; right:-30px; pointer-events:none;
}
.cm-card-letter {
  position:absolute; z-index:0; top:12px; right:5px; pointer-events:none; user-select:none;
  color:rgba(228,181,106,.11); font:600 136px/1 'Fraunces',Georgia,serif;
  text-shadow:0 0 24px rgba(228,181,106,.16);
}
.cm-card:hover { transform:translateY(-2px); box-shadow:0 10px 24px rgba(0,0,0,.4); }
[data-testid="stVerticalBlock"]:has(> [data-testid="stElementContainer"] > [data-testid="stMarkdown"] .cm-card) {
  gap:22px;
}
.cm-card-head { position:relative; z-index:1; display:flex; justify-content:space-between; align-items:flex-start; gap:6px; min-height:20px; }
.cm-card-body { position:relative; z-index:1; min-width:0; }
.cm-card-badges { display:flex; gap:4px; flex-wrap:wrap; min-width:0; }
.cm-pb { font-size:10.5px; font-weight:700; padding:2px 7px; border-radius:5px; color:#111; line-height:1.5; white-space:nowrap; }
.cm-pb-green { background:rgba(176,227,175,.74); } .cm-pb-blue { background:rgba(185,231,255,.74); }
.cm-pb-pink { background:rgba(255,186,222,.74); } .cm-pb-lime { background:rgba(202,233,98,.74); }
.cm-rankpill { position:relative; z-index:1; background:rgba(255,186,222,.78); color:#3a1328; font-weight:700; font-size:11px; padding:2px 7px; border-radius:6px; flex:0 0 auto; }
.cm-status { position:relative; top:auto; right:auto; left:auto; z-index:1; margin-left:auto; font-size:10px; font-weight:700; padding:3px 7px; border-radius:6px; background:rgba(0,0,0,.3); color:#fff; border:1px solid rgba(255,255,255,.2); text-align:right; }
.cm-status-watching { background:#b9e7ff; color:#17151f; border:0; } .cm-status-watched { background:#cae962; color:#17151f; border:0; }
.cm-card-title { min-height:3.3em; font-size:clamp(14px,1.35vw,19px); font-weight:500; line-height:1.1; color:#fff; letter-spacing:-.3px; display:-webkit-box; -webkit-line-clamp:3; -webkit-box-orient:vertical; overflow:hidden; }
.cm-card-meta { margin-top:4px; font-size:11px; color:rgba(255,255,255,.7); }
.cm-card-footer { display:flex; align-items:center; gap:8px; min-height:38px; margin-top:8px; }
.cm-match-ring { display:flex; align-items:center; gap:8px; flex:0 0 auto; }
.cm-match-ring svg { display:block; flex:none; }
.cm-match-ring small { font-size:11px; color:rgba(255,255,255,.8); line-height:1.2; }
.cm-match-ring small b { font-size:15px; font-weight:500; color:#fff; }
.cm-card-note { margin-top:5px; font-size:11.5px; line-height:1.4; color:var(--pink); display:-webkit-box; -webkit-line-clamp:2; -webkit-box-orient:vertical; overflow:hidden; }

/* ---------- sidebar boxes ---------- */
.cm-box, .st-key-side_genres { background:var(--panel); border-radius:14px; padding:18px 18px 10px; margin-bottom:26px; }
.st-key-side_genres, .st-key-side_top { margin-top:38px; }
.cm-box-title { color:var(--pink); font-weight:700; font-size:20px; margin-bottom:10px; }
.cm-li { display:flex; align-items:center; gap:10px; min-height:66px; padding:9px 10px; margin:7px 0; border:1px solid rgba(255,255,255,.045); border-radius:10px; background:rgba(14,14,24,.34); transition:background .18s,border-color .18s; }
.cm-li:hover { background:rgba(14,14,24,.52); border-color:rgba(255,255,255,.09); }
.cm-li-rank { font-weight:700; font-size:14px; color:var(--dim); width:25px; flex:0 0 auto; text-align:center; }
.cm-li:nth-child(-n+4) .cm-li-rank { color:#c59aae; }
.cm-li-body { min-width:0; flex:1; }
.cm-li-title { font-weight:600; font-size:12.5px; line-height:1.25; display:-webkit-box; -webkit-line-clamp:2; -webkit-box-orient:vertical; overflow:hidden; }
.cm-li-meta { display:flex; align-items:center; gap:5px; margin-top:5px; color:var(--muted); font-size:10.5px; flex-wrap:wrap; }

/* ---------- tiles ---------- */
.cm-chip { display:inline-block; padding:4px 11px; border-radius:99px; font-size:11.5px; font-weight:600; background:rgba(255,255,255,.09); color:#e8e8ee; }
.cm-chip-soft { margin:0 6px 4px 0; }
.cm-stat { position:relative; border-radius:14px; padding:18px 20px; min-height:98px; background:var(--panel); transition:background .2s; }
.cm-stat:hover { background:var(--panel2); }
.cm-stat-glyph { position:absolute; top:14px; right:16px; color:var(--pink); font-size:14px; }
.cm-stat-num { font-size:32px; font-weight:800; letter-spacing:-1px; line-height:1.1; }
.cm-stat-label { margin-top:6px; font-size:11px; font-weight:600; letter-spacing:1.2px; text-transform:uppercase; color:var(--muted); }
.cm-step { border-radius:14px; padding:22px; background:var(--panel); height:100%; }
.cm-step-num { font-size:40px; font-weight:800; color:var(--pink); line-height:1; }
.cm-step-title { font-weight:700; font-size:16px; margin:8px 0 6px; }
.cm-step-text { color:var(--muted); font-size:13.5px; line-height:1.65; }
.cm-empty { text-align:center; padding:56px 20px; border-radius:14px; background:var(--panel); }
.cm-empty-glyph { font-size:38px; color:var(--pink); }
.cm-empty-title { font-size:24px; font-weight:700; margin:10px 0 6px; }
.cm-empty-text { color:var(--muted); max-width:440px; margin:0 auto; line-height:1.65; font-size:14px; }
.cm-taste { display:flex; justify-content:space-between; align-items:center; gap:20px; flex-wrap:wrap; padding:14px 18px; margin:14px 0 4px; border-radius:14px; background:var(--panel); }
.cm-taste-label { font-weight:700; font-size:13px; margin-right:10px; }
.cm-taste-meta { color:var(--muted); font-size:13px; margin-top:3px; }
.cm-taste-chips { display:flex; align-items:center; flex-wrap:wrap; }

/* ---------- similarity lab ---------- */
.cm-sim { border-radius:16px; padding:28px 30px; background:linear-gradient(135deg,#3a2540,var(--panel) 58%); }
.cm-sim-label { font-size:11px; font-weight:700; letter-spacing:2px; text-transform:uppercase; color:var(--muted); }
.cm-sim-num { font-size:clamp(52px,6vw,88px); font-weight:800; letter-spacing:-3px; line-height:1.05; margin:6px 0 0; }
.cm-sim-verdict { font-size:17px; font-weight:600; margin-bottom:22px; color:var(--pink); }
.cm-gauge-track { position:relative; height:8px; border-radius:99px; background:linear-gradient(90deg,#6aa9ff 0%,#4a4b5e 50%,var(--pink) 100%); }
.cm-gauge-mid { position:absolute; left:50%; top:-5px; bottom:-5px; width:2px; background:rgba(255,255,255,.45); }
.cm-gauge-marker { position:absolute; top:50%; width:20px; height:20px; border-radius:50%; background:#fff; border:4px solid var(--pinkdeep); transform:translate(-50%,-50%); }
.cm-gauge-scale { display:flex; justify-content:space-between; margin:12px 0 16px; font-size:11.5px; color:var(--dim); font-weight:600; }
.cm-compare { border-radius:14px; overflow:hidden; background:var(--panel); }
.cm-compare-head, .cm-compare-row { display:grid; grid-template-columns:2.2fr 1.3fr 1.3fr .8fr; gap:16px; align-items:center; padding:12px 20px; }
.cm-compare-head { font-size:11px; font-weight:700; letter-spacing:1.3px; text-transform:uppercase; color:var(--dim); border-bottom:1px solid var(--line); }
.cm-compare-row { border-bottom:1px solid var(--line); }
.cm-compare-row:last-child { border-bottom:0; }
.cm-compare-title { font-weight:600; font-size:13.5px; }
.cm-bar { position:relative; height:24px; border-radius:99px; background:rgba(255,255,255,.08); overflow:hidden; }
.cm-bar i { position:absolute; inset:0 auto 0 0; border-radius:99px; background:var(--pinkdeep); }
.cm-bar b { position:relative; display:block; padding:4px 12px; font-size:12px; text-align:right; }
.cm-tag { justify-self:end; font-size:11px; font-weight:700; padding:3px 10px; border-radius:99px; background:rgba(255,255,255,.08); color:var(--muted); }
.cm-tag-agree { background:rgba(176,227,175,.16); color:var(--green); }
.cm-tag-split { background:rgba(255,159,159,.16); color:#ff9f9f; }

/* ---------- evaluation histogram ---------- */
.cm-hist { display:flex; gap:12px; align-items:flex-end; height:220px; padding:20px 22px 14px; border-radius:14px; background:var(--panel); }
.cm-hist-col { flex:1; height:100%; display:flex; flex-direction:column; align-items:center; justify-content:flex-end; gap:8px; }
.cm-hist-count { font-size:12px; font-weight:700; color:var(--muted); }
.cm-hist-bar { width:100%; flex:1; display:flex; align-items:flex-end; }
.cm-hist-bar i { display:block; width:100%; min-height:3px; border-radius:8px 8px 3px 3px; background:var(--pink); }
.cm-hist-label { font-size:11.5px; color:var(--dim); font-weight:600; }

.cm-footer { display:flex; justify-content:space-between; gap:16px; flex-wrap:wrap; margin-top:56px; padding-top:22px; border-top:1px solid var(--line); color:var(--dim); font-size:12.5px; }
.cm-footer span:first-child { font-size:20px; font-weight:800; letter-spacing:-.5px; color:var(--pink); }

/* ---------- Streamlit widgets ---------- */
.stButton > button, [data-testid="stDownloadButton"] > button {
  min-height:42px; border-radius:999px; font-weight:600; font-size:14px; color:#fff; padding:0 20px;
  background:rgba(255,255,255,.10); border:0; transition:background .18s, transform .18s;
}
.stButton > button:hover, [data-testid="stDownloadButton"] > button:hover { background:rgba(255,255,255,.18); color:#fff; transform:translateY(-1px); }
.stButton > button:active { transform:scale(.98); }
.stButton > button[kind="primary"], [data-testid="stBaseButton-primary"] { background:var(--pink); color:#111; font-weight:700; }
.stButton > button[kind="primary"]:hover, [data-testid="stBaseButton-primary"]:hover { background:var(--pink2); color:#111; }
.st-key-hero button[kind="primary"], .st-key-hero [data-testid="stBaseButton-primary"] { min-height:48px; font-size:15px; }
.st-key-hero button[kind="secondary"], .st-key-hero [data-testid="stBaseButton-secondary"] { min-height:48px; font-size:15px; }
[class*="st-key-spot_"] button { min-height:44px; width:44px; padding:0; border-radius:12px; font-size:22px; font-weight:400; background:rgba(255,255,255,.14); }
[class*="st-key-spot_"] button:hover { background:var(--pink); color:#111; }
.stButton > button:disabled { opacity:.6; transform:none; }
[class*="st-key-add_"] button, [class*="st-key-rm_"] button { min-height:34px; margin-top:0; padding:0 14px; font-size:12.5px; border-radius:10px; background:rgba(255,255,255,.07); }
[class*="st-key-add_"] button:disabled { color:var(--green); background:rgba(176,227,175,.10); opacity:1; }
[class*="st-key-gen_"] button { justify-content:flex-start; min-height:34px; padding:0 8px; background:transparent; font-weight:600; font-size:13.5px; border-radius:8px; }
[class*="st-key-gen_"] button:hover { background:rgba(255,255,255,.08); transform:none; }
[class*="st-key-gen_"] button > div, [class*="st-key-gen_"] button p { width:100%; text-align:left; justify-content:flex-start; }

input, textarea, button, select { font-family:var(--sans) !important; }
[data-testid="stTextInputRootElement"], div[data-baseweb="select"] > div, div[data-baseweb="textarea"] { border-radius:12px !important; border-color:var(--line2) !important; background:#2f3036 !important; }
[data-testid="stTextInputRootElement"] div[data-baseweb="base-input"], div[data-baseweb="input"] { background:transparent !important; border-radius:12px !important; }
[data-testid="stTextInputRootElement"]:focus-within, div[data-baseweb="select"] > div:focus-within { border-color:var(--pink) !important; }
[data-testid="stWidgetLabel"] p { font-size:12px; font-weight:600; letter-spacing:.8px; text-transform:uppercase; color:var(--muted); }
/* for you + my list */
.cm-prof { display:grid; grid-template-columns:260px 1fr 260px; gap:30px; align-items:center; padding:22px 26px; margin:14px 0 6px; border-radius:20px; background:var(--panel); }
.cm-prof-id { display:flex; gap:16px; align-items:center; }
.cm-avl { width:60px; height:60px; border-radius:50%; background:linear-gradient(135deg,var(--pink),#b9a6ff); color:#17151f; font-weight:800; font-size:20px; display:flex; align-items:center; justify-content:center; flex:none; }
.cm-prof-h { font-size:13px; font-weight:700; margin-bottom:8px; }
.cm-gbar { display:flex; align-items:center; gap:12px; font-size:12.5px; margin:7px 0; color:#dcdce4; }
.cm-gbar span { width:76px; } .cm-gbar b { width:38px; text-align:right; color:var(--muted); font-weight:500; }
.cm-gbar div { flex:1; height:9px; border-radius:9px; background:rgba(255,255,255,.1); overflow:hidden; } .cm-gbar div i { display:block; height:100%; border-radius:9px; }
.cm-meter { height:10px; border-radius:9px; background:rgba(255,255,255,.1); overflow:hidden; margin:8px 0; } .cm-meter i { display:block; height:100%; background:linear-gradient(90deg,#ffbade,#cae962); }
.cm-ng { padding:16px; border-radius:16px; background:var(--panel); display:flex; flex-direction:column; gap:10px; min-height:132px; }
.cm-ng-top { display:flex; gap:12px; align-items:center; } .cm-av2 { width:40px; height:40px; border-radius:50%; display:flex; align-items:center; justify-content:center; font-weight:800; font-size:14px; color:#17151f; }
.cm-ng-name { font-weight:700; font-size:14px; } .cm-ng-sim { font-size:12px; color:var(--pink); } .cm-ng-sub { font-size:11.5px; color:var(--dim); }
.cm-minis { display:flex; gap:6px; } .cm-minis div { width:38px; height:54px; border-radius:7px; }
.cm-upnext { display:flex; gap:22px; align-items:center; padding:16px 22px; border-radius:18px; border:1px solid rgba(255,186,222,.3); background:linear-gradient(110deg,rgba(255,186,222,.14),var(--panel) 60%); }
.cm-upnext-art { width:70px; height:98px; border-radius:12px; flex:none; background:linear-gradient(160deg,var(--c1),var(--c2)); display:flex; align-items:center; justify-content:center; font-size:34px; font-weight:800; color:rgba(255,255,255,.35); }
.cm-upnext-tag { font-size:12px; color:var(--pink); font-weight:700; margin-bottom:4px; } .cm-upnext-title { font-size:22px; font-weight:800; margin-bottom:4px; }
.st-key-mltabs { margin:20px 0 16px; }
.st-key-upnext { margin:0 0 24px; }
.st-key-mltabs button { min-height:38px; padding:0 14px; font-size:13px; white-space:nowrap; }
[class*="st-key-mlw_"] button, [class*="st-key-mlp_"] button, [class*="st-key-mlx_"] button { min-height:34px; padding:0 6px; font-size:12px; white-space:nowrap; }
@media (max-width:900px) { .cm-prof { grid-template-columns:1fr; } }
/* genre tiles (Movies page = gt_, Home page = hg_) */
[class*="st-key-gt_"] button, [class*="st-key-hg_"] button { position:relative; overflow:hidden; width:100%; height:84px; min-height:84px; border-radius:14px !important;
  display:flex; align-items:flex-end; justify-content:flex-start; padding:0 14px 29px; color:#fff; font-size:14px; font-weight:600; text-align:left; }
[class*="st-key-gt_"] button:hover, [class*="st-key-hg_"] button:hover { transform:translateY(-2px); filter:brightness(1.12); color:#fff; }
[class*="st-key-gt_"] button > div, [class*="st-key-hg_"] button > div, [class*="st-key-gt_"] button p, [class*="st-key-hg_"] button p { width:100%; text-align:left; justify-content:flex-start; margin:0; }
[class*="st-key-gt_"] button::after, [class*="st-key-hg_"] button::after { position:absolute; left:14px; bottom:11px; font-size:11.5px; font-weight:400; opacity:.78; }
[class*="st-key-gt_"] button::before, [class*="st-key-hg_"] button::before { position:absolute; top:9px; left:11px; width:20px; height:20px; border-radius:50%; background:var(--pink);
  color:#17151f; font-size:12px; font-weight:800; display:flex; align-items:center; justify-content:center; }
.st-key-gt_more, .st-key-home_allgen { margin-top:-12px; }
.st-key-gt_more button, .st-key-home_allgen button { background:transparent; color:var(--pink); min-height:34px; padding:0 4px; justify-content:flex-start; font-size:13px; }
.st-key-gt_more button:hover, .st-key-home_allgen button:hover { background:transparent; color:var(--pink2); }
.st-key-sortbar { margin:6px 0 4px; }
.st-key-sortbar .cm-sortlabel { font-size:13px; color:var(--muted); line-height:38px; white-space:nowrap; }
[class*="st-key-sort_"] button { min-height:38px; padding:0 14px; font-size:13px; white-space:nowrap; }
.st-key-panel, .st-key-toolbar { border-radius:14px; padding:16px 20px 6px; background:var(--panel); }
[data-testid="stMetric"] { background:var(--panel); border-radius:14px; padding:14px 16px; }
[data-testid="stExpander"] { border:0; border-radius:14px; background:var(--panel); overflow:hidden; }
[data-testid="stDataFrame"] { border-radius:14px; overflow:hidden; }
[data-testid="stAlert"] { border-radius:14px; }
[data-testid="stFileUploaderDropzone"] { background:#2f3036; border:1px dashed #5a5b66; border-radius:14px; }
.stTabs [data-baseweb="tab-list"] { gap:6px; border-bottom:1px solid var(--line); }
.stTabs [data-baseweb="tab"] { color:var(--muted); font-weight:600; background:transparent; }
.stTabs [aria-selected="true"] { color:var(--pink); }
.stTabs [data-baseweb="tab-highlight"] { background:var(--pink); height:3px; }
hr { border-color:var(--line) !important; }
a { color:var(--pink); }

/* ---------- login / sign-up ---------- */
.st-key-auth_card { background:var(--panel); border-radius:18px; padding:28px 28px 16px; margin-top:18px; box-shadow:0 20px 50px rgba(0,0,0,.35); }
.cm-auth-head { text-align:center; margin-bottom:12px; }
.cm-auth-icon { width:64px; height:64px; margin:0 auto 12px; border-radius:50%; display:grid; place-items:center; font-size:28px; background:rgba(255,186,222,.14); border:1px solid rgba(255,186,222,.35); }
.cm-auth-title { font-size:26px; font-weight:800; letter-spacing:-.6px; margin-bottom:4px; }

/* ---------- responsive ---------- */
@media (max-width:900px) {
  .block-container, [data-testid="stMainBlockContainer"] { padding:.6rem 1rem 2.5rem; }
  .cm-bb-title { max-width:100%; } .st-key-hero::before { width:100%; opacity:.5; }
  .st-key-hero { min-height:380px; }
  .cm-compare-head, .cm-compare-row { grid-template-columns:1.6fr 1fr 1fr; }
  .cm-compare-head span:last-child, .cm-compare-row .cm-tag { display:none; }
  .cm-section { flex-direction:column; gap:4px; }
}

/* ---------- CineMatch Studio refresh ---------- */
:root {
  --bg:#f3f5fa; --deep:#ffffff; --panel:#ffffff; --panel2:#edf0f7;
  --line:rgba(22,31,54,.09); --line2:rgba(22,31,54,.17);
  --text:#192238; --muted:#667189; --dim:#8791a5;
  --pink:#6557df; --pink2:#5142c9; --pinkdeep:#493ab9;
  --green:#d5ef89; --blue:#d9eaff; --lime:#c9f16a;
  --sans:'Inter','Segoe UI',system-ui,-apple-system,Arial,sans-serif;
}

html, body, .stApp, [class*="css"] { font-family:var(--sans); }
.stApp {
  color:var(--text);
  background:
    radial-gradient(ellipse at 9% 0%,rgba(101,87,223,.075),transparent 30rem),
    radial-gradient(ellipse at 100% 20%,rgba(201,241,106,.10),transparent 25rem),
    var(--bg);
}
.block-container, [data-testid="stMainBlockContainer"] { max-width:1540px; padding:1.1rem 3rem 3.5rem; }
::selection { background:rgba(101,87,223,.2); }
::-webkit-scrollbar-thumb { background:#c5cada; border-radius:10px; }

.st-key-nav {
  padding:12px 0 15px; margin-bottom:18px;
  border-bottom:1px solid var(--line);
}
.cm-wordmark { color:#172039; font-size:29px; font-weight:850; letter-spacing:-1.6px; }
.cm-wordmark em { color:var(--pink); }
.st-key-global_search [data-testid="stTextInputRootElement"],
.st-key-global_search div[data-baseweb="base-input"],
.st-key-global_search div[data-baseweb="input"] {
  min-height:46px; background:#fff !important; border:1px solid var(--line) !important;
  border-radius:14px !important; box-shadow:0 4px 16px rgba(30,40,70,.045) !important;
}
.st-key-global_search input { color:var(--text) !important; }
.st-key-global_search input::placeholder { color:#8b93a5 !important; }
.st-key-global_search [data-testid="stTextInputRootElement"]:focus-within {
  box-shadow:0 0 0 3px rgba(101,87,223,.14) !important; border-color:var(--pink) !important;
}
[class*="st-key-acct_"] button {
  width:44px !important; min-width:44px; height:44px; min-height:44px;
  border-radius:14px !important; background:#fff; color:var(--text);
  border:1px solid var(--line) !important; box-shadow:0 3px 12px rgba(30,40,70,.05);
}
[class*="st-key-acct_"] button:hover {
  transform:translateY(-2px); background:#f2f0ff; color:var(--pink);
  box-shadow:0 7px 16px rgba(101,87,223,.15);
}
.st-key-acct_login button, .st-key-acct_user button {
  background:var(--pink); color:#fff; border-color:var(--pink) !important;
}
.st-key-acct_login button:hover, .st-key-acct_user button:hover { background:var(--pink2); color:#fff; }
.st-key-navtabs { margin-top:10px; }
.st-key-navtabs [data-testid="stHorizontalBlock"] { gap:8px; }
[class*="st-key-nav_"] button {
  min-height:38px; padding:0 17px; color:#59637a; background:transparent;
  border:1px solid transparent; font-size:13px; font-weight:650;
  transition:all .18s ease;
}
[class*="st-key-nav_"] button:hover { color:var(--pink); background:#fff; border-color:var(--line); }
[class*="st-key-nav_"] button[kind="primary"],
[class*="st-key-nav_"] [data-testid="stBaseButton-primary"] {
  color:#fff; background:var(--pink); border-color:var(--pink); box-shadow:0 5px 13px rgba(101,87,223,.2);
}

.cm-kicker { color:var(--pink); }
.cm-dot { background:var(--pink); }
.cm-h2 { color:var(--text); letter-spacing:-1.8px; }
.cm-h2 em { color:var(--pink); }
.cm-lead { color:#5f6b82; }
.cm-muted, .cm-taste-meta { color:var(--muted); }
.cm-section { margin:34px 0 15px; }
.cm-section-title { color:var(--text); font-size:23px; letter-spacing:-.7px; }
.cm-section-sub { color:var(--muted); font-size:12.5px; }
.cm-page-hero {
  padding:26px 30px 24px; margin:4px 0 18px; border-radius:20px;
  border:1px solid rgba(101,87,223,.10);
  background:linear-gradient(115deg,#fff 0%,#f2f0ff 65%,#f4f9e8 100%);
  box-shadow:0 9px 26px rgba(30,40,70,.045);
}

.st-key-hero {
  min-height:420px; padding:clamp(28px,4vw,58px);
  border:1px solid rgba(255,255,255,.1); border-radius:24px;
  background:#10182b; box-shadow:0 24px 55px rgba(25,34,56,.19);
}
.st-key-hero::before {
  width:76%; opacity:1;
  background-color:#10182b;
  background-image:
    linear-gradient(90deg,#10182b 0%,rgba(16,24,43,.68) 34%,rgba(16,24,43,.03) 100%),
    radial-gradient(ellipse at 75% 25%,var(--c2),transparent 52%),
    radial-gradient(ellipse at 78% 88%,rgba(201,241,106,.2),transparent 42%),
    linear-gradient(145deg,var(--c1),#11182a 78%);
  background-size:100% 100%,100% 100%,100% 100%,100% 100%;
}
.st-key-hero::after {
  color:rgba(255,255,255,.13);
  background:linear-gradient(180deg,transparent 58%,rgba(10,16,30,.84) 100%);
}
.cm-spot-rank {
  display:inline-flex; align-items:center; width:max-content;
  padding:7px 11px; margin-bottom:14px; border-radius:99px;
  color:#e4ff9d; background:rgba(201,241,106,.12); border:1px solid rgba(201,241,106,.24);
  font-size:12px; letter-spacing:.3px;
}
.cm-bb-title { max-width:65%; color:#fff; font-size:clamp(38px,5.2vw,72px); letter-spacing:-2.8px; }
.st-key-hero .cm-lead { color:rgba(244,247,255,.78); }
.cm-bb-meta { color:#e0e5f0; gap:10px; }
.cm-pill { padding:5px 10px; border-radius:99px; }
.cm-pill-hd { background:#d6f187; color:#273311; }
.cm-pill-star { background:#fff; color:#172039; }
.cm-dots { gap:7px; margin-top:12px; }
.cm-dots i { background:rgba(255,255,255,.32); }
.cm-dots i.on { background:#d6f187; box-shadow:0 0 13px rgba(214,241,135,.45); }
.st-key-hero .stButton > button[kind="primary"], .st-key-hero [data-testid="stBaseButton-primary"] {
  background:#d6f187; color:#1e2b12; border:0; box-shadow:0 9px 22px rgba(201,241,106,.16);
}
.st-key-hero .stButton > button[kind="primary"]:hover, .st-key-hero [data-testid="stBaseButton-primary"]:hover {
  background:#e4ff9d; color:#1e2b12;
}
.st-key-hero button[kind="secondary"], .st-key-hero [data-testid="stBaseButton-secondary"] {
  color:#fff; background:rgba(255,255,255,.12); border:1px solid rgba(255,255,255,.15);
}
.st-key-hero button, .st-key-hero button > div, .st-key-hero button p { white-space:nowrap; }
[class*="st-key-spot_"] button {
  width:42px; min-height:42px; border-radius:14px;
  color:#fff; background:rgba(255,255,255,.14); border:1px solid rgba(255,255,255,.16);
}
[class*="st-key-spot_"] button:hover { color:#172039; background:#d6f187; }

.cm-stat {
  min-height:104px; padding:19px 21px; border:1px solid var(--line);
  background:#fff; box-shadow:0 7px 20px rgba(30,40,70,.04);
}
.cm-stat:hover { transform:translateY(-3px); background:#fff; box-shadow:0 12px 24px rgba(30,40,70,.08); }
.cm-stat-glyph { color:var(--pink); }
.cm-stat-num { color:var(--text); font-size:30px; }
.cm-stat-label { color:var(--muted); letter-spacing:.8px; }
.cm-step, .cm-empty, .cm-box, .st-key-side_genres {
  border:1px solid var(--line); background:#fff; box-shadow:0 8px 24px rgba(30,40,70,.045);
}
.cm-step-num, .cm-empty-glyph { color:var(--pink); }
.cm-step-title, .cm-empty-title { color:var(--text); }
.cm-step-text, .cm-empty-text { color:var(--muted); }
.cm-box { border-radius:18px; padding:19px 17px 13px; }
.cm-box-title { color:var(--text); font-size:18px; letter-spacing:-.4px; }
.cm-li {
  min-height:64px; background:#f7f8fc; border:1px solid #edf0f6;
  border-radius:12px; transition:transform .18s,border-color .18s,background .18s;
}
.cm-li:hover { transform:translateX(3px); background:#f2f0ff; border-color:#ded9ff; }
.cm-li-rank, .cm-li:nth-child(-n+4) .cm-li-rank { color:var(--pink); }
.cm-li-title { color:var(--text); }
.cm-li-meta { color:var(--muted); }

.cm-card {
  border:1px solid rgba(255,255,255,.18); border-radius:16px;
  box-shadow:0 9px 20px rgba(23,32,57,.16);
  transition:transform .22s ease,box-shadow .22s ease,filter .22s ease;
}
.cm-card:hover {
  transform:translateY(-5px) scale(1.015);
  box-shadow:0 17px 32px rgba(23,32,57,.24); filter:saturate(1.12);
}
.cm-card-title { font-weight:650; }
.cm-pb-green { background:#d8f39a; color:#273316; }
.cm-pb-blue { background:#d9eaff; color:#213c67; }
.cm-pb-pink { background:#f4e3ff; color:#573d78; }
.cm-pb-lime { background:#e5f6b8; color:#354617; }
.cm-rankpill { background:#d6f187; color:#263614; }
.cm-status-watching { background:#d9eaff; color:#213c67; }
.cm-status-watched { background:#d6f187; color:#263614; }
.cm-card-note { color:#e1f59d; }
[class*="st-key-add_"] button, [class*="st-key-rm_"] button {
  min-height:35px; border:1px solid var(--line) !important; border-radius:11px;
  color:#5e6880; background:#fff; font-weight:650;
}
[class*="st-key-add_"] button:hover, [class*="st-key-rm_"] button:hover {
  color:var(--pink); background:#f2f0ff; border-color:#d8d2ff !important;
}
[class*="st-key-add_"] button:disabled {
  color:#52721b; background:#edf7d9; border-color:#e1edc7 !important;
}

.cm-chip { color:#4e5870; background:#eef0f7; }
.cm-stat, .cm-step, .cm-ng, .cm-prof, .cm-taste, .cm-upnext,
.cm-compare, .cm-hist, [data-testid="stMetric"] {
  border:1px solid var(--line); background:#fff; box-shadow:0 8px 22px rgba(30,40,70,.04);
}
.cm-ng { min-height:140px; border-radius:17px; }
.cm-ng-name, .cm-prof-h, .cm-taste-label, .cm-upnext-title { color:var(--text); }
.cm-ng-sim, .cm-upnext-tag { color:var(--pink); }
.cm-ng-sub { color:var(--muted); }
.cm-avl { background:linear-gradient(135deg,#d9d4ff,#d6f187); color:#28304b; }
.cm-upnext { border-color:#ded9ff; background:linear-gradient(110deg,#f1efff,#fff 70%); }
.cm-upnext-art { box-shadow:0 8px 16px rgba(30,40,70,.12); }
.cm-sim { color:#fff; background:linear-gradient(130deg,#202a49,#37326f 62%,#5142c9); box-shadow:0 16px 34px rgba(49,43,113,.18); }
.cm-sim-verdict { color:#d6f187; }
.cm-gauge-track { background:linear-gradient(90deg,#81a9e8 0%,#cbd1dd 50%,#b5d65b 100%); }
.cm-gauge-marker { border-color:var(--pink); }
.cm-compare { overflow:hidden; }
.cm-compare-head { color:var(--muted); border-color:var(--line); }
.cm-compare-row { border-color:var(--line); }
.cm-compare-title { color:var(--text); }
.cm-bar { background:#eef0f7; }
.cm-bar i { background:var(--pink); }
.cm-tag { color:var(--muted); background:#f0f1f6; }
.cm-tag-agree { color:#416414; background:#edf7d9; }
.cm-tag-split { color:#9b3c46; background:#ffeded; }
.cm-hist { background:#fff; }
.cm-hist-count, .cm-hist-label { color:var(--muted); }
.cm-hist-bar i { background:linear-gradient(180deg,#9a8fff,var(--pink)); }
.cm-footer { border-color:var(--line); color:var(--muted); }
.cm-footer span:first-child { color:var(--pink); }

.stButton > button, [data-testid="stDownloadButton"] > button {
  min-height:41px; border-radius:12px; color:#536079; background:#fff;
  border:1px solid var(--line); box-shadow:0 3px 10px rgba(30,40,70,.035);
  transition:background .18s,color .18s,transform .18s,box-shadow .18s,border-color .18s;
}
.stButton > button:hover, [data-testid="stDownloadButton"] > button:hover {
  color:var(--pink); background:#f5f3ff; border-color:#ded9ff;
  transform:translateY(-1px); box-shadow:0 6px 15px rgba(101,87,223,.09);
}
.stButton > button[kind="primary"], [data-testid="stBaseButton-primary"] {
  color:#fff; background:var(--pink); border-color:var(--pink); box-shadow:0 6px 15px rgba(101,87,223,.19);
}
.stButton > button[kind="primary"]:hover, [data-testid="stBaseButton-primary"]:hover {
  color:#fff; background:var(--pink2); border-color:var(--pink2);
}
.stButton > button:focus-visible, [data-testid="stDownloadButton"] > button:focus-visible {
  outline:3px solid rgba(101,87,223,.25); outline-offset:2px;
}
[class*="st-key-gen_"] button { color:var(--pink); }
[class*="st-key-gen_"] button:hover { background:#f2f0ff; }
[class*="st-key-gt_"] button, [class*="st-key-hg_"] button {
  border:1px solid rgba(255,255,255,.18) !important; border-radius:16px !important;
  box-shadow:0 8px 17px rgba(23,32,57,.12);
  color:#fff !important; font-size:12px; word-break:normal; overflow-wrap:normal; hyphens:none;
}
[class*="st-key-gt_"] button p, [class*="st-key-hg_"] button p {
  color:#fff !important; white-space:nowrap; font-size:12px;
}
[class*="st-key-gt_"] button::before, [class*="st-key-hg_"] button::before {
  color:#273316; background:#d6f187;
}
.st-key-gt_more button, .st-key-home_allgen button {
  width:auto !important; min-width:0; max-width:max-content; height:auto !important; min-height:32px;
  padding:0 6px; color:var(--pink); background:transparent !important;
  border:0 !important; box-shadow:none !important; justify-content:flex-start;
}
.st-key-gt_more button p, .st-key-home_allgen button p {
  margin:0; color:var(--pink) !important; white-space:nowrap;
}
.st-key-gt_more button:hover, .st-key-home_allgen button:hover {
  color:var(--pink2); background:transparent !important; transform:none; box-shadow:none !important;
}
.st-key-sortbar .cm-sortlabel, [data-testid="stWidgetLabel"] p { color:var(--muted); }
.st-key-panel, .st-key-toolbar {
  border:1px solid var(--line); border-radius:17px; background:#fff;
  box-shadow:0 8px 22px rgba(30,40,70,.04);
}
[data-testid="stMetric"] { border-radius:15px; }
[data-testid="stMetricLabel"], [data-testid="stMetricValue"] { color:var(--text); }
[data-testid="stExpander"] { border:1px solid var(--line); border-radius:14px; background:#fff; }
[data-testid="stDataFrame"] { border:1px solid var(--line); border-radius:14px; overflow:hidden; }
[data-testid="stAlert"] { border-radius:14px; }
[data-testid="stFileUploaderDropzone"] { background:#fafaff; border:1px dashed #c9c4ef; border-radius:14px; }
.stTabs [data-baseweb="tab-list"] { gap:8px; border-bottom:1px solid var(--line); }
.stTabs [data-baseweb="tab"] { color:var(--muted); }
.stTabs [aria-selected="true"] { color:var(--pink); }
.stTabs [data-baseweb="tab-highlight"] { background:var(--pink); }
hr { border-color:var(--line) !important; }
a { color:var(--pink); }
input, textarea, button, select { font-family:var(--sans) !important; }
[data-testid="stTextInputRootElement"], div[data-baseweb="select"] > div,
div[data-baseweb="textarea"], [data-testid="stNumberInputField"] {
  color:var(--text) !important; background:#fff !important; border:1px solid var(--line2) !important;
  border-radius:12px !important;
}
[data-testid="stTextInputRootElement"] input, div[data-baseweb="select"] input,
div[data-baseweb="textarea"] textarea { color:var(--text) !important; }
[data-testid="stTextInputRootElement"]:focus-within,
div[data-baseweb="select"] > div:focus-within { border-color:var(--pink) !important; }
[data-testid="stWidgetLabel"] p { font-size:12px; font-weight:700; letter-spacing:.4px; text-transform:none; }
.st-key-auth_card {
  border:1px solid var(--line); border-radius:22px; background:#fff;
  box-shadow:0 22px 55px rgba(30,40,70,.12);
}
.cm-auth-icon { color:var(--pink); background:#f2f0ff; border-color:#ded9ff; }
.cm-auth-title { color:var(--text); }

@media (max-width:1000px) {
  .block-container, [data-testid="stMainBlockContainer"] { padding:.8rem 1.25rem 2.5rem; }
  .cm-prof { grid-template-columns:1fr; }
  .cm-page-hero { padding:22px; }
}
@media (max-width:700px) {
  .st-key-hero { min-height:380px; padding:25px 20px; }
  .st-key-hero::before { width:100%; opacity:.7; }
  .st-key-hero::after { font-size:clamp(200px,55vw,320px); }
  .cm-bb-title { max-width:100%; font-size:clamp(36px,10vw,54px); }
  .cm-section { flex-direction:column; align-items:flex-start; gap:3px; margin-top:27px; }
  .cm-section-title { font-size:21px; }
  .cm-compare-head, .cm-compare-row { grid-template-columns:1.4fr 1fr 1fr; gap:8px; padding:10px; }
  .cm-compare-head span:last-child, .cm-compare-row .cm-tag { display:none; }
  .cm-card { border-radius:13px; }
}
@media (prefers-reduced-motion:reduce) {
  *, *::before, *::after { scroll-behavior:auto !important; animation-duration:.01ms !important; transition-duration:.01ms !important; }
}

/* ---------- dark cinema palette ---------- */
:root {
  color-scheme:dark;
  --bg:#0d111b; --deep:#090d15; --panel:#171e2b; --panel2:#202a3a;
  --line:rgba(222,231,255,.09); --line2:rgba(222,231,255,.17);
  --text:#edf1fa; --muted:#a5b0c4; --dim:#7c879c;
  --pink:#a99bff; --pink2:#9382f4; --pinkdeep:#7768df;
  --green:#d6f187; --blue:#b9d8ff; --lime:#c9f16a;
}
.stApp {
  color:var(--text);
  background:
    radial-gradient(ellipse at 9% 0%,rgba(119,104,223,.13),transparent 30rem),
    radial-gradient(ellipse at 100% 20%,rgba(119,160,91,.08),transparent 25rem),
    var(--bg);
}
.cm-wordmark { color:#f4f6fc; }
.cm-lead, .cm-muted, .cm-taste-meta { color:#b5bfd1; }
.cm-section-title, .cm-step-title, .cm-empty-title, .cm-box-title,
.cm-li-title, .cm-ng-name, .cm-prof-h, .cm-taste-label, .cm-upnext-title { color:var(--text); }
.cm-section-sub, .cm-step-text, .cm-empty-text, .cm-li-meta, .cm-ng-sub { color:var(--muted); }
.cm-page-hero {
  border-color:rgba(169,155,255,.16);
  background:linear-gradient(115deg,#171d2a 0%,#211e36 65%,#1d2822 100%);
  box-shadow:0 12px 30px rgba(0,0,0,.18);
}
.st-key-global_search [data-testid="stTextInputRootElement"],
.st-key-global_search div[data-baseweb="base-input"],
.st-key-global_search div[data-baseweb="input"] {
  background:#171e2b !important; border-color:var(--line2) !important;
  box-shadow:0 4px 16px rgba(0,0,0,.18) !important;
}
.st-key-global_search input { color:#edf1fa !important; }
.st-key-global_search input::placeholder { color:#8792a8 !important; }
[class*="st-key-acct_"] button {
  color:var(--text); background:#171e2b; border-color:var(--line) !important;
  box-shadow:0 3px 12px rgba(0,0,0,.2);
}
[class*="st-key-acct_"] button:hover { color:#fff; background:#282443; }
[class*="st-key-nav_"] button { color:#c2cada; }
[class*="st-key-nav_"] button:hover { color:#fff; background:#171e2b; border-color:var(--line); }
.cm-stat, .cm-step, .cm-empty, .cm-box, .st-key-side_genres, .cm-ng,
.cm-prof, .cm-taste, .cm-compare, .cm-hist, [data-testid="stMetric"],
.st-key-panel, .st-key-toolbar, [data-testid="stExpander"] {
  color:var(--text); border-color:var(--line);
  background:#171e2b; box-shadow:0 9px 24px rgba(0,0,0,.19);
}
.cm-stat:hover { background:#202a3a; box-shadow:0 12px 26px rgba(0,0,0,.27); }
.cm-stat-label, .cm-stat-glyph, .cm-footer { color:var(--muted); }
.cm-li { color:var(--text); background:#111824; border-color:rgba(222,231,255,.07); }
.cm-li:hover { background:#211f35; border-color:rgba(169,155,255,.3); }
.cm-li-rank, .cm-li:nth-child(-n+4) .cm-li-rank { color:#b6aaff; }
.cm-pb-green { background:#35451f; color:#e4f6b8; }
.cm-pb-blue { background:#20334c; color:#d5e6ff; }
.cm-pb-pink { background:#382c4b; color:#eadbff; }
.cm-pb-lime, .cm-rankpill { background:#384a20; color:#e5f7b8; }
.cm-status-watching { background:#20334c; color:#d5e6ff; }
.cm-status-watched { background:#384a20; color:#e5f7b8; }
.cm-chip { color:#d5dced; background:#252d3b; }
.cm-avl { background:linear-gradient(135deg,#8274dc,#bddb70); color:#111827; }
.cm-upnext {
  border-color:rgba(169,155,255,.24);
  background:linear-gradient(110deg,rgba(119,104,223,.16),#171e2b 70%);
}
.cm-bar { background:#293142; }
.cm-tag { color:var(--muted); background:#252d3b; }
.cm-tag-agree { color:#d9f3a5; background:rgba(120,165,65,.2); }
.cm-tag-split { color:#ffb3bb; background:rgba(202,77,91,.18); }
.cm-hist-count, .cm-hist-label { color:var(--muted); }
.cm-footer { border-color:var(--line); }
.stButton > button, [data-testid="stDownloadButton"] > button {
  color:#dce3f1; background:#1b2331; border-color:var(--line) !important;
  box-shadow:0 3px 10px rgba(0,0,0,.15);
}
.stButton > button:hover, [data-testid="stDownloadButton"] > button:hover {
  color:#fff; background:#282443; border-color:rgba(169,155,255,.32) !important;
}
.stButton > button[kind="primary"], [data-testid="stBaseButton-primary"] {
  color:#fff; background:#6557df; border-color:#6557df;
}
.stButton > button[kind="primary"]:hover, [data-testid="stBaseButton-primary"]:hover {
  color:#fff; background:#7769eb; border-color:#7769eb;
}
[class*="st-key-add_"] button, [class*="st-key-rm_"] button {
  color:#d4dced; background:#1b2331;
}
[class*="st-key-add_"] button:hover, [class*="st-key-rm_"] button:hover {
  color:#fff; background:#282443; border-color:rgba(169,155,255,.32) !important;
}
[class*="st-key-add_"] button:disabled {
  color:#d9f3a5; background:#27351c; border-color:#3a4b29 !important;
}
[class*="st-key-gen_"] button { color:#c1b8ff; }
[class*="st-key-gen_"] button:hover { background:#282443; }
.st-key-gt_more button, .st-key-home_allgen button { color:#b9adff; }
.st-key-gt_more button p, .st-key-home_allgen button p { color:#b9adff !important; }
[data-testid="stMetricLabel"], [data-testid="stMetricValue"] { color:var(--text); }
[data-testid="stDataFrame"] { border-color:var(--line); }
[data-testid="stFileUploaderDropzone"] { background:#111824; border-color:#514a7b; }
.stTabs [data-baseweb="tab"] { color:var(--muted); }
.stTabs [aria-selected="true"] { color:#c1b8ff; }
[data-testid="stTextInputRootElement"], div[data-baseweb="select"] > div,
div[data-baseweb="textarea"], [data-testid="stNumberInputField"] {
  color:var(--text) !important; background:#111824 !important; border-color:var(--line2) !important;
}
[data-testid="stTextInputRootElement"] input, div[data-baseweb="select"] input,
div[data-baseweb="textarea"] textarea { color:var(--text) !important; }
[data-testid="stSelectbox"] [data-baseweb="select"] { color:var(--text); }
[data-testid="stWidgetLabel"] p { color:var(--muted); }
.st-key-auth_card { background:#171e2b; border-color:var(--line); }
.cm-auth-title { color:var(--text); }
.cm-auth-icon { color:#c1b8ff; background:#282443; border-color:rgba(169,155,255,.25); }
@media (prefers-color-scheme:light) {
  :root { color-scheme:dark; }
}

/* ---------- black-and-gold editorial cinema ---------- */
:root {
  color-scheme:dark;
  --bg:#000; --deep:#050505; --panel:#0a0a0a; --panel2:#141414;
  --line:rgba(244,240,230,.12); --line2:rgba(244,240,230,.2);
  --text:#f4f0e6; --muted:#a39c90; --dim:#6f6a62;
  --pink:#e4b56a; --pink2:#f0c77e; --pinkdeep:#b98542;
  --green:#e4b56a; --blue:#d2c4a9; --lime:#e4b56a;
  --gold-ink:#1a1308;
  --sans:'Figtree','Segoe UI',system-ui,sans-serif;
}
.stApp {
  color:var(--text);
  background:
    radial-gradient(ellipse at 50% 0%,rgba(228,181,106,.055),transparent 38rem),
    #000;
}
.stApp::before {
  content:""; position:fixed; inset:0; z-index:20; pointer-events:none; opacity:.035;
  background-image:radial-gradient(rgba(255,255,255,.55) .5px,transparent .6px);
  background-size:3px 3px;
}
::selection { background:var(--pink); color:#1a1308; }
::-webkit-scrollbar-thumb { background:#40392f; }
.st-key-nav {
  position:sticky; top:0; z-index:25; padding:13px 0 12px; margin-bottom:15px;
  background:rgba(0,0,0,.88); backdrop-filter:blur(16px);
  border-bottom:1px solid var(--line);
}
.cm-wordmark { font-family:'Fraunces',Georgia,serif; color:var(--text); font-size:27px; font-weight:500; letter-spacing:-1.1px; }
.cm-wordmark em { color:var(--pink); font-style:italic; font-weight:520; }
.st-key-global_search [data-testid="stTextInputRootElement"],
.st-key-global_search div[data-baseweb="base-input"],
.st-key-global_search div[data-baseweb="input"] {
  min-height:44px; background:#070707 !important; border:1px solid var(--line) !important;
  border-radius:999px !important; box-shadow:none !important;
}
.st-key-global_search input { color:var(--text) !important; }
.st-key-global_search input::placeholder { color:var(--muted) !important; }
.st-key-global_search [data-testid="stTextInputRootElement"]:focus-within {
  border-color:rgba(228,181,106,.7) !important; box-shadow:0 0 0 2px rgba(228,181,106,.12) !important;
}
[class*="st-key-acct_"] button {
  background:#080808; color:var(--text); border:1px solid var(--line) !important;
  box-shadow:none; border-radius:50% !important;
}
[class*="st-key-acct_"] button:hover { color:var(--pink); background:#15120d; border-color:rgba(228,181,106,.45) !important; }
.st-key-acct_login button, .st-key-acct_user button {
  color:var(--gold-ink); background:var(--pink); border-color:var(--pink) !important;
}
.st-key-acct_login button:hover, .st-key-acct_user button:hover { color:var(--gold-ink); background:var(--pink2); }
.st-key-navtabs [data-testid="stHorizontalBlock"] { gap:6px; }
[class*="st-key-nav_"] button {
  min-height:36px; padding:0 13px; color:var(--muted); background:transparent;
  border:1px solid transparent; border-radius:999px; font-size:13px; font-weight:550;
}
[class*="st-key-nav_"] button:hover { color:var(--text); background:#101010; border-color:rgba(228,181,106,.35); }
[class*="st-key-nav_"] button[kind="primary"],
[class*="st-key-nav_"] [data-testid="stBaseButton-primary"] {
  color:var(--gold-ink); background:var(--pink); border-color:var(--pink);
  box-shadow:none; font-weight:700;
}
.cm-kicker, .cm-dot, .cm-section-title, .cm-section-sub { color:var(--pink); }
.cm-h2, .cm-section-title, .cm-empty-title, .cm-step-title, .cm-box-title,
.cm-li-title, .cm-ng-name, .cm-prof-h, .cm-taste-label, .cm-upnext-title { color:var(--text); }
.cm-h2, .cm-section-title, .cm-bb-title, .cm-box-title, .cm-stat-num,
.cm-step-num, .cm-footer span:first-child, .cm-upnext-title {
  font-family:'Fraunces',Georgia,serif; font-weight:500; letter-spacing:-.7px;
}
.cm-section-title { font-size:30px; letter-spacing:-.9px; }
.cm-section-sub { color:var(--muted); font-size:12px; }
.cm-lead, .cm-muted, .cm-taste-meta, .cm-step-text, .cm-empty-text { color:var(--muted); }
.cm-page-hero {
  border:1px solid var(--line); background:#080808;
  box-shadow:none; border-radius:18px;
}
.st-key-hero {
  min-height:520px; padding:48px 48px 32px; border-radius:0;
  border:0; border-bottom:1px solid var(--line); background:#000; box-shadow:none;
}
.st-key-hero::before {
  width:100%; opacity:1;
  background-color:#000;
  background-image:
    linear-gradient(90deg,#000 0%,rgba(0,0,0,.76) 42%,rgba(0,0,0,.1) 100%),
    radial-gradient(ellipse at 75% 40%,var(--c2),transparent 55%),
    radial-gradient(ellipse at 10% 90%,var(--c1),transparent 50%),
    linear-gradient(160deg,#080808,#000 80%);
}
.st-key-hero::after {
  color:transparent; -webkit-text-stroke:1px rgba(244,240,230,.16);
  font-family:'Fraunces',Georgia,serif; font-weight:500; letter-spacing:-.06em;
  background:linear-gradient(180deg,transparent 58%,rgba(0,0,0,.75) 100%);
}
.cm-spot-rank {
  color:var(--pink); background:transparent; border:0; border-radius:0;
  padding:0; margin-bottom:12px; font-size:12px; letter-spacing:.16em; text-transform:uppercase;
}
.cm-bb-title {
  max-width:76%; font-family:'Fraunces',Georgia,serif;
  font-size:clamp(58px,8vw,108px); font-weight:500; letter-spacing:-.045em; line-height:.92;
}
.st-key-hero .cm-lead { max-width:48ch; color:var(--muted); }
.cm-bb-meta { color:var(--muted); gap:8px; }
.cm-pill { border:1px solid var(--line); border-radius:999px; padding:3px 8px; color:var(--text); background:transparent; }
.cm-pill-hd { background:transparent; color:var(--text); border-color:var(--line); }
.cm-pill-star { background:var(--pink); color:var(--gold-ink); border-color:var(--pink); }
.cm-dots i.on { background:var(--pink); box-shadow:none; }
.st-key-hero .stButton > button[kind="primary"],
.st-key-hero [data-testid="stBaseButton-primary"] {
  background:var(--pink); color:var(--gold-ink); border:1px solid var(--pink); box-shadow:none;
}
.st-key-hero .stButton > button[kind="primary"]:hover,
.st-key-hero [data-testid="stBaseButton-primary"]:hover { background:var(--pink2); color:var(--gold-ink); }
.st-key-hero button[kind="secondary"], .st-key-hero [data-testid="stBaseButton-secondary"] {
  color:var(--text); background:rgba(0,0,0,.35); border:1px solid var(--line);
}
[class*="st-key-spot_"] button {
  width:42px; min-height:42px; border-radius:50%; color:var(--text);
  background:rgba(0,0,0,.35); border:1px solid var(--line);
}
[class*="st-key-spot_"] button:hover { color:var(--gold-ink); background:var(--pink); }
.cm-stat {
  min-height:112px; padding:20px 24px; border:0; border-right:1px solid var(--line);
  border-radius:0; background:transparent; box-shadow:none;
}
.cm-stat:last-child { border-right:0; }
.cm-stat:hover { background:#080808; box-shadow:none; }
.cm-stat-num { color:var(--text); font-size:38px; }
.cm-stat-label { color:var(--muted); letter-spacing:.06em; }
.cm-stat-glyph { color:var(--pink); }
.cm-step, .cm-empty, .cm-box, .st-key-side_genres, .cm-ng,
.cm-prof, .cm-taste, .cm-compare, .cm-hist, [data-testid="stMetric"],
.st-key-panel, .st-key-toolbar, [data-testid="stExpander"] {
  color:var(--text); border:1px solid var(--line); background:#080808;
  box-shadow:none; border-radius:16px;
}
.cm-step-num { color:var(--pink); font-family:'Fraunces',Georgia,serif; }
.cm-step-text, .cm-muted, .cm-taste-meta { color:var(--muted); }
.cm-box-title { font-size:22px; }
.cm-li {
  min-height:64px; background:transparent; border:0; border-bottom:1px solid var(--line);
  border-radius:0; padding:10px 6px; margin:0;
}
.cm-li:hover { background:#101010; border-color:rgba(228,181,106,.45); transform:none; }
.cm-li-rank, .cm-li:nth-child(-n+4) .cm-li-rank { color:var(--pink); font-family:'Fraunces',Georgia,serif; }
.cm-li-title { color:var(--text); font-weight:600; }
.cm-li-meta { color:var(--muted); }
.cm-card {
  border:1px solid var(--line); border-radius:18px;
  box-shadow:none; transition:transform .22s ease,border-color .22s ease,filter .22s ease;
}
.cm-card:hover { transform:translateY(-4px); border-color:rgba(228,181,106,.55); box-shadow:none; filter:saturate(1.08); }
[class*="st-key-add_"], [class*="st-key-rm_"] { max-width:200px; }
.cm-card-title { font-size:17px; font-weight:650; }
.cm-card-meta { color:rgba(244,240,230,.72); }
.cm-pb-green, .cm-pb-blue, .cm-pb-pink, .cm-pb-lime,
.cm-rankpill, .cm-status-watching, .cm-status-watched {
  color:var(--text); background:rgba(0,0,0,.45); border:1px solid var(--line);
}
.cm-rankpill { color:var(--pink); font-family:'Fraunces',Georgia,serif; }
.cm-status-watched { color:var(--gold-ink); background:var(--pink); }
.cm-status-watching { color:var(--text); }
.cm-card-note { color:var(--pink); }
.cm-chip { color:var(--text); background:#151515; }
.cm-ng-sim, .cm-upnext-tag, .cm-sim-verdict { color:var(--pink); }
.cm-upnext {
  border-color:rgba(228,181,106,.25);
  background:linear-gradient(110deg,rgba(228,181,106,.08),#080808 70%);
}
.cm-avl { background:linear-gradient(135deg,#e4b56a,#59452a); color:#1a1308; }
.cm-sim { color:var(--text); background:linear-gradient(135deg,#15120d,#0a0a0a 70%); }
.cm-gauge-track { background:linear-gradient(90deg,#637d9e 0%,#2d2b27 50%,var(--pink) 100%); }
.cm-gauge-marker { background:var(--text); border-color:var(--pink); }
.cm-bar { background:#1b1b1b; }
.cm-bar i { background:var(--pink); }
.cm-tag { color:var(--muted); background:#171717; }
.cm-tag-agree { color:#e4d8b8; background:#282116; }
.cm-tag-split { color:#e6b1a9; background:#2b1715; }
.cm-hist-bar i { background:var(--pink); }
.cm-footer { border-color:var(--line); color:var(--muted); }
.cm-footer span:first-child { color:var(--pink); }
.stButton > button, [data-testid="stDownloadButton"] > button {
  min-height:40px; border-radius:999px; color:var(--text); background:#080808;
  border:1px solid var(--line); box-shadow:none;
}
.stButton > button:hover, [data-testid="stDownloadButton"] > button:hover {
  color:var(--pink); background:#15120d; border-color:rgba(228,181,106,.45);
  transform:translateY(-1px); box-shadow:none;
}
.stButton > button[kind="primary"], [data-testid="stBaseButton-primary"] {
  color:var(--gold-ink); background:var(--pink); border-color:var(--pink);
}
.stButton > button[kind="primary"]:hover, [data-testid="stBaseButton-primary"]:hover {
  color:var(--gold-ink); background:var(--pink2); border-color:var(--pink2);
}
.stButton > button:focus-visible, [data-testid="stDownloadButton"] > button:focus-visible {
  outline:2px solid var(--pink); outline-offset:3px;
}
[class*="st-key-add_"] button, [class*="st-key-rm_"] button {
  color:var(--text); background:#080808; border:1px solid var(--line) !important;
}
[class*="st-key-add_"] button:hover, [class*="st-key-rm_"] button:hover {
  color:var(--pink); background:#15120d; border-color:rgba(228,181,106,.45) !important;
}
[class*="st-key-add_"] button:disabled { color:var(--pink); background:#14110c; border-color:rgba(228,181,106,.2) !important; }
[class*="st-key-gen_"] button { color:var(--muted); }
[class*="st-key-gen_"] button:hover { color:var(--pink); background:#111; }
[class*="st-key-gt_"] button::before, [class*="st-key-hg_"] button::before {
  color:var(--gold-ink); background:var(--pink);
}
.st-key-gt_more button, .st-key-home_allgen button { color:var(--muted); background:transparent !important; }
.st-key-gt_more button p, .st-key-home_allgen button p { color:var(--muted) !important; }
.st-key-gt_more button:hover, .st-key-home_allgen button:hover { color:var(--pink); }
.st-key-gt_more button:hover p, .st-key-home_allgen button:hover p { color:var(--pink) !important; }
[data-testid="stMetricLabel"], [data-testid="stMetricValue"] { color:var(--text); }
[data-testid="stDataFrame"] { border-color:var(--line); }
[data-testid="stFileUploaderDropzone"] { background:#070707; border-color:#57482f; }
[data-testid="stTextInputRootElement"], div[data-baseweb="select"] > div,
div[data-baseweb="textarea"], [data-testid="stNumberInputField"] {
  color:var(--text) !important; background:#070707 !important;
  border:1px solid var(--line2) !important; border-radius:12px !important;
}
[data-testid="stTextInputRootElement"] input, div[data-baseweb="select"] input,
div[data-baseweb="textarea"] textarea { color:var(--text) !important; }
[data-testid="stWidgetLabel"] p { color:var(--muted); }
.stTabs [data-baseweb="tab"] { color:var(--muted); }
.stTabs [aria-selected="true"] { color:var(--pink); }
.stTabs [data-baseweb="tab-highlight"] { background:var(--pink); }
.st-key-auth_card { background:#080808; border-color:var(--line); box-shadow:0 20px 50px rgba(0,0,0,.5); }
.cm-auth-icon { color:var(--pink); background:#15120d; border-color:rgba(228,181,106,.35); }
.cm-auth-title { color:var(--text); }
hr { border-color:var(--line) !important; }
a { color:var(--pink); }
@media (max-width:980px) {
  .st-key-hero { min-height:430px; padding:36px 22px 48px; }
  .st-key-hero::before { width:100%; opacity:.8; }
  .cm-bb-title { max-width:100%; font-size:clamp(52px,11vw,84px); }
}
@media (max-width:700px) {
  .st-key-hero { min-height:390px; padding:30px 18px 42px; }
  .cm-bb-title { font-size:clamp(44px,12vw,68px); }
  .cm-stat { padding:16px 10px; }
  .cm-stat-num { font-size:30px; }
  .cm-stat-label { font-size:9px; letter-spacing:.02em; }
}
"""


def tile_css(genres, counts, selected, palettes, fallback, prefix="gt"):
    """Per-tile gradient, film count and selected ring for the genre tile grid."""
    rules = []
    for i, g in enumerate(genres):
        c1, c2 = palettes.get(g) or fallback[i % len(fallback)]
        n = counts.get(g, 0)
        label = f"{n:,} film" + ("" if n == 1 else "s")
        sel = g == selected
        rules.append(
            f'.st-key-{prefix}_{i} button,.st-key-{prefix}_{i} button:hover,.st-key-{prefix}_{i} button:focus{{background:radial-gradient(circle at 100% 0,rgba(255,255,255,.08) 0 38px,transparent 39px),'
            f'linear-gradient(135deg,rgba(16,16,28,.62),rgba(16,16,28,.72)),linear-gradient(135deg,{c1},{c2});'
            + ('outline:2.5px solid #6557df;outline-offset:2px;' if sel else '') + '}'
            f'.st-key-{prefix}_{i} button::after{{content:"{label}";}}'
            + (f'.st-key-{prefix}_{i} button::before{{content:"✓";}}' if sel else ''))
    return "<style>" + "".join(rules) + "</style>"


def get_css():
    genre_rules = "".join(f'.st-key-gen_{i} button{{color:{c};}}' for i, c in enumerate(GENRE_COLORS * 4))
    return "<style>" + CSS + genre_rules + "</style>"
