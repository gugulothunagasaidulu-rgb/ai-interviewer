import base64
import os
from pathlib import Path
import runpy
import sqlite3
from html import escape

import streamlit as st

from auth_store import (
    AuthStore,
    AuthValidationError,
    DEFAULT_USERS_DB,
    DEMO_SESSION_LIMIT,
    resolve_entry,
)


PROJECT_DIR = Path(__file__).resolve().parent
STREAMLIT_APP = PROJECT_DIR / "streamlit_app.py"
LANDING_DIR = PROJECT_DIR / "landing"
LOGO_PATH = LANDING_DIR / "logo.svg"
APP_URL = os.getenv("AI_INTERVIEWER_APP_URL", "http://localhost:8501").rstrip("/")


def _logo_markup(class_name: str) -> str:
    svg = _cached_text_file(str(LOGO_PATH), LOGO_PATH.stat().st_mtime_ns)
    if "<svg" not in svg:
        raise RuntimeError("The product logo SVG root is missing.")
    return svg.replace("<svg", f'<svg class="{class_name}" aria-hidden="true"', 1)


@st.cache_data
def _cached_text_file(path: str, modified_at_ns: int) -> str:
    return Path(path).read_text(encoding="utf-8")


@st.cache_data
def _cached_base64_file(path: str, modified_at_ns: int) -> str:
    return base64.b64encode(Path(path).read_bytes()).decode("ascii")


@st.cache_resource
def _get_auth_store(db_path: str) -> AuthStore:
    return AuthStore(db_path)


def _navigate_to_page(page: str) -> None:
    st.session_state["_auth_page"] = page


