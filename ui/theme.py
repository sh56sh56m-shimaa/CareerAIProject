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
footer, [data-testid="stToolbar"], [data-testid="stDecoration"], #MainMenu { display: none !important; }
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
