"""Visual theme shared by every page: colours, font and CSS.

Design system: "Executive Kinetic Minimal"
  font   : Plus Jakarta Sans
  colors : royal blue primary, deep navy sidebar, pale-blue background, white cards
"""

import base64
from functools import lru_cache
from pathlib import Path
from urllib.parse import quote

import streamlit as st

ASSETS = Path(__file__).resolve().parent.parent / "assets"
LOGO_PATH = ASSETS / "logo.png"

COLORS = {
    "NAVY": "#0F2044",
    "DEEP_NAVY": "#0B1528",
    "ROYAL": "#0052CC",
    "BLUE": "#0D6EFD",
    "LIGHT_BLUE": "#7DBEFF",
    "PALE_BLUE": "#EAF3FF",
    "BACKGROUND": "#F5F9FF",
    "FIELD": "#EFF3FB",
    "BORDER": "#DCE7F7",
    "INK": "#0B1220",
    "TEXT": "#1B2A4A",
    "MUTED": "#5B6B88",
}

# Small line icons drawn inside the input fields (user, mail, lock).
_ICONS = {
    "user": "<circle cx='12' cy='8' r='4'/><path d='M4 20c0-4 4-6 8-6s8 2 8 6'/>",
    "mail": "<rect x='3' y='5' width='18' height='14' rx='2'/><path d='m3 7 9 6 9-6'/>",
    "lock": "<rect x='5' y='11' width='14' height='9' rx='2'/><path d='M8 11V8a4 4 0 0 1 8 0v3'/>",
}
# widget key -> icon name
_FIELD_ICONS = {"login_email": "mail", "login_password": "lock",
                "signup_name": "user", "signup_email": "mail", "signup_password": "lock"}


def _icon_css() -> str:
    rules = []
    for key, icon in _FIELD_ICONS.items():
        svg = ("<svg xmlns='http://www.w3.org/2000/svg' width='24' height='24' viewBox='0 0 24 24' "
               "fill='none' stroke='#3B4660' stroke-width='1.8' stroke-linecap='round' "
               f"stroke-linejoin='round'>{_ICONS[icon]}</svg>")
        uri = "data:image/svg+xml;utf8," + quote(svg)
        rules.append(f'.st-key-{key} input {{ background-image: url("{uri}") !important; }}')
    return "\n".join(rules)


_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');

html, body, .stApp, [class*="css"], button, input, textarea {
    font-family: 'Plus Jakarta Sans', 'Segoe UI', sans-serif !important;
}
.stApp { background: %BACKGROUND%; color: %TEXT%; }
footer, [data-testid="stDecoration"], #MainMenu, [data-testid="stToolbarActions"],
[data-testid="stMainMenu"], .stAppDeployButton { display: none !important; }
header[data-testid="stHeader"] { background: transparent; }
.block-container { max-width: 1100px; padding-top: 2.2rem; padding-bottom: 3rem; }
h1, h2, h3 { color: %INK%; letter-spacing: -0.02em; font-weight: 800; }

/* ---------- top bar (login / sign up) ---------- */
.topbar { position: fixed; top: 0; left: 0; right: 0; height: 66px; z-index: 999991;
    background: rgba(255,255,255,.75); backdrop-filter: blur(8px);
    box-shadow: 0 1px 8px rgba(15,32,68,.06);
    display: flex; align-items: center; gap: .7rem; padding: 0 2rem; }
.topbar img { width: 38px; height: 38px; }
.topbar span { font-weight: 700; font-size: 1.3rem; color: %INK%; letter-spacing: -0.02em; }