AUTH_STYLES = """
<style>
body:has(.st-key-login_card),
body:has(.st-key-signup_card) {
  color-scheme: light !important;
  --auth-white: #ffffff;
  --auth-navy: #0b1f44;
  --auth-blue: #1d4ed8;
  --auth-blue-hover: #1741b5;
  --auth-pale: #eff5ff;
  --auth-body: #334155;
  --auth-muted: #52627a;
  --auth-border: #cbd5e1;
  --auth-error-bg: #fef2f2;
  --auth-error-text: #991b1b;
}
body:has(.st-key-login_card) [data-testid="stAppViewContainer"],
body:has(.st-key-signup_card) [data-testid="stAppViewContainer"] {
  background: var(--auth-white);
  color: var(--auth-navy);
}
body:has(.st-key-login_card) [data-testid="stHeader"],
body:has(.st-key-signup_card) [data-testid="stHeader"] {
  background: var(--auth-white);
}
body:has(.st-key-login_card) .block-container,
body:has(.st-key-signup_card) .block-container {
  max-width: 1160px;
  padding: 2rem 2rem 3.5rem;
}
body:has(.st-key-login_card) [data-testid="stVerticalBlockBorderWrapper"],
body:has(.st-key-signup_card) [data-testid="stVerticalBlockBorderWrapper"] {
  border-color: var(--auth-border);
  border-radius: 8px;
  background: var(--auth-white);
}
body:has(.st-key-login_card) .st-key-login_card [data-testid="stForm"],
body:has(.st-key-signup_card) .st-key-signup_card [data-testid="stForm"] {
  border: 0;
  padding: 0;
}
body:has(.st-key-login_card) .st-key-login_card h1,
body:has(.st-key-login_card) .st-key-login_card h2,
body:has(.st-key-login_card) .st-key-login_card h3,
body:has(.st-key-login_card) .st-key-login_card label,
body:has(.st-key-login_card) .st-key-login_card p,
body:has(.st-key-signup_card) .st-key-signup_card h1,
body:has(.st-key-signup_card) .st-key-signup_card h2,
body:has(.st-key-signup_card) .st-key-signup_card h3,
body:has(.st-key-signup_card) .st-key-signup_card label,
body:has(.st-key-signup_card) .st-key-signup_card p {
  color: var(--auth-navy);
}
body:has(.st-key-login_card) .auth-kicker,
body:has(.st-key-signup_card) .auth-kicker {
  margin-bottom: 0.35rem;
  color: var(--auth-blue);
  font-size: 0.76rem;
  font-weight: 700;
  letter-spacing: 0.09em;
  text-transform: uppercase;
}
body:has(.st-key-login_card) .auth-copy,
body:has(.st-key-login_card) .auth-footnote,
body:has(.st-key-signup_card) .auth-copy,
body:has(.st-key-signup_card) .auth-footnote {
  color: var(--auth-body);
}
body:has(.st-key-login_card) .st-key-login_card .auth-links a,
body:has(.st-key-signup_card) .st-key-signup_card .auth-links a {
  color: var(--auth-blue);
  font-weight: 600;
  text-underline-offset: 3px;
}
body:has(.st-key-login_card) .st-key-login_card .auth-links a:hover,
body:has(.st-key-signup_card) .st-key-signup_card .auth-links a:hover {
  color: var(--auth-blue-hover);
}
body:has(.st-key-login_card) .st-key-login_card [data-testid="stForm"] [data-testid="stBaseButton-primary"],
body:has(.st-key-login_card) .st-key-login_card [data-testid="stForm"] button[kind="primary"],
body:has(.st-key-signup_card) .st-key-signup_card [data-testid="stForm"] [data-testid="stBaseButton-primary"],
body:has(.st-key-signup_card) .st-key-signup_card [data-testid="stForm"] button[kind="primary"] {
  border: 1px solid var(--auth-blue) !important;
  border-radius: 8px;
  background: var(--auth-blue) !important;
  color: var(--auth-white) !important;
}
body:has(.st-key-login_card) .st-key-login_card [data-testid="stForm"] [data-testid="stBaseButton-primary"] *,
body:has(.st-key-login_card) .st-key-login_card [data-testid="stForm"] button[kind="primary"] *,
body:has(.st-key-signup_card) .st-key-signup_card [data-testid="stForm"] [data-testid="stBaseButton-primary"] *,
body:has(.st-key-signup_card) .st-key-signup_card [data-testid="stForm"] button[kind="primary"] * {
  color: var(--auth-white) !important;
}
body:has(.st-key-login_card) .st-key-login_card [data-testid="stForm"] [data-testid="stBaseButton-primary"]:hover,
body:has(.st-key-login_card) .st-key-login_card [data-testid="stForm"] button[kind="primary"]:hover,
body:has(.st-key-signup_card) .st-key-signup_card [data-testid="stForm"] [data-testid="stBaseButton-primary"]:hover,
body:has(.st-key-signup_card) .st-key-signup_card [data-testid="stForm"] button[kind="primary"]:hover {
  border-color: var(--auth-blue-hover) !important;
  background: var(--auth-blue-hover) !important;
  color: var(--auth-white) !important;
}
body:has(.st-key-login_card) .st-key-login_card [data-testid="stFormSubmitButton"],
body:has(.st-key-login_card) .st-key-login_card [data-testid="stFormSubmitButton"] button,
body:has(.st-key-login_card) .st-key-login_card button[data-testid="stFormSubmitButton"],
body:has(.st-key-signup_card) .st-key-signup_card [data-testid="stFormSubmitButton"],
body:has(.st-key-signup_card) .st-key-signup_card [data-testid="stFormSubmitButton"] button,
body:has(.st-key-signup_card) .st-key-signup_card button[data-testid="stFormSubmitButton"] {
  border: 1px solid var(--auth-blue) !important;
  border-radius: 8px !important;
  background: #1d4ed8 !important;
  color: #ffffff !important;
}
body:has(.st-key-login_card) .st-key-login_card [data-testid="stFormSubmitButton"] *,
body:has(.st-key-login_card) .st-key-login_card button[data-testid="stFormSubmitButton"] *,
body:has(.st-key-signup_card) .st-key-signup_card [data-testid="stFormSubmitButton"] *,
body:has(.st-key-signup_card) .st-key-signup_card button[data-testid="stFormSubmitButton"] * {
  color: #ffffff !important;
}
body:has(.st-key-login_card) .st-key-login_card [data-testid="stFormSubmitButton"]:hover,
body:has(.st-key-login_card) .st-key-login_card [data-testid="stFormSubmitButton"] button:hover,
body:has(.st-key-login_card) .st-key-login_card button[data-testid="stFormSubmitButton"]:hover,
body:has(.st-key-signup_card) .st-key-signup_card [data-testid="stFormSubmitButton"]:hover,
body:has(.st-key-signup_card) .st-key-signup_card [data-testid="stFormSubmitButton"] button:hover,
body:has(.st-key-signup_card) .st-key-signup_card button[data-testid="stFormSubmitButton"]:hover {
  border-color: var(--auth-blue-hover) !important;
  background: var(--auth-blue-hover) !important;
}
body:has(.st-key-login_card) .st-key-login_card .stFormSubmitButton,
body:has(.st-key-login_card) .st-key-login_card .stFormSubmitButton button,
body:has(.st-key-login_card) .st-key-login_card .stFormSubmitButton [data-testid^="stBaseButton-"],
body:has(.st-key-signup_card) .st-key-signup_card .stFormSubmitButton,
body:has(.st-key-signup_card) .st-key-signup_card .stFormSubmitButton button,
body:has(.st-key-signup_card) .st-key-signup_card .stFormSubmitButton [data-testid^="stBaseButton-"],
body:has(.st-key-login_card) .st-key-login_card [data-testid="stFormSubmitButton"],
body:has(.st-key-login_card) .st-key-login_card [data-testid="stFormSubmitButton"] button,
body:has(.st-key-login_card) .st-key-login_card [data-testid="stFormSubmitButton"] [data-testid^="stBaseButton-"],
body:has(.st-key-signup_card) .st-key-signup_card [data-testid="stFormSubmitButton"],
body:has(.st-key-signup_card) .st-key-signup_card [data-testid="stFormSubmitButton"] button,
body:has(.st-key-signup_card) .st-key-signup_card [data-testid="stFormSubmitButton"] [data-testid^="stBaseButton-"] {
  border: 1px solid #1d4ed8 !important;
  border-radius: 8px !important;
  background: #1d4ed8 !important;
  color: #ffffff !important;
}
body:has(.st-key-login_card) .st-key-login_card .stFormSubmitButton *,
body:has(.st-key-signup_card) .st-key-signup_card .stFormSubmitButton *,
body:has(.st-key-login_card) .st-key-login_card [data-testid="stFormSubmitButton"] *,
body:has(.st-key-signup_card) .st-key-signup_card [data-testid="stFormSubmitButton"] * {
  color: #ffffff !important;
}
body:has(.st-key-login_card) .st-key-login_card .stFormSubmitButton:hover,
body:has(.st-key-login_card) .st-key-login_card .stFormSubmitButton button:hover,
body:has(.st-key-login_card) .st-key-login_card .stFormSubmitButton [data-testid^="stBaseButton-"]:hover,
body:has(.st-key-login_card) .st-key-login_card [data-testid="stFormSubmitButton"]:hover,
body:has(.st-key-login_card) .st-key-login_card [data-testid="stFormSubmitButton"] button:hover,
body:has(.st-key-login_card) .st-key-login_card [data-testid="stFormSubmitButton"] [data-testid^="stBaseButton-"]:hover,
body:has(.st-key-signup_card) .st-key-signup_card .stFormSubmitButton:hover,
body:has(.st-key-signup_card) .st-key-signup_card .stFormSubmitButton button:hover,
body:has(.st-key-signup_card) .st-key-signup_card .stFormSubmitButton [data-testid^="stBaseButton-"]:hover,
body:has(.st-key-signup_card) .st-key-signup_card [data-testid="stFormSubmitButton"]:hover,
body:has(.st-key-signup_card) .st-key-signup_card [data-testid="stFormSubmitButton"] button:hover,
body:has(.st-key-signup_card) .st-key-signup_card [data-testid="stFormSubmitButton"] [data-testid^="stBaseButton-"]:hover {
  border-color: var(--auth-blue-hover) !important;
  background: var(--auth-blue-hover) !important;
}
body:has(.st-key-login_card) .st-key-login_card [data-testid="stLinkButton"] a,
body:has(.st-key-login_card) .st-key-login_card [data-testid="stLinkButton"] button,
body:has(.st-key-login_card) .st-key-login_card a[data-testid="stLinkButton"] {
  border: 1px solid var(--auth-blue) !important;
  border-radius: 8px !important;
  background: var(--auth-white) !important;
  color: var(--auth-blue) !important;
}
body:has(.st-key-login_card) .st-key-login_card [data-testid="stLinkButton"] a:hover,
body:has(.st-key-login_card) .st-key-login_card [data-testid="stLinkButton"] button:hover,
body:has(.st-key-login_card) .st-key-login_card a[data-testid="stLinkButton"]:hover {
  border-color: var(--auth-blue-hover) !important;
  background: var(--auth-pale) !important;
  color: var(--auth-blue-hover) !important;
}
body:has(.st-key-login_card) .st-key-login_card [data-testid="stLinkButton"] a *,
body:has(.st-key-login_card) .st-key-login_card [data-testid="stLinkButton"] button *,
body:has(.st-key-login_card) .st-key-login_card a[data-testid="stLinkButton"] * {
  color: var(--auth-blue) !important;
}
body:has(.st-key-login_card) .st-key-login_card [data-testid="stLinkButton"] a:hover *,
body:has(.st-key-login_card) .st-key-login_card [data-testid="stLinkButton"] button:hover *,
body:has(.st-key-login_card) .st-key-login_card a[data-testid="stLinkButton"]:hover * {
  color: var(--auth-blue-hover) !important;
}
body:has(.st-key-login_card) .st-key-login_card [data-testid="stTextInput"] [data-baseweb="input"] > div,
body:has(.st-key-signup_card) .st-key-signup_card [data-testid="stTextInput"] [data-baseweb="input"] > div {
  border: 1px solid var(--auth-border) !important;
  border-radius: 8px !important;
  background: var(--auth-white) !important;
  color: var(--auth-navy) !important;
  color-scheme: light !important;
}
body:has(.st-key-login_card) .st-key-login_card [data-testid="stTextInput"] input,
body:has(.st-key-signup_card) .st-key-signup_card [data-testid="stTextInput"] input {
  border: 0 !important;
  background: transparent !important;
  color: var(--auth-navy) !important;
  color-scheme: light !important;
  caret-color: var(--auth-navy);
}
body:has(.st-key-login_card) .st-key-login_card [data-testid="stTextInput"] [data-baseweb="input"]:hover > div,
body:has(.st-key-signup_card) .st-key-signup_card [data-testid="stTextInput"] [data-baseweb="input"]:hover > div {
  border-color: #94a3b8 !important;
}
body:has(.st-key-login_card) .st-key-login_card [data-testid="stTextInput"] [data-baseweb="input"]:has(input:focus) > div,
body:has(.st-key-signup_card) .st-key-signup_card [data-testid="stTextInput"] [data-baseweb="input"]:has(input:focus) > div {
  border-color: var(--auth-blue) !important;
  box-shadow: 0 0 0 2px rgb(29 78 216 / 22%) !important;
}
body:has(.st-key-login_card) .st-key-login_card [data-testid="stTextInput"] input::placeholder,
body:has(.st-key-signup_card) .st-key-signup_card [data-testid="stTextInput"] input::placeholder {
  color: var(--auth-muted) !important;
  opacity: 1;
}
body:has(.st-key-login_card) .st-key-login_card [data-testid="stTextInput"] input:-webkit-autofill,
body:has(.st-key-signup_card) .st-key-signup_card [data-testid="stTextInput"] input:-webkit-autofill,
body:has(.st-key-login_card) .st-key-login_card [data-testid="stTextInput"] input:-webkit-autofill:hover,
body:has(.st-key-signup_card) .st-key-signup_card [data-testid="stTextInput"] input:-webkit-autofill:hover,
body:has(.st-key-login_card) .st-key-login_card [data-testid="stTextInput"] input:-webkit-autofill:focus,
body:has(.st-key-signup_card) .st-key-signup_card [data-testid="stTextInput"] input:-webkit-autofill:focus,
body:has(.st-key-login_card) .st-key-login_card [data-testid="stTextInput"] input:autofill,
body:has(.st-key-signup_card) .st-key-signup_card [data-testid="stTextInput"] input:autofill,
body:has(.st-key-login_card) .st-key-login_card [data-testid="stTextInput"] input:-moz-autofill,
body:has(.st-key-signup_card) .st-key-signup_card [data-testid="stTextInput"] input:-moz-autofill {
  -webkit-text-fill-color: var(--auth-navy) !important;
  box-shadow: 0 0 0 1000px var(--auth-white) inset !important;
  transition: background-color 9999s ease-out 0s;
}
body:has(.st-key-signup_card) .st-key-signup_card [data-testid="stTextInput"]:has(input[type="password"]) [data-baseweb="input"],
body:has(.st-key-signup_card) .st-key-signup_card [data-testid="stTextInput"]:has(input[type="password"]) div:has(> button),
body:has(.st-key-signup_card) .st-key-signup_card [data-testid="stTextInput"]:has(input[type="password"]) div:has(button),
body:has(.st-key-signup_card) .st-key-signup_card [data-testid="stTextInput"]:has(input[type="password"]) [data-testid="stTextInputPasswordVisibilityToggle"],
body:has(.st-key-signup_card) .st-key-signup_card [data-testid="stTextInput"]:has(input[type="password"]) button {
  border: 0 !important;
  background: #ffffff !important;
  color: var(--auth-navy) !important;
}
body:has(.st-key-signup_card) .st-key-signup_card [data-testid="stTextInput"]:has(input[type="password"]) button:hover {
  background: #ffffff !important;
}
body:has(.st-key-signup_card) .st-key-signup_card [data-testid="stTextInput"]:has(input[type="password"]) button svg {
  color: var(--auth-navy) !important;
  fill: var(--auth-navy) !important;
  stroke: var(--auth-navy) !important;
}
body:has(.st-key-signup_card) .st-key-signup_card [data-testid="stTextInput"]:has(input[type="password"]) button svg * {
  fill: var(--auth-navy) !important;
  stroke: var(--auth-navy) !important;
}
body:has(.st-key-login_card) .st-key-login_card [data-testid="stAlert"][kind="error"],
body:has(.st-key-login_card) .st-key-login_card [role="alert"],
body:has(.st-key-signup_card) .st-key-signup_card [data-testid="stAlert"][kind="error"],
body:has(.st-key-signup_card) .st-key-signup_card [role="alert"] {
  border-color: #fecaca !important;
  background: var(--auth-error-bg) !important;
  color: var(--auth-error-text) !important;
}
body:has(.st-key-login_card) .st-key-login_card [data-testid="stAlert"][kind="error"] *,
body:has(.st-key-login_card) .st-key-login_card [role="alert"] *,
body:has(.st-key-signup_card) .st-key-signup_card [data-testid="stAlert"][kind="error"] *,
body:has(.st-key-signup_card) .st-key-signup_card [role="alert"] * {
  color: var(--auth-error-text) !important;
}
body:has(.st-key-login_card) .st-key-login_card input:focus-visible,
body:has(.st-key-login_card) .st-key-login_card button:focus-visible,
body:has(.st-key-login_card) .st-key-login_card a:focus-visible,
body:has(.st-key-signup_card) .st-key-signup_card input:focus-visible,
body:has(.st-key-signup_card) .st-key-signup_card button:focus-visible,
body:has(.st-key-signup_card) .st-key-signup_card a:focus-visible {
  outline: 3px solid var(--auth-blue) !important;
  outline-offset: 3px !important;
}
@media (max-width: 480px) {
  body:has(.st-key-login_card) .block-container,
  body:has(.st-key-signup_card) .block-container {
    padding: 2rem 1rem 3rem;
  }
}
body:has(.st-key-auth_layout) [data-testid="stAppViewContainer"],
body:has(.st-key-auth_layout) [data-testid="stMain"] {
  background: #ffffff;
}
body:has(.st-key-auth_layout) {
  color-scheme: light !important;
  font-family: Inter, ui-sans-serif, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
}
body:has(.st-key-auth_layout) .block-container {
  width: 100%;
  max-width: none;
  margin: 0;
  padding: 0 !important;
}
body:has(.st-key-auth_layout) [data-testid="stMainBlockContainer"] {
  width: 100%;
  max-width: none;
  margin: 0;
  padding: 0 !important;
}
body:has(.st-key-auth_layout) .st-key-auth_layout {
  box-sizing: border-box;
  width: 100%;
  max-width: 1160px;
  margin-inline: auto;
  padding: clamp(2.5rem, 5vh, 4rem) 2rem 3.5rem;
}
body:has(.st-key-auth_layout) .st-key-auth_layout [data-testid="stHorizontalBlock"] {
  align-items: stretch;
  gap: clamp(1.5rem, 4vw, 4rem);
}
body:has(.st-key-auth_layout) .st-key-auth_layout [data-testid="column"] {
  display: flex;
  align-items: stretch;
}
body:has(.st-key-login_card) .st-key-login_card [data-testid="stVerticalBlockBorderWrapper"],
body:has(.st-key-signup_card) .st-key-signup_card [data-testid="stVerticalBlockBorderWrapper"] {
  height: 100%;
  border: 0;
  border-radius: 0;
  background: transparent;
  padding: clamp(1rem, 3vw, 2.5rem);
  box-shadow: none;
}
.auth-brand-panel {
  display: flex;
  min-height: 590px;
  height: 100%;
  flex-direction: column;
  justify-content: space-between;
  overflow: visible;
  padding: clamp(1.75rem, 4vw, 3.25rem);
  border: 1px solid #dce8fb;
  border-radius: 24px;
  background:
    radial-gradient(circle at 90% 8%, rgb(29 78 216 / 10%), transparent 34%),
    linear-gradient(145deg, #f7faff, #eff5ff 72%, #e6efff);
  color: #0b1f44;
}
.auth-panel-brand {
  display: inline-flex;
  align-items: center;
  gap: 11px;
  color: #0b1f44;
  font-size: 1.05rem;
  font-weight: 750;
  letter-spacing: -.03em;
}
.auth-panel-logo,
.product-mark {
  display: block;
  width: 38px;
  height: 38px;
  flex: 0 0 auto;
  filter: drop-shadow(0 2px 5px rgb(37 99 235 / 24%));
  object-fit: contain;
  vertical-align: middle;
}
.auth-panel-message {
  margin: 2.5rem 0;
}
.auth-panel-eyebrow {
  margin: 0 0 .8rem;
  color: #1d4ed8;
  font-size: .74rem;
  font-weight: 750;
  letter-spacing: .11em;
  text-transform: uppercase;
}
.auth-panel-message h2 {
  max-width: 460px;
  margin: 0 0 1rem;
  color: #0b1f44;
  font-size: clamp(2rem, 4vw, 3rem);
  font-weight: 760;
  letter-spacing: -.055em;
  line-height: 1.08;
}
.auth-panel-message p {
  max-width: 420px;
  margin: 0;
  color: #52627a;
  font-size: 1rem;
  line-height: 1.65;
}
.auth-panel-preview {
  padding: 1rem;
  border: 1px solid #d8e4f5;
  border-radius: 16px;
  background: rgb(255 255 255 / 88%);
  box-shadow: 0 16px 36px rgb(11 31 68 / 8%);
}
.auth-preview-heading {
  display: flex;
  align-items: center;
  gap: .55rem;
  margin-bottom: .9rem;
  color: #52627a;
  font-size: .72rem;
  font-weight: 700;
}
.auth-preview-dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background: #22c55e;
}
.auth-preview-question {
  margin-bottom: .7rem;
  padding: .8rem .9rem;
  border-radius: 11px 11px 11px 3px;
  background: #eff5ff;
  color: #0b1f44;
  font-size: .84rem;
  font-weight: 600;
}
.auth-preview-answer {
  margin-left: 14%;
  padding: .75rem .9rem;
  border-radius: 11px 11px 3px 11px;
  background: #1d4ed8;
  color: #ffffff;
  font-size: .8rem;
  line-height: 1.5;
}
.auth-panel-caption {
  margin: .85rem 0 0;
  color: #52627a;
  font-size: .72rem;
}
body:has(.st-key-login_card) .st-key-login_card h1,
body:has(.st-key-signup_card) .st-key-signup_card h1 {
  margin-bottom: .4rem;
  color: #0b1f44;
  font-size: clamp(1.8rem, 3vw, 2.25rem);
  font-weight: 760;
  letter-spacing: -.045em;
}
body:has(.st-key-login_card) .st-key-login_card [data-testid="stFormSubmitButton"] button,
body:has(.st-key-signup_card) .st-key-signup_card [data-testid="stFormSubmitButton"] button {
  min-height: 3rem;
  border: 1px solid #1d4ed8 !important;
  border-radius: 10px !important;
  background: #1d4ed8 !important;
  color: #ffffff !important;
  font-weight: 700;
}
body:has(.st-key-login_card) .st-key-login_card [data-testid="stTextInput"] button,
body:has(.st-key-signup_card) .st-key-signup_card [data-testid="stTextInput"] button {
  border: 0 !important;
  background: #ffffff !important;
  color: #0b1f44 !important;
  box-shadow: none !important;
}
body:has(.st-key-login_card) .st-key-login_card [data-testid="stTextInput"] button svg,
body:has(.st-key-signup_card) .st-key-signup_card [data-testid="stTextInput"] button svg {
  color: #52627a !important;
  fill: none !important;
  stroke: #52627a !important;
}
@media (max-width: 760px) {
  body:has(.st-key-auth_layout) .block-container {
    padding: 0 !important;
  }
  body:has(.st-key-auth_layout) .st-key-auth_layout {
    padding: 1.25rem 1rem 2.5rem;
  }
  body:has(.st-key-auth_layout) .st-key-auth_layout [data-testid="stHorizontalBlock"] {
    flex-direction: column;
    gap: 1.25rem;
  }
  body:has(.st-key-auth_layout) .st-key-auth_layout [data-testid="column"] {
    width: 100% !important;
    flex: 1 1 100% !important;
  }
  .auth-brand-panel {
    min-height: 0;
    gap: 1.5rem;
    padding: 1.5rem;
  }
  .auth-panel-message {
    margin: .5rem 0;
  }
  body:has(.st-key-login_card) .st-key-login_card [data-testid="stVerticalBlockBorderWrapper"],
  body:has(.st-key-signup_card) .st-key-signup_card [data-testid="stVerticalBlockBorderWrapper"] {
    padding: .75rem 0;
  }
}
body:has(.st-key-login_card) {
  --auth-navy: #0f172a;
  --auth-blue: #2563eb;
  --auth-blue-hover: #1d4ed8;
  --auth-pale: #eff6ff;
  --auth-body: #334155;
  --auth-muted: #64748b;
  --auth-border: #e2e8f0;
  min-height: 100vh;
  background: #f8fafc;
}
body:has(.st-key-login_card) [data-testid="stAppViewContainer"],
body:has(.st-key-login_card) [data-testid="stMain"] {
  min-height: 100vh;
  background: #f8fafc;
}
body:has(.st-key-login_card) [data-testid="stHeader"],
body:has(.st-key-login_card) [data-testid="stDecoration"] {
  display: none;
}
body:has(.st-key-login_card) .block-container {
  width: 100%;
  max-width: none;
  margin: 0;
  padding: 0 !important;
}
body:has(.st-key-login_card) [data-testid="stMainBlockContainer"] {
  width: 100%;
  max-width: none;
  margin: 0;
  padding: 0 !important;
}
body:has(.st-key-login_card) .st-key-auth_layout {
  box-sizing: border-box;
  width: 100%;
  max-width: none;
  min-height: 100vh;
  display: flex;
  flex-direction: column;
  justify-content: center;
  align-items: center;
  padding: 24px 16px;
}
body:has(.st-key-auth_layout) .st-key-landing_page,
body:has(.st-key-auth_layout) .st-key-nav_actions {
  display: none !important;
}
body:has(.st-key-login_card) .st-key-login_card {
  width: min(100%, 480px);
  max-width: 480px;
  margin-inline: auto;
}
body:has(.st-key-login_card) .st-key-login_card [data-testid="stVerticalBlockBorderWrapper"] {
  box-sizing: border-box;
  width: 100%;
  height: auto;
  border: 1px solid #e2e8f0;
  border-radius: 16px;
  background: #ffffff;
  padding: clamp(1.5rem, 5vw, 2.5rem);
  box-shadow: 0 16px 40px rgb(15 23 42 / 6%);
}
body:has(.st-key-login_card) .st-key-login_card h1 {
  color: #0f172a;
  font-size: clamp(2.125rem, 3vw, 2.375rem);
}
body:has(.st-key-login_card) .st-key-login_card .auth-copy {
  color: #475569;
  font-size: 16px;
  line-height: 1.55;
}
body:has(.st-key-login_card) .st-key-login_card label {
  color: #0f172a;
  font-size: 15px;
  font-weight: 600;
}
body:has(.st-key-login_card) .st-key-login_card [data-testid="stTextInput"] [data-baseweb="input"] > div {
  min-height: 48px;
}
body:has(.st-key-login_card) .st-key-login_card [data-testid="stTextInput"] input {
  font-size: 16px;
}
body:has(.st-key-login_card) .st-key-login_card [data-testid="stFormSubmitButton"],
body:has(.st-key-login_card) .st-key-login_card [data-testid="stFormSubmitButton"] button,
body:has(.st-key-login_card) .st-key-login_card button[data-testid="stFormSubmitButton"],
body:has(.st-key-login_card) .st-key-login_card .stFormSubmitButton,
body:has(.st-key-login_card) .st-key-login_card .stFormSubmitButton button,
body:has(.st-key-login_card) .st-key-login_card .stFormSubmitButton [data-testid^="stBaseButton-"] {
  min-height: 52px;
  border: 1px solid var(--auth-blue) !important;
  border-radius: 10px !important;
  background: var(--auth-blue) !important;
  color: #ffffff !important;
  font-size: 16px;
}
body:has(.st-key-login_card) .st-key-login_card [data-testid="stFormSubmitButton"]:hover,
body:has(.st-key-login_card) .st-key-login_card [data-testid="stFormSubmitButton"] button:hover,
body:has(.st-key-login_card) .st-key-login_card button[data-testid="stFormSubmitButton"]:hover,
body:has(.st-key-login_card) .st-key-login_card .stFormSubmitButton:hover,
body:has(.st-key-login_card) .st-key-login_card .stFormSubmitButton button:hover,
body:has(.st-key-login_card) .st-key-login_card .stFormSubmitButton [data-testid^="stBaseButton-"]:hover {
  border-color: var(--auth-blue-hover) !important;
  background: var(--auth-blue-hover) !important;
}
body:has(.st-key-login_card) .st-key-login_card [data-testid="stLinkButton"] a,
body:has(.st-key-login_card) .st-key-login_card [data-testid="stLinkButton"] button {
  min-height: 52px;
  font-size: 16px;
}
body:has(.st-key-login_card) .st-key-login_card .auth-links,
body:has(.st-key-login_card) .st-key-login_card [data-testid="stCaptionContainer"] {
  color: #64748b;
  font-size: 14px;
  line-height: 1.5;
}
@media (max-width: 760px) {
  body:has(.st-key-login_card) .st-key-auth_layout {
    padding: 16px;
  }
  body:has(.st-key-login_card) .st-key-login_card [data-testid="stVerticalBlockBorderWrapper"] {
    padding: 24px;
  }
}
body:has(.st-key-login_card) .st-key-login_card [data-testid="stTextInputRootElement"] {
  display: flex !important;
  min-height: 48px !important;
  height: 48px !important;
  align-items: center !important;
  border: 1px solid #cbd5e1 !important;
  border-radius: 11px !important;
  background: #eff6ff !important;
  color: #0f172a !important;
  box-shadow: none !important;
  overflow: hidden;
}
body:has(.st-key-login_card) .st-key-login_card [data-testid="stTextInputRootElement"]:hover {
  border-color: #94a3b8 !important;
}
body:has(.st-key-login_card) .st-key-login_card [data-testid="stTextInputRootElement"]:focus-within {
  border-color: #2563eb !important;
  box-shadow: 0 0 0 3px rgb(37 99 235 / 18%) !important;
}
body:has(.st-key-login_card) .st-key-login_card [data-testid="stTextInputRootElement"] input {
  min-width: 0;
  padding: 0 12px !important;
  background: transparent !important;
  color: #0f172a !important;
  -webkit-text-fill-color: #0f172a !important;
  caret-color: #0f172a !important;
}
body:has(.st-key-login_card) .st-key-login_card [data-testid="stTextInputRootElement"] input::placeholder {
  color: #64748b !important;
  opacity: 1;
}
body:has(.st-key-login_card) .st-key-login_card [data-testid="stTextInputRootElement"] input:-webkit-autofill,
body:has(.st-key-login_card) .st-key-login_card [data-testid="stTextInputRootElement"] input:-webkit-autofill:hover,
body:has(.st-key-login_card) .st-key-login_card [data-testid="stTextInputRootElement"] input:-webkit-autofill:focus,
body:has(.st-key-login_card) .st-key-login_card [data-testid="stTextInputRootElement"] input:autofill,
body:has(.st-key-login_card) .st-key-login_card [data-testid="stTextInputRootElement"] input:-moz-autofill {
  box-shadow: 0 0 0 1000px #eff6ff inset !important;
  -webkit-text-fill-color: #0f172a !important;
}
body:has(.st-key-login_card) .st-key-login_card [data-testid="stTextInputRootElement"] div:has(button) {
  border: 0 !important;
  background: transparent !important;
}
body:has(.st-key-login_card) .st-key-login_card [data-testid="stTextInputRootElement"] button {
  display: inline-flex !important;
  width: 40px;
  min-width: 40px;
  height: 40px;
  flex: 0 0 40px;
  align-items: center;
  justify-content: center;
  margin: 0 4px 0 auto;
  padding: 0 !important;
  border: 0 !important;
  border-radius: 8px !important;
  background: transparent !important;
  color: #475569 !important;
  box-shadow: none !important;
}
body:has(.st-key-login_card) .st-key-login_card [data-testid="stTextInputRootElement"] button:hover {
  background: #dbeafe !important;
  color: #0f172a !important;
}
body:has(.st-key-login_card) .st-key-login_card [data-testid="stTextInputRootElement"] button svg {
  width: 18px;
  height: 18px;
  color: currentColor !important;
  fill: none !important;
  stroke: currentColor !important;
}
body:has(.st-key-login_card) .st-key-login_card [data-testid="stTextInputRootElement"] button svg * {
  fill: none !important;
  stroke: currentColor !important;
}
body:has(.st-key-login_card) .st-key-login_card [data-testid="stTextInputRootElement"],
body:has(.st-key-signup_card) .st-key-signup_card [data-testid="stTextInputRootElement"] {
  box-sizing: border-box;
  border: 1px solid #cbd5e1 !important;
  border-radius: 11px !important;
  background: #eff6ff !important;
  box-shadow: none !important;
  outline: none !important;
}
body:has(.st-key-login_card) .st-key-login_card [data-testid="stTextInputRootElement"]:hover:not(:focus-within),
body:has(.st-key-signup_card) .st-key-signup_card [data-testid="stTextInputRootElement"]:hover:not(:focus-within) {
  border-color: #94a3b8 !important;
}
body:has(.st-key-login_card) .st-key-login_card [data-testid="stTextInputRootElement"]:focus-within,
body:has(.st-key-signup_card) .st-key-signup_card [data-testid="stTextInputRootElement"]:focus-within {
  border: 1px solid #1d4ed8 !important;
  box-shadow: 0 0 0 3px rgb(29 78 216 / 16%) !important;
  outline: none !important;
}
body:has(.st-key-login_card) .st-key-login_card [data-testid="stTextInputRootElement"] input,
body:has(.st-key-login_card) .st-key-login_card [data-testid="stTextInputRootElement"] input:hover,
body:has(.st-key-login_card) .st-key-login_card [data-testid="stTextInputRootElement"] input:focus,
body:has(.st-key-login_card) .st-key-login_card [data-testid="stTextInputRootElement"] input:focus-visible,
body:has(.st-key-login_card) .st-key-login_card [data-testid="stTextInputRootElement"] input:active,
body:has(.st-key-signup_card) .st-key-signup_card [data-testid="stTextInputRootElement"] input,
body:has(.st-key-signup_card) .st-key-signup_card [data-testid="stTextInputRootElement"] input:hover,
body:has(.st-key-signup_card) .st-key-signup_card [data-testid="stTextInputRootElement"] input:focus,
body:has(.st-key-signup_card) .st-key-signup_card [data-testid="stTextInputRootElement"] input:focus-visible,
body:has(.st-key-signup_card) .st-key-signup_card [data-testid="stTextInputRootElement"] input:active {
  border: 0 !important;
  outline: none !important;
  box-shadow: none !important;
  background: transparent !important;
}
body:has(.st-key-login_card) .st-key-login_card [data-testid="stTextInputRootElement"] input:-webkit-autofill,
body:has(.st-key-login_card) .st-key-login_card [data-testid="stTextInputRootElement"] input:-webkit-autofill:hover,
body:has(.st-key-login_card) .st-key-login_card [data-testid="stTextInputRootElement"] input:-webkit-autofill:focus,
body:has(.st-key-login_card) .st-key-login_card [data-testid="stTextInputRootElement"] input:autofill,
body:has(.st-key-login_card) .st-key-login_card [data-testid="stTextInputRootElement"] input:-moz-autofill,
body:has(.st-key-signup_card) .st-key-signup_card [data-testid="stTextInputRootElement"] input:-webkit-autofill,
body:has(.st-key-signup_card) .st-key-signup_card [data-testid="stTextInputRootElement"] input:-webkit-autofill:hover,
body:has(.st-key-signup_card) .st-key-signup_card [data-testid="stTextInputRootElement"] input:-webkit-autofill:focus,
body:has(.st-key-signup_card) .st-key-signup_card [data-testid="stTextInputRootElement"] input:autofill,
body:has(.st-key-signup_card) .st-key-signup_card [data-testid="stTextInputRootElement"] input:-moz-autofill {
  border: 0 !important;
  outline: none !important;
  box-shadow: none !important;
  background: transparent !important;
  -webkit-text-fill-color: #0f172a !important;
}
body:has(.st-key-login_card) .st-key-login_card [data-testid="InputInstructions"],
body:has(.st-key-signup_card) .st-key-signup_card [data-testid="InputInstructions"] {
  display: none !important;
}
body:has(.st-key-login_card) .st-key-login_navigation button,
body:has(.st-key-signup_card) .st-key-signup_navigation button {
  min-height: auto;
  padding: 0;
  border: 0 !important;
  background: transparent !important;
  color: var(--auth-blue) !important;
  font-weight: 600;
  text-decoration: underline;
  text-underline-offset: 3px;
  box-shadow: none !important;
}
body:has(.landing-page) .st-key-nav_actions {
  position: fixed;
  z-index: 30;
  top: 23px;
  right: max(calc((100vw - 1200px) / 2), 24px);
  width: 300px;
  padding: 0;
}
body:has(.landing-page) .st-key-nav_actions [data-testid="stHorizontalBlock"] {
  justify-content: flex-end;
  align-items: center;
  gap: 16px;
}
body:has(.landing-page) .st-key-nav_actions .st-key-landing_login button,
body:has(.landing-page) .st-key-nav_actions .st-key-landing_dashboard button {
  min-height: 42px;
  border-radius: 10px;
  font-size: 17px;
}
body:has(.landing-page) .st-key-nav_actions .st-key-landing_login button {
  padding: 0 16px;
  border: 1px solid #cbd5e1 !important;
  background: #ffffff !important;
  color: #0f172a !important;
  font-weight: 600;
  box-shadow: none !important;
  transition: border-color 160ms ease, color 160ms ease;
}
body:has(.landing-page) .st-key-nav_actions .st-key-landing_login button:hover {
  border-color: #3563e9 !important;
  background: #ffffff !important;
  color: #3563e9 !important;
}
body:has(.landing-page) .st-key-nav_actions .st-key-landing_dashboard button {
  padding: 0 16px;
  border: 1px solid #2563eb !important;
  background: #2563eb !important;
  color: #ffffff !important;
  font-weight: 650;
}
body:has(.landing-page) .st-key-nav_actions .st-key-landing_dashboard button:hover {
  border-color: #1d4ed8 !important;
  background: #1d4ed8 !important;
}
@media (max-width: 880px) {
  body:has(.landing-page) .st-key-nav_actions {
    top: 19px;
  }
}
@media (max-width: 720px) {
  body:has(.landing-page) .st-key-nav_actions {
    top: 17px;
  }
}
@media (max-width: 540px) {
  body:has(.landing-page) .st-key-nav_actions {
    top: 15px;
  }
}
@media (max-width: 760px) {
  body:has(.landing-page) .st-key-nav_actions {
    right: 72px;
    width: 180px;
  }
  body:has(.landing-page) .st-key-nav_actions .st-key-landing_dashboard {
    display: none;
  }
}
</style>
"""


def _users_db_path() -> Path:
    configured_path = os.getenv("AI_INTERVIEW_USERS_DB")
    return Path(configured_path) if configured_path else DEFAULT_USERS_DB


def _clear_password_fields(*keys: str) -> None:
    for key in keys:
        st.session_state.pop(key, None)


def _login_callback(store: AuthStore) -> None:
    email = st.session_state.get("login_email", "")
    password = st.session_state.get("login_password", "")
    try:
        result = store.authenticate(email, password)
    except sqlite3.Error:
        st.session_state["_auth_error"] = (
            "Authentication is temporarily unavailable. Please try again."
        )
    else:
        if result.status == "authenticated":
            st.session_state["_auth_mode"] = "account"
            st.session_state["_auth_user_name"] = result.full_name
            st.session_state.pop("_auth_error", None)
        elif result.status == "locked":
            minutes = max(1, (result.retry_after_seconds + 59) // 60)
            st.session_state["_auth_error"] = (
                f"Too many failed attempts. Try again in {minutes} minutes."
            )
        else:
            st.session_state["_auth_error"] = "Incorrect email or password"
    finally:
        _clear_password_fields("login_password")


def _signup_callback(store: AuthStore) -> None:
    try:
        store.create_account(
            st.session_state.get("signup_name", ""),
            st.session_state.get("signup_email", ""),
            st.session_state.get("signup_password", ""),
            st.session_state.get("signup_confirm_password", ""),
        )
    except AuthValidationError as error:
        st.session_state["_auth_error"] = str(error)
    except sqlite3.Error:
        st.session_state["_auth_error"] = (
            "Account creation is temporarily unavailable. Please try again."
        )
    else:
        st.session_state["_auth_error"] = ""
        st.session_state["_auth_notice"] = (
            "Account created. Log in with your email and password."
        )
        st.session_state["_auth_page"] = "login"
    finally:
        _clear_password_fields("signup_password", "signup_confirm_password")


def _render_auth_styles() -> None:
    st.markdown(AUTH_STYLES, unsafe_allow_html=True)


def _render_auth_brand_panel() -> None:
    logo = _logo_markup("auth-panel-logo")
    st.html(
        f"""
        <section class="auth-brand-panel">
          <div class="auth-panel-brand">
            {logo}
            <span>AI Interviewer</span>
          </div>
          <div class="auth-panel-message">
            <p class="auth-panel-eyebrow">A practical interview rehearsal</p>
            <h2>Practise with confidence.</h2>
            <p>Prepare for your next interview with questions based on your resume and the role you want.</p>
          </div>
          <div class="auth-panel-preview">
            <div class="auth-preview-heading">
              <span class="auth-preview-dot" aria-hidden="true"></span>
              <span>Sample interview</span>
            </div>
            <div class="auth-preview-question">Tell me about a challenge you worked through.</div>
            <div class="auth-preview-answer">I broke the issue into smaller steps and tested a change before rolling it out.</div>
            <p class="auth-panel-caption">An example conversation from a practice session.</p>
          </div>
        </section>
        """,
    )


def _render_login(store: AuthStore, initial_error: str = "") -> None:
    with st.container(key="auth_layout"):
        with st.container(border=True, key="login_card"):
            st.markdown('<p class="auth-kicker">Welcome back</p>', unsafe_allow_html=True)
            st.title("Log in")
            st.markdown(
                '<p class="auth-copy">Sign in to continue to your interview workspace.</p>',
                unsafe_allow_html=True,
            )

            notice = st.session_state.pop("_auth_notice", "")
            if notice:
                st.success(notice)
            error = st.session_state.pop("_auth_error", "") or initial_error
            if error:
                st.error(error)

            with st.form("login_form"):
                st.text_input("Email", key="login_email", autocomplete="email")
                st.text_input(
                    "Password",
                    type="password",
                    key="login_password",
                    autocomplete="current-password",
                )
                st.form_submit_button(
                    "Log in",
                    type="primary",
                    width="stretch",
                    on_click=_login_callback,
                    args=(store,),
                )

            st.write("")
            st.button(
                "Try Demo",
                key="auth_try_demo",
                on_click=_navigate_to_page,
                args=("demo",),
                width="stretch",
            )
            st.markdown(
                '<p class="auth-links">New here?</p>',
                unsafe_allow_html=True,
            )
            with st.container(horizontal=True, key="login_navigation"):
                st.button(
                    "Create an account",
                    key="auth_go_signup",
                    type="tertiary",
                    on_click=_navigate_to_page,
                    args=("signup",),
                )
                st.button(
                    "Back to landing page",
                    key="auth_go_landing",
                    type="tertiary",
                    on_click=_navigate_to_page,
                    args=("landing",),
                )
            st.caption(
                "Demo sessions use the project's real Groq and Beyond Presence credits."
            )


def _render_signup(store: AuthStore) -> None:
    with st.container(key="auth_layout"):
        panel_column, form_column = st.columns([1, 1], gap="large")
        with panel_column:
            _render_auth_brand_panel()
        with form_column:
            with st.container(border=True, key="signup_card"):
                st.markdown('<p class="auth-kicker">Get started</p>', unsafe_allow_html=True)
                st.title("Create an account")
                st.markdown(
                    '<p class="auth-copy">Create an account to open the interview workspace.</p>',
                    unsafe_allow_html=True,
                )
                error = st.session_state.pop("_auth_error", "")
                if error:
                    st.error(error)

                with st.form("signup_form"):
                    st.text_input("Full name", key="signup_name", autocomplete="name")
                    st.text_input("Email", key="signup_email", autocomplete="email")
                    st.text_input(
                        "Password",
                        type="password",
                        key="signup_password",
                        autocomplete="new-password",
                    )
                    st.text_input(
                        "Confirm password",
                        type="password",
                        key="signup_confirm_password",
                        autocomplete="new-password",
                    )
                    st.form_submit_button(
                        "Sign up",
                        type="primary",
                        width="stretch",
                        on_click=_signup_callback,
                        args=(store,),
                    )

                st.markdown(
                    '<p class="auth-links">Already have an account?</p>',
                    unsafe_allow_html=True,
                )
                with st.container(horizontal=True, key="signup_navigation"):
                    st.button(
                        "Log in",
                        key="signup_go_login",
                        type="tertiary",
                        on_click=_navigate_to_page,
                        args=("login",),
                    )
                    st.button(
                        "Back to landing page",
                        key="signup_go_landing",
                        type="tertiary",
                        on_click=_navigate_to_page,
                        args=("landing",),
                    )


def _render_landing_page() -> None:
    html_path = LANDING_DIR / "index.html"
    css_path = LANDING_DIR / "styles.css"
    page = _cached_text_file(str(html_path), html_path.stat().st_mtime_ns)
    styles = _cached_text_file(str(css_path), css_path.stat().st_mtime_ns)
    stylesheet_link = '<link rel="stylesheet" href="styles.css">'
    if stylesheet_link not in page:
        raise RuntimeError("The landing page stylesheet link is missing.")
    if "<body>" not in page or "</body>" not in page:
        raise RuntimeError("The landing page body wrapper is missing.")

    landing_images = (('src="./logo.svg"', LOGO_PATH),)
    for image_reference, image_path in landing_images:
        if image_reference not in page:
            raise RuntimeError(
                f"The landing page image reference is missing: {image_reference}"
            )
        image_data = _cached_base64_file(
            str(image_path), image_path.stat().st_mtime_ns
        )
        page = page.replace(
            image_reference,
            f'src="data:image/svg+xml;base64,{image_data}"',
        )
    page = page.replace(stylesheet_link, f"<style>\n{styles}\n</style>", 1)
    page = page.replace("http://localhost:8501", escape(APP_URL, quote=True))
    if '<div class="landing-page">' not in page:
        page = page.replace("<body>", '<body><div class="landing-page">', 1)
        page = page.replace("</body>", "</div></body>", 1)
    page = page.replace(
        '<div class="landing-page">',
        '<div class="landing-page streamlit-landing">',
        1,
    )
    page = page.replace('href="?page=login"', 'href="#login"')
    with st.container(horizontal=True, key="nav_actions"):
        st.button(
            "Login",
            key="landing_login",
            type="tertiary",
            on_click=_navigate_to_page,
            args=("login",),
        )
        st.button(
            "Go to Dashboard →",
            key="landing_dashboard",
            type="primary",
            on_click=_navigate_to_page,
            args=("login",),
        )
    with st.container(key="landing_page"):
        st.html(page)


def _logout() -> None:
    st.query_params.clear()
    st.session_state.clear()


def _render_session_controls(auth_mode: str) -> None:
    logo = _logo_markup("product-mark")
    with st.container(key="auth_session_bar"):
        brand_column, user_column, action_column = st.columns([2, 5, 1])
        with brand_column:
            st.markdown(
                '<div class="product-topbar-brand">'
                f'{logo}'
                '<span>AI Interviewer</span></div>',
                unsafe_allow_html=True,
            )
        with user_column:
            if auth_mode == "demo":
                user_label = "Demo mode"
            else:
                user_label = escape(st.session_state.get("_auth_user_name", ""))
            st.markdown(
                f'<div class="product-topbar-user">{user_label}</div>',
                unsafe_allow_html=True,
            )
        with action_column:
            label = "Exit demo" if auth_mode == "demo" else "Log out"
            st.button(
                label,
                key="auth_exit",
                on_click=_logout,
                type="secondary",
                icon=":material/logout:",
            )


def _run_interview_app() -> None:
    runpy.run_path(str(STREAMLIT_APP), run_name="__main__")


def main() -> None:
    st.set_page_config(
        page_title="AI Interviewer",
        layout="wide",
        initial_sidebar_state="collapsed",
    )
    _render_auth_styles()
    store = _get_auth_store(str(_users_db_path()))
    auth_mode = st.session_state.get("_auth_mode")
    page = st.session_state.get("_auth_page")
    if page is None:
        page = st.query_params.get("page", "landing")
        st.session_state["_auth_page"] = page

    route = resolve_entry(page, auth_mode)
    if route == "landing":
        _render_landing_page()
        return
    if route == "interview":
        _render_session_controls(auth_mode)
        _run_interview_app()
        return
    if route == "demo":
        if store.consume_demo_slot(DEMO_SESSION_LIMIT):
            st.session_state.clear()
            st.session_state["_auth_mode"] = "demo"
            _render_session_controls("demo")
            _run_interview_app()
            return
        _render_login(
            store,
            initial_error=(
                "The daily demo limit has been reached. Please sign up or try again "
                "tomorrow."
            ),
        )
        return
    if route == "signup":
        _render_signup(store)
        return
    _render_login(store)


if __name__ == "__main__":
    main()