/* ---------- sidebar ---------- */
section[data-testid="stSidebar"] { background: %DEEP_NAVY%; }
section[data-testid="stSidebar"] * { color: #DCE9FF; }
section[data-testid="stSidebar"] hr { border-color: rgba(255,255,255,.12); }
section[data-testid="stSidebar"] label[data-baseweb="radio"] {
    padding: .55rem .8rem; border-radius: 12px; margin: 2px 0; width: 100%;
}
section[data-testid="stSidebar"] label[data-baseweb="radio"]:has(input:checked) {
    background: rgba(125,190,255,.18);
}
section[data-testid="stSidebar"] label[data-baseweb="radio"] > div:first-child { display: none; }
section[data-testid="stSidebar"] .stButton > button {
    background: rgba(255,255,255,.08); border: 1px solid rgba(255,255,255,.18);
    color: #fff; border-radius: 12px; width: 100%;
}
.brand { display:flex; align-items:center; gap:.7rem; }
.brand img { width: 44px; height: 44px; }
.brand b { font-size: 1.15rem; color: inherit; }
.brand small { display:block; font-size:.75rem; opacity:.7; font-weight:500; }
.user-chip { display:flex; align-items:center; gap:.7rem; padding:.6rem 0; }
.avatar { width:38px; height:38px; border-radius:50%; background:%LIGHT_BLUE%; color:%NAVY% !important;
    display:flex; align-items:center; justify-content:center; font-weight:800; }
.user-chip b { display:block; font-size:.9rem; }
.user-chip small { opacity:.7; font-size:.75rem; }

/* ---------- auth card ---------- */
.st-key-auth_card {
    background: #fff; border-radius: 24px; padding: 2.4rem 2.4rem 1.6rem 2.4rem;
    box-shadow: 0 20px 50px rgba(15,32,68,.08);
}
.auth-title { font-size: 2.05rem; font-weight: 800; color: %INK%; margin: 0 0 .5rem 0;
    letter-spacing: -0.03em; line-height: 1.15; }
.auth-sub { color: %TEXT%; margin: 0 0 1.5rem 0; font-size: 1.02rem; line-height: 1.5; }
.badge-start { display:block; color:%ROYAL%; font-weight:700; font-size:.75rem;
    letter-spacing:.12em; margin-bottom:.5rem; }
.disclaimer { color:%MUTED%; font-size:.8rem; text-align:center; margin-top:1.4rem; }
.st-key-to_signup, .st-key-to_login { display:flex; justify-content:center; width:100% !important; }

/* ---------- inputs ---------- */
[data-testid="stWidgetLabel"] p { font-weight: 700 !important; color: %INK% !important; font-size: .88rem !important; }
.stTextInput div:has(> input), div[data-baseweb="input"], div[data-baseweb="base-input"] {
    border-radius: 14px !important; background: %FIELD% !important; border: none !important;
    min-height: 54px; box-shadow: none;
}
.stTextInput div:has(> input):focus-within { box-shadow: 0 0 0 2px %ROYAL% !important; }
.stTextInput input { height: 54px; background-color: transparent !important;
    background-repeat: no-repeat; background-position: 16px center; background-size: 22px;
    padding-left: 50px !important; font-size: 1rem; }
.stTextInput input { color: %INK% !important; -webkit-text-fill-color: %INK% !important; caret-color: %ROYAL%; }
[data-testid="InputInstructions"] { display: none !important; }
.stTextInput input::placeholder { color: #7A869C !important; -webkit-text-fill-color: #7A869C !important; }
.stTextInput input:-webkit-autofill { -webkit-text-fill-color: %INK% !important;
    box-shadow: 0 0 0 1000px %FIELD% inset !important; }
.stTextInput button svg, .stTextInput [data-testid="stTextInputRootElement"] svg { color: %MUTED%; fill: %MUTED%; }

/* ---------- buttons ---------- */
.stButton > button[kind="primary"] {
    background: %ROYAL%; border: none; color: #fff; border-radius: 14px; min-height: 54px;
    font-weight: 700; font-size: 1rem; box-shadow: 0 8px 20px rgba(0,82,204,.28);
}
.stButton > button[kind="primary"] p { color: #fff; font-weight: 700; font-size: 1.02rem; }
.stButton > button[kind="primary"]:hover { background: %NAVY%; color:#fff; }
.stButton > button[kind="tertiary"] { color: %ROYAL%; font-weight: 700; }
.stButton > button[kind="tertiary"] p { color: %ROYAL%; font-weight: 700; }

/* ---------- segmented control (role selector) ---------- */
.st-key-signup_role, .st-key-signup_role > div, .st-key-signup_role .stButtonGroup { width: 100% !important; }
.st-key-signup_role button[data-variant="segmented_control"] > div,
.st-key-signup_role button[data-variant="segmented_control"] span { overflow: visible !important; }
.st-key-signup_role [role="radiogroup"] {
    width: 100%; max-width: 100% !important; background: %FIELD%; border-radius: 14px; padding: 4px; gap: 4px; display: flex;
}
.st-key-signup_role button[data-variant="segmented_control"] {
    flex: 1; border: none !important; background: transparent !important; border-radius: 11px !important;
    min-height: 44px; box-shadow: none; justify-content: center;
}
.st-key-signup_role button[data-variant="segmented_control"] p {
    font-weight: 600; color: %TEXT%; white-space: nowrap; overflow: visible; text-overflow: clip;
}
.st-key-signup_role button[aria-checked="true"] {
    background: #fff !important; box-shadow: 0 2px 6px rgba(15,32,68,.12) !important;
}
.st-key-signup_role button[aria-checked="true"] p { color: %ROYAL% !important; }

/* ---------- password strength ---------- */
.strength-row { display:flex; align-items:center; gap:14px; margin: -.3rem 0 1.1rem 0; }
.strength { display:flex; gap:6px; flex: 0 0 auto; }
.strength span { width: 38px; height: 6px; border-radius: 999px; background: #DDE4F0; }
.strength .on-1 { background:#E5484D; } .strength .on-2 { background:#F5A524; }
.strength .on-3 { background:%BLUE%; } .strength .on-4 { background:#12A150; }
.strength-hint { margin-left: auto; font-size:.78rem; color: %INK%; font-weight: 500; white-space: nowrap; }
</style>
"""

_HIDE_SIDEBAR = """
<style>
section[data-testid="stSidebar"], [data-testid="stSidebarCollapsedControl"],
[data-testid="collapsedControl"] { display: none !important; }
</style>
"""

_AUTH_LAYOUT = """
<style>
.block-container { max-width: 1300px; padding-top: 7rem; }
.st-key-auth_card { max-width: 520px; margin-left: auto; margin-right: auto; }
.disclaimer { max-width: 520px; margin-left: auto; margin-right: auto; }
</style>
"""


def apply_theme(hide_sidebar: bool = False) -> None:
    """Inject the shared CSS (and optionally hide the sidebar on login screens)."""
    css = _CSS
    for name, value in COLORS.items():
        css = css.replace(f"%{name}%", value)
    st.markdown(css, unsafe_allow_html=True)
    st.markdown(f"<style>{_icon_css()}</style>", unsafe_allow_html=True)
    if hide_sidebar:
        st.markdown(_HIDE_SIDEBAR, unsafe_allow_html=True)


def auth_layout() -> None:
    """Wider page area + fixed top bar used by the Log In / Sign Up screens."""
    st.markdown(_AUTH_LAYOUT, unsafe_allow_html=True)
    st.markdown(f'<div class="topbar">{logo_img_tag()}<span>CareerPath AI</span></div>',
                unsafe_allow_html=True)


@lru_cache(maxsize=1)
def logo_data_uri() -> str:
    """Logo as an inline data URI, so it can be used inside custom HTML."""
    try:
        encoded = base64.b64encode(LOGO_PATH.read_bytes()).decode("ascii")
        return f"data:image/png;base64,{encoded}"
    except OSError:
        return ""


def logo_img_tag() -> str:
    uri = logo_data_uri()
    return f'<img src="{uri}" alt="CareerPath AI logo">' if uri else ""


# ====================================================================== app screens
_APP_CSS = """
<style>
.block-container { max-width: 1240px; padding-top: 5.5rem; }
section[data-testid="stSidebar"] { width: 240px !important; min-width: 240px !important; }
section[data-testid="stSidebar"] .stButton > button {
    justify-content: flex-start; background: transparent; border: none; min-height: 46px;
    padding: 0 1rem; font-weight: 600; color: #BBD0F2; }
section[data-testid="stSidebar"] .stButton > button > div { justify-content:flex-start; width:100%; text-align:left; }
section[data-testid="stSidebar"] .st-key-logout_btn button > div { justify-content:center; }
section[data-testid="stSidebar"] .stButton > button:hover { background: rgba(255,255,255,.08); color:#fff; }
section[data-testid="stSidebar"] .stButton > button p { color: inherit; font-weight: 600; }
section[data-testid="stSidebar"] .st-key-logout_btn button { border: 1px solid rgba(255,255,255,.2); justify-content:center; }
.nav-gap { height: 1.2rem; }
.side-note { font-size:.72rem; opacity:.6; margin-top:.8rem; }

.apptop { position: fixed; top:0; left:240px; right:0; height:64px; z-index:999; background: rgba(255,255,255,.85);
    backdrop-filter: blur(8px); box-shadow: 0 1px 8px rgba(15,32,68,.06);
    display:flex; align-items:center; justify-content:flex-end; gap:.7rem; padding:0 2rem; }
.apptop b { color:%INK%; font-size:.92rem; }
.apptop .avatar { width:36px; height:36px; font-size:.85rem; }

/* hero */
.st-key-hero { background:#fff; border-radius:28px; padding:2.4rem; box-shadow:0 20px 50px rgba(15,32,68,.07); margin-bottom:2rem; }
.hero-badge { display:inline-flex; align-items:center; gap:6px; background:%PALE_BLUE%; color:%ROYAL%;
    font-weight:700; font-size:.72rem; letter-spacing:.1em; padding:.4rem .8rem; border-radius:999px; }
.hero-title { font-size:3.1rem; font-weight:800; line-height:1.08; letter-spacing:-0.035em; color:%INK%; margin:1.1rem 0 .9rem; }
.hero-sub { color:%TEXT%; font-size:1.05rem; line-height:1.6; margin-bottom:1.4rem; max-width:560px; }
.st-key-hero button[kind="secondary"] { border-radius:14px; min-height:50px; border:1.5px solid %BORDER%; font-weight:700; color:%INK%; background:#fff; }
.st-key-hero button[kind="secondary"] p { color:%INK%; font-weight:700; }
.st-key-hero button:disabled { opacity:.55; }

.cos-card { background: linear-gradient(160deg,#0F2044,#0B1528); border-radius:22px; padding:1.3rem 1.4rem; color:#fff; }
.cos-head { display:flex; justify-content:space-between; align-items:center; font-family:monospace; font-size:.75rem; letter-spacing:.1em; color:#9CC4FF; }
.cos-head i { width:9px; height:9px; border-radius:50%; background:#3DDC84; }
.cos-foot { display:flex; justify-content:space-between; align-items:center; background:rgba(255,255,255,.07); border-radius:14px; padding:.7rem 1rem; margin-top:.6rem; }
.cos-foot small { display:block; color:#9CC4FF; font-size:.72rem; }
.cos-foot b { color:#fff; font-size:1rem; }
.cos-pill { background:%BLUE%; color:#fff; font-weight:800; border-radius:999px; padding:.3rem .8rem; }
.cos-note { font-size:.72rem; color:#9CC4FF; margin-top:.6rem; }

/* sections */
.section-head { display:flex; justify-content:space-between; align-items:flex-end; margin:1rem 0 1rem; }
.kicker { color:%ROYAL%; font-weight:700; font-size:.72rem; letter-spacing:.12em; }
.section-title { font-size:1.9rem; font-weight:800; color:%INK%; letter-spacing:-0.02em; }
.mono-note { font-family:monospace; font-size:.75rem; color:%MUTED%; }
.step-card { background:#fff; border-radius:22px; padding:1.6rem; box-shadow:0 10px 30px rgba(15,32,68,.05); height:100%; }
.step-top { display:flex; justify-content:space-between; align-items:center; }
.step-icon { width:48px; height:48px; border-radius:14px; background:%PALE_BLUE%; color:%ROYAL%; display:flex; align-items:center; justify-content:center; }
.step-num { font-size:2.4rem; font-weight:800; color:#DCE7F7; }
.step-card h4 { margin:1rem 0 .4rem; color:%INK%; font-weight:800; }
.step-card p { color:%TEXT%; font-size:.93rem; line-height:1.55; }
.step-foot { color:%ROYAL%; font-weight:700; font-size:.82rem; margin-top:.8rem; }

/* chat banner */
.st-key-chat_banner { background: linear-gradient(100deg,#0052CC,#0D6EFD); border-radius:24px; padding:1.6rem 2rem; margin:2rem 0; }
.banner { display:flex; gap:1.2rem; align-items:center; color:#fff; }
.banner-icon { width:56px; height:56px; border-radius:16px; background:rgba(255,255,255,.18); display:flex; align-items:center; justify-content:center; flex:0 0 auto; }
.banner-pill { background:rgba(255,255,255,.2); font-size:.68rem; font-weight:700; letter-spacing:.1em; padding:.25rem .6rem; border-radius:999px; }
.banner-title { font-size:1.45rem; font-weight:800; margin:.4rem 0 .2rem; color:#fff; }
.banner-text { color:#DCE9FF; font-size:.92rem; }
.st-key-chat_banner button { background:#fff !important; box-shadow:none; }
.st-key-chat_banner button p { color:%ROYAL% !important; }

/* coverage */
.cover-card { background:#fff; border-radius:22px; padding:1.8rem; box-shadow:0 10px 30px rgba(15,32,68,.05); height:100%; }
.cover-card.dark { background:%NAVY%; }
.cover-card.dark * { color:#fff; } .cover-card.dark .kicker { color:%LIGHT_BLUE%; }
.cover-title { font-size:1.4rem; font-weight:800; color:%INK%; margin:.4rem 0 .6rem; }
.cover-card p { color:%TEXT%; line-height:1.55; } .cover-card.dark p { color:#CFE0FA; }
.chip { display:inline-block; background:%PALE_BLUE%; color:%ROYAL%; font-weight:700; font-size:.78rem; padding:.35rem .8rem; border-radius:999px; margin:.2rem .3rem 0 0; }
.cover-foot { display:flex; align-items:center; gap:8px; font-weight:600; font-size:.85rem; }

/* stats */
.stats { display:flex; align-items:center; justify-content:space-around; background:#fff; border-radius:22px; padding:1.4rem; margin:2rem 0 1rem; box-shadow:0 10px 30px rgba(15,32,68,.05); }
.stats div { text-align:center; } .stats b { display:block; font-size:1.9rem; font-weight:800; color:%INK%; }
.stats span { color:%MUTED%; font-size:.8rem; } .stats .accent b { color:%ROYAL%; }
.stats i { width:1px; height:44px; background:%BORDER%; }
.home-foot { text-align:center; color:%MUTED%; font-size:.8rem; padding-bottom:1rem; }

/* assessment */
.page-title { font-size:2.6rem; font-weight:800; color:%NAVY%; letter-spacing:-0.03em; line-height:1.1; margin:.2rem 0 .3rem; }
.page-sub { color:%MUTED%; font-size:1.02rem; }
.density { background:#fff; border-radius:18px; padding:.9rem 1.2rem; text-align:right; box-shadow:0 6px 20px rgba(15,32,68,.05); }
.density small { display:block; color:%MUTED%; font-size:.72rem; } .density b { color:%ROYAL%; }
.notice { background:#FDF3D8; color:#8A6A12; border-radius:16px; padding:1rem 1.3rem; margin:1.2rem 0; display:flex; justify-content:space-between; gap:1rem; align-items:center; font-size:.95rem; }
.notice span { background:rgba(138,106,18,.12); border-radius:999px; font-size:.7rem; font-weight:700; padding:.25rem .7rem; white-space:nowrap; }
.notice.ok { background:#E3F6EA; color:#12703A; } .notice.ok span { background:rgba(18,112,58,.12); }
.st-key-assess_card { background:#fff; border-radius:26px; padding:2rem 2.2rem; box-shadow:0 10px 30px rgba(15,32,68,.05); }
.sec-row { display:flex; justify-content:space-between; align-items:center; }
.sec-row h3 { font-size:1.35rem; margin:.4rem 0 0; padding:0; display:flex; align-items:center; gap:.6rem; color:%NAVY%; }
.sec-row h3 i { flex:0 0 auto; width:10px; height:10px; border-radius:50%; background:%ROYAL%; display:inline-block; }
.sec-row h3 em { font-size:.72rem; font-weight:500; color:%MUTED%; }
.sec-row b { color:%ROYAL%; font-size:.78rem; }
.sec-sub { color:%MUTED%; font-size:.93rem; margin:.2rem 0 .9rem; }
.mini { font-size:.7rem; font-weight:700; letter-spacing:.1em; color:%INK%; margin:1rem 0 .5rem; }
.sel-box { background:%FIELD%; border-radius:14px; padding:.7rem; min-height:48px; }
.sel-chip { display:inline-block; background:#DCE8FF; color:%NAVY%; font-weight:700; font-size:.78rem; padding:.3rem .8rem; border-radius:999px; margin:2px 6px 2px 0; }
.sel-empty { color:#8A97B1; font-size:.85rem; padding:.2rem .4rem; }
.st-key-assess_card hr { border:none; border-top:1px solid %BORDER%; margin:1.6rem 0; }
.st-key-as_search input { padding-left:48px !important; }
.st-key-as_search input { background-image:url("data:image/svg+xml;utf8,%3Csvg xmlns='http://www.w3.org/2000/svg' width='24' height='24' viewBox='0 0 24 24' fill='none' stroke='%233B4660' stroke-width='1.8' stroke-linecap='round'%3E%3Ccircle cx='11' cy='11' r='6'/%3E%3Cpath d='m20 20-4-4'/%3E%3C/svg%3E") !important; }
.st-key-assess_card button[data-variant="pills"] { border-radius:999px; border:none !important; box-shadow:none; background:%FIELD%; color:%TEXT%; font-weight:600; }
.st-key-assess_card button[data-variant="pills"][aria-pressed="true"] { background:#DCE8FF; color:%NAVY%; }
.st-key-as_work button[data-variant="pills"][aria-pressed="true"] { background:%ROYAL%; color:#fff; }
.st-key-as_work button[data-variant="pills"][aria-pressed="true"] p { color:#fff; }
.st-key-as_level [role="radiogroup"], .st-key-as_level .stButtonGroup { background:%FIELD%; border-radius:16px; padding:4px; }
.st-key-as_level button[aria-checked="true"], .st-key-as_level button[aria-pressed="true"] { background:%ROYAL% !important; color:#fff; border-radius:12px; }
.st-key-as_level button[aria-pressed="true"] p, .st-key-as_level button[aria-checked="true"] p { color:#fff !important; }
.st-key-as_level button { border:none !important; background:transparent; }

/* results */
.res-top { display:flex; justify-content:space-between; align-items:flex-start; }
.rank { background:#E6ECF7; color:%NAVY%; font-weight:800; border-radius:8px; padding:.25rem .55rem; margin-right:.7rem; }
.rank.on { background:%ROYAL%; color:#fff; }
.res-title { font-size:1.7rem; font-weight:800; color:%NAVY%; letter-spacing:-0.02em; }
.best { background:%ROYAL%; color:#fff; font-size:.65rem; font-weight:700; border-radius:999px; padding:.25rem .7rem; margin-left:.7rem; vertical-align:middle; }
.score { text-align:right; } .score b { font-size:2.6rem; font-weight:800; color:%ROYAL%; letter-spacing:-0.03em; }
.score small { color:%ROYAL%; font-weight:700; margin-left:4px; } .score div { font-size:.68rem; color:%MUTED%; letter-spacing:.08em; }
.res-desc { color:%TEXT%; line-height:1.6; margin:.8rem 0 1rem; }
.rc { display:inline-block; font-size:.74rem; font-weight:600; border-radius:8px; padding:.28rem .7rem; margin:2px 6px 2px 0; }
.rc.plain { background:%FIELD%; color:%TEXT%; } .rc.ok { background:#DDF5E5; color:#12703A; } .rc.warn { background:#FFE9D2; color:#A04E00; }
.two { display:grid; grid-template-columns:1fr 1fr; gap:1rem; margin:1rem 0; }
.three { display:grid; grid-template-columns:1fr 1fr 1fr; gap:1rem; margin:1rem 0; }
.rbox { background:%FIELD%; border-radius:14px; padding:.9rem 1rem; }
.rbox-h { display:flex; justify-content:space-between; font-size:.68rem; font-weight:700; letter-spacing:.06em; color:%INK%; margin-bottom:.5rem; }
.rbox-h b { color:%ROYAL%; }
.next-card { background:%NAVY%; border-radius:18px; padding:1.4rem; color:#fff; }
.next-card h4 { color:#fff; margin:0 0 .8rem; } .next-card ul { padding-left:1.1rem; margin:0; } .next-card li { color:#D6E4FF; font-size:.88rem; margin-bottom:.6rem; line-height:1.45; }
.next-line { background:#EEF4FF; border-radius:14px; padding:.9rem 1.1rem; font-size:.88rem; color:%TEXT%; }
.next-line b { color:%ROYAL%; font-size:.7rem; letter-spacing:.08em; } .next-line ul { margin:.4rem 0 0; padding-left:1.1rem; }
.st-key-res_best, .st-key-res_2, .st-key-res_3, .st-key-res_compare { background:#fff; border-radius:24px; padding:1.8rem 2rem; margin-bottom:1.4rem; box-shadow:0 10px 30px rgba(15,32,68,.05); }
.cmp-head { display:flex; justify-content:space-between; } .cmp-head h3 { margin:0; font-size:1.3rem; } .cmp-head p { color:%MUTED%; font-size:.9rem; }
.legend { display:flex; gap:1rem; font-size:.75rem; color:%TEXT%; } .legend i, .bar i.sim { background:%NAVY%; } .legend i { display:inline-block; width:10px; height:10px; border-radius:3px; margin-right:6px; }
.legend i.cov, .bar i.cov { background:%BLUE%; }
.cmp { margin:1rem 0; } .cmp-h { display:flex; justify-content:space-between; font-size:.8rem; margin-bottom:.4rem; } .cmp-h em { color:%ROYAL%; font-weight:700; font-style:normal; margin-left:.8rem; }
.bar { background:#E6ECF7; border-radius:999px; height:12px; margin-bottom:6px; overflow:hidden; } .bar i { display:block; height:100%; border-radius:999px; }
.cmp-note { background:%FIELD%; border-radius:14px; padding:1rem 1.2rem; font-size:.85rem; color:%TEXT%; margin:1.2rem 0; }
.road { background:%FIELD%; border-radius:16px; padding:1rem 1.3rem; margin:.7rem 0; } .road h4 { margin:0 0 .3rem; color:%NAVY%; }
.stDownloadButton button { border-radius:14px; min-height:46px; font-weight:700; border:1.5px solid %BORDER%; background:#fff; }

/* about */
.tag { display:inline-block; background:#E6ECF7; color:%TEXT%; font-size:.72rem; font-weight:700; border-radius:999px; padding:.3rem .8rem; margin-left:.7rem; }
.tag.blue { background:%PALE_BLUE%; color:%ROYAL%; } .tag.warn { background:#FBE7A8; color:#7A5A00; margin:0; }
.about-card { background:#fff; border-radius:22px; padding:1.6rem 1.8rem; box-shadow:0 10px 30px rgba(15,32,68,.05); margin:1rem 0; height:100%; }
.about-card h3 { margin:0 0 .8rem; font-size:1.35rem; color:%NAVY%; } .about-card p { color:%TEXT%; line-height:1.6; }
.about-card .lead { font-size:1.12rem; } .corpus { background:%FIELD%; border-radius:14px; padding:1rem 1.2rem; font-size:.9rem; color:%TEXT%; }
.obj-head { display:flex; justify-content:space-between; align-items:center; } .obj-head small { color:%MUTED%; }
.obj-grid { display:grid; grid-template-columns:1fr 1fr; gap:.8rem; } .obj { background:%FIELD%; border-radius:14px; padding:.9rem 1rem; }
.obj b { color:%INK%; font-size:.9rem; } .obj p { margin:.3rem 0 0; font-size:.85rem; line-height:1.5; }
.tech { display:inline-block; background:%FIELD%; color:%TEXT%; font-weight:600; font-size:.85rem; border-radius:999px; padding:.5rem 1rem; margin:0 .5rem .5rem 0; }
.tech.on { background:%ROYAL%; color:#fff; }
.pipe { display:flex; align-items:flex-start; justify-content:space-between; background:%FIELD%; border-radius:16px; padding:1.2rem; margin:.5rem 0 1.2rem; gap:.4rem; overflow-x:auto; }
.pipe-step { text-align:center; } .pipe-step small { display:block; color:%MUTED%; font-size:.72rem; margin-top:.4rem; }
.pipe-pill { display:inline-block; background:#fff; color:%NAVY%; font-weight:700; font-size:.82rem; border-radius:12px; padding:.6rem 1rem; box-shadow:0 2px 8px rgba(15,32,68,.08); }
.pipe-pill.dark { background:%NAVY%; color:#fff; } .pipe-arrow { color:%ROYAL%; font-size:1.3rem; margin-top:.3rem; }
.three-col { display:grid; grid-template-columns:1fr 1fr 1fr; gap:1rem; } .three-col > div { background:%FIELD%; border-radius:16px; padding:1.1rem 1.2rem; }
.three-col p { font-size:.88rem; } .three-col code { color:%ROYAL%; background:transparent; font-size:.78rem; }
.limits { background:#FFF8DD; border-radius:22px; padding:1.6rem 1.8rem; margin:1rem 0; } .limits h3 { margin:0; color:#5C3B00; }
.limits ul { margin:1rem 0 0; color:#6B4A00; line-height:1.9; }
.about-foot { color:%MUTED%; font-size:.8rem; }

/* chat */
.st-key-chat_head, .st-key-chat_main, .st-key-chat_topics { background:#fff; border-radius:24px; padding:1.5rem 1.8rem; margin-bottom:1.2rem; box-shadow:0 10px 30px rgba(15,32,68,.05); }
.session-pill { display:inline-block; background:%PALE_BLUE%; color:%ROYAL%; font-size:.75rem; font-weight:600; border-radius:999px; padding:.35rem .9rem; margin-bottom:.6rem; }
.st-key-chat_box [data-testid="stChatMessage"] { background:%FIELD%; border-radius:18px; padding:.9rem 1.1rem; margin-bottom:.8rem; }
.st-key-chat_box [data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarUser"]) { background:%NAVY%; }
.st-key-chat_box [data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarUser"]) * { color:#fff; }
.ctx-card, .ctx-top { background:#fff; }
.ctx-card { border-radius:24px; padding:1.5rem 1.6rem 1.4rem; margin-bottom:1.2rem; background:#fff; box-shadow:0 10px 30px rgba(15,32,68,.05); }
.ctx-card h3 { margin:0; font-size:1.25rem; color:%NAVY%; }
.ctx-user { display:flex; gap:.8rem; align-items:center; background:%FIELD%; border-radius:16px; padding:.8rem 1rem; margin:1rem 0; }
.ctx-user b { display:block; color:%INK%; } .ctx-user small { color:%MUTED%; }
.ctx-top { background:%FIELD%; border-radius:16px; padding:1rem; margin-bottom:1rem; }
.ctx-title { font-size:1.4rem; font-weight:800; color:%NAVY%; margin:.3rem 0 .6rem; } .fit { color:%ROYAL%; }
.ctx-note { color:%MUTED%; font-size:.78rem; background:%FIELD%; border-radius:16px; padding:1rem 1.2rem; margin-top:.6rem; }
.st-key-chat_topics button { text-align:left; justify-content:flex-start; background:%FIELD%; border:none; border-radius:14px; margin-bottom:.4rem; min-height:56px; }
.st-key-chat_main button p { font-size:.8rem; }

/* profile */
.profile-eyebrow { color:%ROYAL%; font-weight:700; font-size:.72rem; letter-spacing:.12em; }
.st-key-profile_hero, .st-key-profile_saved, .st-key-profile_history, .st-key-profile_edit_panel, .st-key-profile_password_panel { background:#fff; border-radius:24px; padding:1.6rem 1.9rem; margin-bottom:1.2rem; box-shadow:0 10px 30px rgba(15,32,68,.05); }
.profile-identity { display:flex; align-items:center; gap:1.1rem; }
.profile-avatar { width:76px; height:76px; border-radius:50%; background:%LIGHT_BLUE%; color:%NAVY%; display:flex; align-items:center; justify-content:center; font-size:1.7rem; font-weight:800; flex:0 0 auto; }
.profile-name { font-size:1.7rem; font-weight:800; color:%NAVY%; letter-spacing:-0.02em; }
.profile-role { background:%PALE_BLUE%; color:%ROYAL%; font-size:.72rem; font-weight:700; border-radius:999px; padding:.25rem .7rem; margin-left:.8rem; vertical-align:middle; }
.profile-meta { color:%MUTED%; font-size:.92rem; margin-top:.2rem; } .profile-meta span { margin:0 .4rem; }
.profile-account-label { color:%MUTED%; font-size:.68rem; letter-spacing:.1em; font-weight:700; } .profile-account-value { color:#12703A; font-weight:700; }
.profile-stat { display:flex; gap:.8rem; align-items:center; background:%FIELD%; border-radius:16px; padding:1rem 1.1rem; margin-top:1rem; }
.profile-stat small { display:block; color:%MUTED%; font-size:.66rem; letter-spacing:.1em; font-weight:700; } .profile-stat b { color:%INK%; font-size:.95rem; }
.profile-stat-icon { width:38px; height:38px; border-radius:12px; background:#fff; color:%ROYAL%; display:flex; align-items:center; justify-content:center; font-weight:800; flex:0 0 auto; }
.profile-stat-dark { background:%NAVY%; } .profile-stat-dark small { color:%LIGHT_BLUE%; } .profile-stat-dark b { color:#fff; }
.profile-section-title { font-size:1.3rem; font-weight:800; color:%NAVY%; } .profile-section-sub { color:%MUTED%; font-size:.9rem; margin:.2rem 0 1rem; }
.profile-field { margin-bottom:1.1rem; } .profile-field small { display:block; color:%MUTED%; font-size:.68rem; letter-spacing:.1em; font-weight:700; margin-bottom:.5rem; }
.profile-chip { display:inline-block; background:#DCE8FF; color:%NAVY%; font-weight:600; font-size:.8rem; border-radius:999px; padding:.3rem .85rem; margin:2px 6px 2px 0; }
.profile-level { background:%NAVY%; color:#fff; } .profile-empty { color:#8A97B1; font-size:.85rem; }
.history-heading { color:%MUTED%; font-size:.68rem; letter-spacing:.1em; font-weight:700; border-bottom:1px solid %BORDER%; padding-bottom:.5rem; }
.history-cell { color:%TEXT%; font-size:.9rem; } .history-career { color:%ROYAL%; font-weight:700; font-size:.92rem; }

/* ---- compact mode for laptop screens ---- */
@media (max-width: 1500px) {
  html { font-size: 14px; }
  .block-container { padding-top: 4.6rem; padding-left: 2rem; padding-right: 2rem; max-width: 1180px; }
  section[data-testid="stSidebar"] { width: 215px !important; min-width: 215px !important; }
  .apptop { left: 215px; height: 54px; }
  .hero-title { font-size: 2.35rem; } .page-title { font-size: 2rem; } .section-title { font-size: 1.5rem; }
  .st-key-hero { padding: 1.6rem; margin-bottom: 1.2rem; }
  .res-title { font-size: 1.4rem; } .score b { font-size: 2.1rem; }
  .nav-gap { height: .4rem; }
  section[data-testid="stSidebar"] [data-testid="stVerticalBlock"] { gap: .25rem; }
  section[data-testid="stSidebar"] .stButton > button { min-height: 40px; }
}
@media (max-width: 1250px) {
  html { font-size: 12.5px; }
  .block-container { padding-left: 1.2rem; padding-right: 1.2rem; padding-top: 4.2rem; }
  section[data-testid="stSidebar"] { width: 190px !important; min-width: 190px !important; }
  .apptop { left: 190px; height: 48px; }
  .hero-title { font-size: 2rem; } .page-title { font-size: 1.7rem; }
  .st-key-assess_card, .st-key-chat_head, .st-key-chat_main, .st-key-res_best, .st-key-res_2, .st-key-res_3,
  .st-key-res_compare, .st-key-profile_hero, .st-key-profile_saved, .st-key-profile_history { padding: 1.1rem 1.2rem; }
  .three, .three-col { grid-template-columns: 1fr; }
}

/* sidebar toggle must always be visible (Streamlit collapses the sidebar on narrow windows) */
[data-testid="stExpandSidebarButton"], [data-testid="stSidebarCollapsedControl"] {
    position: fixed !important; top: 8px; left: 10px; z-index: 1000001 !important; display: flex !important;
    background: %NAVY% !important; border-radius: 12px; padding: 4px; box-shadow: 0 4px 12px rgba(15,32,68,.3); }
[data-testid="stExpandSidebarButton"] *, [data-testid="stSidebarCollapsedControl"] * { color: #fff !important; fill: #fff !important; }
@media (max-width: 900px) {
  .apptop { left: 0; padding-left: 4rem; }
  .block-container { padding-left: .9rem; padding-right: .9rem; }
}

/* sidebar: even spacing, icons */
.brand { margin: .4rem 0 0 0; padding-bottom: 1.6rem; }
.nav-gap { display: none; }
section[data-testid="stSidebar"] [data-testid="stVerticalBlock"] { gap: .35rem !important; }
section[data-testid="stSidebar"] .stButton > button { min-height: 44px !important; padding: 0 .9rem; border-radius: 12px; gap: .6rem; }
section[data-testid="stSidebar"] .stButton > button > div { justify-content: flex-start; gap: .6rem; }
section[data-testid="stSidebar"] .stButton > button span[data-testid="stIconMaterial"] { font-size: 1.25rem; opacity: .9; }
section[data-testid="stSidebar"] .st-key-logout_btn button { min-height: 40px !important; }
</style>
"""


def app_layout(full_name: str) -> None:
    """CSS + top bar used by every screen after login."""
    css = _APP_CSS
    for name, value in COLORS.items():
        css = css.replace(f"%{name}%", value)
    st.markdown(css, unsafe_allow_html=True)
    parts = [p for p in full_name.split() if p]
    initials = "".join(p[0] for p in parts[:2]).upper() or "?"
    st.markdown(f'<div class="apptop"><b>{full_name}</b><div class="avatar">{initials}</div></div>',
                unsafe_allow_html=True)
