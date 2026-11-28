import sys
import logging
from collections import OrderedDict, deque

import threading

import time

import re

from datetime import datetime

from pathlib import Path

import streamlit as st


from dotenv import load_dotenv

import textwrap

from html import escape

import streamlit.components.v1 as components

# ==========================================================

# CONFIGURATION

# ==========================================================

BASE_DIR = Path(__file__).resolve().parent

SRC_DIR = BASE_DIR / "src"

if str(SRC_DIR) not in sys.path:

    sys.path.insert(0, str(SRC_DIR))

from fitness_tools import TOOLS, render_tool

load_dotenv(BASE_DIR / ".env")

st.set_page_config(

    page_title="FitFusion AI",

    page_icon="💪",

    layout="wide",

    initial_sidebar_state="expanded",

)

# ==========================================================

# LOAD EXTERNAL CSS

# ==========================================================

@st.cache_data(show_spinner=False)
def read_css(path, modified):
    return Path(path).read_text(encoding="utf-8")

def load_css():

    css_file = BASE_DIR / "style.css"

    if css_file.exists():

        with open(css_file, "r", encoding="utf-8") as f:

            st.markdown(

                f"<style>{read_css(str(css_file), css_file.stat().st_mtime_ns)}</style>",

                unsafe_allow_html=True,

            )

    else:

        st.warning("style.css was not found.")

load_css()

st.markdown('\n<style>\n[data-testid="stSidebar"] [class*="st-key-chat_row_"] {background:#fff;border-radius:9px;padding:3px 5px;}\n[data-testid="stSidebar"] [class*="st-key-chat_row_"]:hover {background:#dcd8d0;}\n[data-testid="stSidebar"] [class*="st-key-chat_row_"] [data-testid="stButton"] button {background:transparent!important;border:0!important;color:#191919!important;box-shadow:none!important;justify-content:flex-start;min-height:38px;}\n[data-testid="stSidebar"] [class*="st-key-chat_row_"] [data-testid="stButton"] button p {white-space:nowrap;overflow:hidden;text-overflow:ellipsis;}\n[data-testid="stSidebar"] [class*="st-key-chat_row_"] [data-testid="stPopover"] button {background:transparent!important;border:0!important;color:#191919!important;padding:0!important;min-width:0!important;box-shadow:none!important;}\n[data-testid="stSidebar"] [class*="st-key-chat_row_"] [data-testid="stPopover"] button [data-testid="stIconMaterial"], [data-testid="stSidebar"] [class*="st-key-chat_row_"] [data-testid="stPopover"] button svg {display:none!important;}\n[data-testid="stPopoverBody"]:has([class*="st-key-menu_rename_"]) {background:#fff!important;color:#191919!important;min-width:150px!important;padding:8px!important;border-radius:14px!important;box-shadow:0 8px 22px #0002!important;}\n[data-testid="stPopoverBody"]:has([class*="st-key-menu_rename_"]) [data-testid="stButton"] button {background:transparent!important;color:#191919!important;border:0!important;box-shadow:none!important;justify-content:flex-start;min-height:34px;padding:6px 8px!important;}\n[data-testid="stPopoverBody"]:has([class*="st-key-menu_rename_"]) [data-testid="stButton"] button:hover {background:#eeeae4!important;}\n[data-testid="stPopoverBody"]:has([class*="st-key-menu_rename_"]) [class*="st-key-delete_"] button, [data-testid="stPopoverBody"]:has([class*="st-key-menu_rename_"]) [class*="st-key-delete_"] button * {color:#c43d3d!important;}\n[data-testid="stPopoverBody"]:has([class*="st-key-menu_rename_"]) hr {margin:4px 0!important;}\n</style>\n', unsafe_allow_html=True)

# Keep the New chat button label readable in both appearance modes.
st.markdown("""<style>
[data-testid="stSidebar"] .st-key-new_chat_main button,
[data-testid="stSidebar"] .st-key-new_chat_main button * {
    color: #ffffff !important;
    -webkit-text-fill-color: #ffffff !important;
}
</style>""", unsafe_allow_html=True)

# Keep fitness tool labels visible on hover, press and keyboard focus.
st.markdown("""<style>
.stApp [data-testid="stSidebar"] [class*="st-key-open_tool_"] button:is(:hover,:active,:focus-visible),
.stApp [data-testid="stSidebar"] [class*="st-key-open_tool_"] button:is(:hover,:active,:focus-visible) * {
    color: #ffffff !important;
    -webkit-text-fill-color: #ffffff !important;
}
.stApp [data-testid="stSidebar"] [class*="st-key-open_tool_"] button:is(:hover,:active,:focus-visible) {
    background: #191919 !important;
    border-color: #191919 !important;
}
</style>""", unsafe_allow_html=True)

# Keep Logout readable in every interactive state.
st.markdown("""<style>
.stApp [data-testid="stSidebar"] .st-key-sidebar_logout button:is(:hover,:active,:focus,:focus-visible),
.stApp [data-testid="stSidebar"] .st-key-sidebar_logout button:is(:hover,:active,:focus,:focus-visible) * {
    color:#ffffff!important;
    -webkit-text-fill-color:#ffffff!important;
}
.stApp [data-testid="stSidebar"] .st-key-sidebar_logout button:is(:hover,:active,:focus,:focus-visible) {
    background:#191919!important;
    border-color:#191919!important;
}
</style>""", unsafe_allow_html=True)

# Appearance is session-local and applied after all existing CSS.
if st.session_state.get("appearance", "Light") == "Dark":
    st.markdown("""<style>
:root {--bg:#151515;--sidebar:#202020;--panel:#252525;--panel2:#303030;--border:#414141;--text:#f2f0eb;--muted:#b8b4ad;--accent:#e5e1d9;--accent2:#ccc;--accent-soft:#353535;color-scheme:dark;}
html,body,.stApp,[data-testid="stHeader"],[data-testid="stBottom"],[data-testid="stBottom"]>div {background:#151515!important;color:#f2f0eb!important;}
[data-testid="stSidebar"] {background:#202020!important;}
.stApp :is(p,label,h1,h2,h3,h4,li,small) {color:#f2f0eb!important;}
.stApp :is(.main-description,.suggestion-text,.sidebar-brand-sub,.sidebar-label,.user-email,.thinking-text,.app-footer) {color:#b8b4ad!important;}
.stApp :is(.user-card,.suggestion-card,.mode-badge,.chat-active,[data-testid="stForm"],[data-testid="stChatMessage"],[data-testid="stExpander"],[data-testid="stChatInput"],[data-testid="stMetric"],[data-testid="stDialog"]>div) {background:#252525!important;border-color:#414141!important;color:#f2f0eb!important;}
.stApp :is([data-baseweb="input"],[data-baseweb="base-input"],[data-baseweb="textarea"],[data-baseweb="select"]>div,input,textarea) {background:#292929!important;color:#f2f0eb!important;border-color:#414141!important;}
.stApp :is(input,textarea)::placeholder {color:#aaa!important;opacity:1;}
.stApp :is([data-testid="stButton"],[data-testid="stFormSubmitButton"],[data-testid="stPopover"]) button {background:#303030!important;color:#f2f0eb!important;border-color:#414141!important;}
.stApp :is([data-testid="stButton"],[data-testid="stFormSubmitButton"],[data-testid="stPopover"]) button:hover {background:#454545!important;color:#fff!important;}
.stApp :is([data-testid="stButton"],[data-testid="stFormSubmitButton"],[data-testid="stPopover"]) button * {color:#f2f0eb!important;-webkit-text-fill-color:#f2f0eb!important;}
.stApp [data-testid="stSidebar"] [class*="st-key-chat_row_"] {background:#303030!important;}
.stApp [data-testid="stSidebar"] [class*="st-key-chat_row_"]:hover {background:#414141!important;}
.stApp [data-testid="stSidebar"] [class*="st-key-chat_row_"] button {background:transparent!important;color:#f2f0eb!important;}
.stApp [data-testid="stSidebar"] [class*="st-key-open_tool_"] button:hover {background:#454545!important;border-color:#666!important;color:#fff!important;}
.stApp [data-testid="stSidebar"] [class*="st-key-open_tool_"] button:hover * {color:#fff!important;-webkit-text-fill-color:#fff!important;}
[data-testid="stPopoverBody"], [data-baseweb="menu"], [role="listbox"] {background:#292929!important;color:#f2f0eb!important;}
[data-testid="stPopoverBody"]:has([class*="st-key-menu_rename_"]) {background:#292929!important;color:#f2f0eb!important;}
[data-testid="stPopoverBody"]:has([class*="st-key-menu_rename_"]) button, [data-testid="stPopoverBody"]:has([class*="st-key-menu_rename_"]) button p {color:#f2f0eb!important;}
[data-testid="stPopoverBody"]:has([class*="st-key-menu_rename_"]) button:hover {background:#454545!important;}
[data-testid="stPopoverBody"] [class*="st-key-delete_"] button p {color:#ff8585!important;}
.stApp [data-testid="stChatMessageAvatarUser"] {background:#454545!important;color:#fff!important;}
.stApp .thinking .dot {background:#dedbd5!important;}
.stApp [data-testid="stChatInput"] button {background:#414141!important;color:#fff!important;}

.stApp :is(.ff-brand-name,.main-brand,.auth-heading-title) {color:#f2f0eb!important;}
.stApp [data-testid="stChatInput"] textarea {background:transparent!important;color:#f2f0eb!important;caret-color:#f2f0eb!important;}
.stApp [data-testid="stSidebar"] [class*="st-key-chat_row_"] [data-testid="stButton"] button,.stApp [data-testid="stSidebar"] [class*="st-key-chat_row_"] [data-testid="stPopover"] button {color:#f2f0eb!important;background:transparent!important;}
.stApp [data-testid="stSidebar"] .stButton > button:hover * {color:#fff!important;}
.stApp [data-testid="stSidebar"] .stButton > button:hover {background:#454545!important;color:#fff!important;}
.stApp [data-testid="stSidebarCollapseButton"] svg,.stApp [data-testid="stSidebarCollapsedControl"] svg {color:#f2f0eb!important;}
/* Dark mode: Markdown tables and chat composer contrast. */
.stApp [data-testid="stChatMessage"] [data-testid="stMarkdownContainer"] :is(table,thead,tbody,tr,th,td,span,strong,em,a,code,pre,blockquote) {color:#f2f0eb!important;-webkit-text-fill-color:#f2f0eb!important;}
.stApp [data-testid="stChatMessage"] [data-testid="stMarkdownContainer"] :is(table,thead,tbody,tr,th,td) {background:#252525!important;border-color:#484848!important;}
.stApp [data-testid="stChatMessage"] [data-testid="stMarkdownContainer"] th {background:#353535!important;}
.stApp [data-testid="stChatMessage"] [data-testid="stMarkdownContainer"] :is(pre,code) {background:#303030!important;}
.stApp [data-testid="stChatInput"], .stApp [data-testid="stChatInput"] > div, .stApp [data-testid="stChatInput"] [data-baseweb="textarea"], .stApp [data-testid="stChatInput"] [data-baseweb="base-input"] {background:#292929!important;border-color:#484848!important;color:#f2f0eb!important;}
.stApp [data-testid="stChatInput"] textarea {color:#f2f0eb!important;-webkit-text-fill-color:#f2f0eb!important;}
.stApp [data-testid="stChatInput"] textarea::placeholder {color:#b8b4ad!important;-webkit-text-fill-color:#b8b4ad!important;opacity:1;}
</style>""", unsafe_allow_html=True)

# ==========================================================

# IMPORT PROJECT MODULES

# ==========================================================

from auth import register_user, login_user, get_or_create_google_user, link_google_account

from chat_manager import (

    create_conversation,

    list_conversations,

    get_messages,

    save_message,

    rename_conversation,

    set_pinned,

    delete_conversation,

)

from database import check_connection, get_conversation

# ==========================================================

# RAG WARM-UP

# ==========================================================

@st.cache_resource(show_spinner=False)
def warm_up_rag():
    # One worker per server process; never call Streamlit from the worker.
    def _load():
        try:
            from retrieval import warm_up_retrieval
            warm_up_retrieval()
            from rag import get_chain
            get_chain()
        except Exception:
            logging.getLogger("fitfusion.performance").exception("Background RAG warm-up failed; next request can retry")
    worker = threading.Thread(target=_load, name="fitfusion-warmup", daemon=True)
    worker.start()
    return worker


# Start while the login page is displayed, without waiting for the model.
warm_up_rag()


# ==========================================================

# HELPERS

# ==========================================================

def is_valid_email(email: str) -> bool:

    pattern = (

        r"^[A-Za-z0-9._%+-]+@"

        r"[A-Za-z0-9.-]+\."

        r"[A-Za-z]{2,}$"

    )

    return bool(re.fullmatch(pattern, email.strip()))

def render_html(markup):

    markup = textwrap.dedent(markup).strip()

    st.html(markup)

def scroll_view(target, follow=False):
    import json
    script = r"""<script>
    (() => {
      const w = window.parent, doc = w.document;
      const target = TARGET, follow = FOLLOW;
      if (w.__ffScrollCleanup) w.__ffScrollCleanup();
      let stopped = false, observer, timer, frame;
      const main = () => doc.querySelector('[data-testid="stMain"]') || doc.querySelector('section.main');
      const move = () => {
        if (stopped) return;
        const el = main();
        if (!el) return;
        const anchor = doc.getElementById(target === 'top' ? 'ff-page-top' : target === 'bottom' ? 'ff-chat-end' : target);
        if (follow && target === 'bottom') { el.scrollTop = el.scrollHeight; }
        else if (anchor) anchor.scrollIntoView({block: target === 'bottom' ? 'end' : 'start', behavior:'instant'});
        if (target === 'top') {
          for (let p = el; p; p = p.parentElement) p.scrollTop = 0;
          w.scrollTo(0,0);
        }
      };
      const cleanup = () => {
        stopped = true; observer?.disconnect(); clearTimeout(timer); w.cancelAnimationFrame(frame);
        for (const event of ['wheel','touchstart','pointerdown','keydown']) doc.removeEventListener(event, interrupt, true);
        if (w.__ffScrollCleanup === cleanup) delete w.__ffScrollCleanup;
      };
      const interrupt = e => { if (e.isTrusted) cleanup(); };
      w.__ffScrollCleanup = cleanup;
      for (const event of ['wheel','touchstart','pointerdown','keydown']) doc.addEventListener(event, interrupt, true);
      const schedule = () => { w.cancelAnimationFrame(frame); frame = w.requestAnimationFrame(move); };
      observer = new w.MutationObserver(schedule);
      if (main() && target !== "ff-latest-question") observer.observe(main(), {childList:true,subtree:true,characterData:true});
      schedule(); timer = setTimeout(cleanup, follow ? 120000 : 2500);
    })();
    </script>"""
    components.html(script.replace('TARGET', json.dumps(target)).replace('FOLLOW', json.dumps(follow)), height=0, width=0)


def auth_error(message, *fields):
    st.toast(message, icon="⚠️", duration="long")


def get_initials(name):

    parts = name.split()

    if not parts:

        return "U"

    if len(parts) == 1:

        return parts[0][0].upper()

    return (parts[0][0] + parts[-1][0]).upper()

def get_greeting():

    hour = datetime.now().hour

    if hour < 12:

        return "Good morning"

    if hour < 17:

        return "Good afternoon"

    return "Good evening"

def get_db_ready():

    try:

        check_connection()

        return True

    except Exception as error:

        st.error("MongoDB connection failed.")

        logging.getLogger(__name__).warning("Database unavailable: %s", type(error).__name__)

        st.stop()

THINKING_HTML = (
    '<div class="thinking">'
    '<span class="dot"></span>'
    '<span class="dot"></span>'
    '<span class="dot"></span>'
    '<span class="thinking-text">Thinking...</span>'
    '</div>'
)

# ==========================================================

# DATABASE CHECK

# ==========================================================


# ==========================================================

# AUTHENTICATION STATE

# ==========================================================

if "authenticated_user" not in st.session_state:

    st.session_state.authenticated_user = None

# Google OIDC identity is validated by Streamlit before being exposed here.

google_error = None

if getattr(st.user, "is_logged_in", False) and st.session_state.authenticated_user is None:

    success, message, user = get_or_create_google_user(

        st.user.get("sub"), st.user.get("email"),

        st.user.get("name"), st.user.get("email_verified"),

    )

    if success and user:

        st.session_state.authenticated_user = user

        st.session_state.conversation_id = None

        st.session_state.messages = []

        st.session_state.pending_question = None

        st.session_state.chat_search = ""

    else:

        google_error = message

if st.session_state.authenticated_user is None:

    left_col, right_col = st.columns(

        [1.15, 1],

        gap="large",

    )

    # ------------------------------------------------------

    # LEFT SIDE

    # ------------------------------------------------------

    with left_col:

        render_html(

            """

            <div class="auth-hero">

                <div class="hero-glow"></div>

                <div class="brand-row">

                    <div class="brand-logo"><svg viewBox="0 0 100 100" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="FitFusion FF logo"><rect width="100" height="100" rx="18" fill="#191919"/><path d="M12 10L46 31V77L35 70V53L23 45V34L35 42V37L12 23Z M88 10L54 31V77L65 70V53L77 45V34L65 42V37L88 23Z" fill="#f4f2ed"/><path d="M12 30L21 36V65L50 84L79 65V36L88 30V71L50 96L12 71Z" fill="#d0ccc4"/></svg>

                    </div>

                    <div>

                        <div class="brand-title">

                            FitFusion AI

                        </div>

                        <div class="brand-subtitle">

                            FITNESS INTELLIGENCE

                        </div>

                    </div>

                </div>

                <div class="hero-title">

                    Built for<br>

                    <span>progress.</span>

                </div>

                <div class="hero-description">

                    Your intelligent fitness companion.

                    Build better workouts, improve nutrition

                    and make smarter fitness decisions with

                    AI-powered guidance.

                </div>

                <div class="hero-illustration"><svg viewBox="0 0 600 300" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Fitness intelligence illustration with a kettlebell, orbiting training and nutrition symbols"><defs><linearGradient id="ffbg" x2="1" y2="1"><stop stop-color="#343434"/><stop offset="1" stop-color="#171717"/></linearGradient><linearGradient id="ffmetal" x2="1" y2="1"><stop stop-color="#f0eee9"/><stop offset=".5" stop-color="#a5a19b"/><stop offset="1" stop-color="#535353"/></linearGradient><pattern id="ffgrid" width="24" height="24" patternUnits="userSpaceOnUse"><path d="M24 0H0V24" fill="none" stroke="#c7c3bd" opacity=".09"/></pattern></defs><rect width="600" height="300" rx="22" fill="url(#ffbg)"/><rect width="600" height="300" rx="22" fill="url(#ffgrid)"/><g fill="none" stroke="#c7c3bd" opacity=".23"><ellipse cx="340" cy="150" rx="208" ry="102" transform="rotate(-18 340 150)"/><circle cx="340" cy="150" r="118" stroke-dasharray="3 8"/><circle cx="340" cy="150" r="96"/></g><ellipse cx="340" cy="259" rx="105" ry="13" fill="#090909" opacity=".7"/><path d="M295 115V83Q295 44 340 44Q385 44 385 83V115" fill="none" stroke="#494949" stroke-width="24"/><path d="M295 115V83Q295 44 340 44Q385 44 385 83V115" fill="none" stroke="url(#ffmetal)" stroke-width="16"/><path d="M300 107Q340 91 380 107Q423 139 423 191Q423 245 340 245Q257 245 257 191Q257 139 300 107Z" fill="url(#ffmetal)" stroke="#d0ccc4" stroke-width="2"/><path d="M281 170Q291 132 315 124" fill="none" stroke="#ffffff" stroke-width="5" stroke-linecap="round" opacity=".7"/><path d="M300 180h20l9-20 15 38 12-18h24" fill="none" stroke="#292929" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/><g font-family="Arial,sans-serif" font-size="11" font-weight="bold" fill="#dedbd5"><rect x="20" y="32" width="144" height="62" rx="13" fill="#252525" stroke="#555555"/><path d="M34 68h12l7-16 9 23 8-7h10" fill="none" stroke="#d0ccc4" stroke-width="2"/><text x="89" y="57">SMART</text><text x="89" y="73">TRAINING</text><rect x="440" y="204" width="140" height="62" rx="13" fill="#252525" stroke="#555555"/><path d="M454 244Q449 218 480 218Q480 244 454 244M454 244l20-20" fill="none" stroke="#d0ccc4" stroke-width="2"/><text x="490" y="230">BALANCED</text><text x="490" y="245">NUTRITION</text><text x="24" y="275" letter-spacing="2">FITNESS × INTELLIGENCE</text></g><g fill="#d0ccc4"><circle cx="190" cy="102" r="4"/><circle cx="475" cy="82" r="5"/><circle cx="210" cy="230" r="3"/></g></svg>

                </div>

                <div class="hero-features">

                    <div class="hero-feature">

                        <span>✦</span> AI Workout Planner

                    </div>

                    <div class="hero-feature">

                        <span>✦</span> Indian Nutrition

                    </div>

                    <div class="hero-feature">

                        <span>✦</span> Smart Fitness Coach

                    </div>

                </div>

            </div>

            """

        )

    # ------------------------------------------------------

    # RIGHT SIDE

    # ------------------------------------------------------

    with right_col:

        render_html(

            """

            <div class="auth-panel-heading">

                <div class="auth-heading-title">

                    Welcome back.

                </div>

                <div class="auth-heading-description">

                    Your next milestone starts here.

                </div>

            </div>

            """

        )

        if google_error:

            st.error(google_error)

            if google_error.startswith("An account already exists with this email."):
                st.info("Verify your existing FitFusion password once. Future Google logins will work directly.")
                with st.form("google_link_form", clear_on_submit=True):
                    st.write(str(st.user.get("email", "")))
                    link_password = st.text_input("Existing account password", type="password")
                    if st.form_submit_button("Verify and link Google", type="primary", use_container_width=True):
                        success, message, user = link_google_account(
                            st.user.get("sub"), st.user.get("email"),
                            st.user.get("email_verified"), link_password,
                        )
                        if success and user:
                            st.session_state.authenticated_user = user
                            st.session_state.conversation_id = None
                            st.session_state.messages = []
                            st.session_state.pending_question = None
                            st.session_state.chat_search = ""
                            st.rerun()
                        else:
                            st.error(message)

            if st.button("Sign out of Google", key="google_retry"):

                st.logout()

        if not google_error and st.button("Continue with Google", key="google_login", use_container_width=True):

            try:

                st.login("google")

            except Exception:

                st.error("Google login could not start. Check .streamlit/secrets.toml and your OAuth configuration.")

        render_html('<div class="ff-auth-divider">or continue with email</div>')

        login_tab, register_tab = st.tabs(

            ["Sign in", "Create account"]

        )

        # ==================================================

        # LOGIN

        # ==================================================

        with login_tab:

            with st.form("login_form"):

                email = st.text_input(

                    "Email address",

                    placeholder="name@example.com", key="login_email",

                )

                password = st.text_input(

                    "Password",

                    type="password",

                    placeholder="Enter your password", key="login_password",

                )

                login_submit = st.form_submit_button(

                    "Sign in",

                    use_container_width=True,

                    type="primary",

                )

                if login_submit:

                    email = email.strip().lower()

                    if google_error:
                        st.error("Please sign out of Google above before signing in with email.")
                    elif not email or not password:

                        auth_error("Enter your email and password.", *(["login_email"] if not email else []) , *(["login_password"] if not password else []))

                    elif not is_valid_email(email):

                        auth_error("Please enter a valid email address.", "login_email")

                    else:

                        result = login_user(email, password)

                        # Adapt to the existing auth return format

                        if len(result) == 3:

                            success, message, user = result

                        else:

                            success, message = result

                            user = None

                        if success and user:

                            st.session_state.authenticated_user = user

                            st.session_state.conversation_id = None

                            st.session_state.messages = []

                            st.session_state.pending_question = None

                            st.session_state.chat_search = ""

                            st.rerun()

                        elif success and not user:

                            st.error(

                                "Login succeeded but user data "

                                "was not returned."

                            )

                        else:

                            auth_error(message, *(["login_email", "login_password"] if "Invalid email or password" in message else []))

        # ==================================================

        # REGISTER

        # ==================================================

        with register_tab:

            with st.form("register_form"):

                name = st.text_input(

                    "Full name",

                    placeholder="Your name", key="register_name",

                )

                new_email = st.text_input(

                    "Email address",

                    placeholder="name@example.com", key="register_email",

                )

                new_password = st.text_input(

                    "Password",

                    type="password",

                    placeholder="Create a password", key="register_password",

                )

                confirm_password = st.text_input(

                    "Confirm password",

                    type="password",

                    placeholder="Confirm your password", key="register_confirm",

                )

                register_submit = st.form_submit_button(

                    "Create account",

                    use_container_width=True,

                    type="primary",

                )

                if register_submit:

                    name = name.strip()

                    new_email = new_email.strip().lower()

                    if google_error:
                        st.error("Please sign out of Google before creating another account.")
                    elif not name or not new_email or not new_password or not confirm_password:

                        auth_error("Fill in all fields.", *[key for key, value in [("register_name", name), ("register_email", new_email), ("register_password", new_password), ("register_confirm", confirm_password)] if not value])

                    elif not is_valid_email(new_email):

                        auth_error("Please enter a valid email address.", "register_email")

                    elif len(new_password) < 8 or len(new_password) > 128:
                        auth_error("Password must contain 8–128 characters.", "register_password")
                    elif new_password != confirm_password:

                        auth_error("Passwords do not match.", "register_confirm")

                    else:

                        result = register_user(

                            name,

                            new_email,

                            new_password,

                        )

                        if isinstance(result, tuple):

                            if len(result) == 2:

                                success, message = result

                            else:

                                success, message = result[:2]

                        else:

                            success = bool(result)

                            message = "Account created."

                        if success:

                            st.success(

                                "Account created. Please sign in."

                            )

                        else:

                            auth_error(message, *(["register_email"] if "email" in message.lower() else ["register_password"] if "password" in message.lower() else ["register_name"] if "name" in message.lower() else []))

    st.stop()

# ==========================================================

# USER

# ==========================================================

get_db_ready()

current_user = st.session_state.authenticated_user

user_id = str(current_user["_id"])

user_name = current_user.get("name", "User")

user_email = current_user.get("email", "")

defaults = {

    "conversation_id": None,

    "messages": [],

    "pending_question": None,

    "chat_search": "",
    "scroll_request": "top",

}

for key, value in defaults.items():

    if key not in st.session_state:

        st.session_state[key] = value

# ==========================================================

# CHAT HELPERS

# ==========================================================

def load_chat(conversation_id):
    st.session_state.scroll_request = "latest-question"

    st.session_state.active_fitness_tool = None

    rows = get_messages(

        user_id,

        conversation_id,

    )

    st.session_state.conversation_id = conversation_id

    st.session_state.messages = [

        {

            "role": row["role"],

            "content": row["content"],

            "sources": row.get("sources", []),

        }

        for row in rows

    ]

def start_new_chat():
    st.session_state.scroll_request = "top"

    st.session_state.active_fitness_tool = None

    st.session_state.conversation_id = None

    st.session_state.messages = []

    st.session_state.pending_question = None

def ask_question(prompt):

    st.session_state.active_fitness_tool = None

    st.session_state.pending_question = prompt

    st.rerun()

def sign_out():

    st.session_state.clear()

    if getattr(st.user, "is_logged_in", False):

        st.logout()

    st.rerun()

# ==========================================================

# SUGGESTIONS

# ==========================================================

SUGGESTIONS = [

    (

        "🏋️",

        "Workout planning",

        "Build a structured weekly workout plan.",

        "Create a personalized weekly workout plan.",

    ),

    (

        "🥗",

        "Indian nutrition",

        "Plan balanced Indian meals.",

        "Suggest a balanced Indian diet for fitness.",

    ),

    (

        "🍗",

        "Protein & macros",

        "Explore affordable high-protein foods.",

        "Suggest affordable high-protein Indian foods.",

    ),

    (

        "😴",

        "Recovery & sleep",

        "Improve recovery, sleep and performance.",

        "How can I improve muscle recovery?",

    ),

]

# ==========================================================

# SIDEBAR

# ==========================================================

def open_tool(tool):
    st.session_state.active_fitness_tool = tool
    st.session_state.scroll_request = "top"

active_id = st.session_state.conversation_id

active_conv = None

with st.sidebar:

    render_html(

        """

        <div class="sidebar-brand">

            <div class="sidebar-logo"><svg viewBox="0 0 100 100" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="FitFusion FF logo"><rect width="100" height="100" rx="18" fill="#191919"/><path d="M12 10L46 31V77L35 70V53L23 45V34L35 42V37L12 23Z M88 10L54 31V77L65 70V53L77 45V34L65 42V37L88 23Z" fill="#f4f2ed"/><path d="M12 30L21 36V65L50 84L79 65V36L88 30V71L50 96L12 71Z" fill="#d0ccc4"/></svg></div>

            <div>

                <div class="sidebar-brand-title">

                    FitFusion AI

                </div>

                <div class="sidebar-brand-sub">

                    FITNESS INTELLIGENCE

                </div>

            </div>

        </div>

        """

    )

    render_html(

        f"""

        <div class="user-card">

            <div class="user-avatar">

                {escape(str(get_initials(user_name)))}

            </div>

            <div class="user-details">

                <div class="user-name">

                    {escape(str(user_name))}

                </div>

                <div class="user-email">

                    {escape(str(user_email))}

                </div>

            </div>

        </div>

        """

    )

    if st.button(

        "↪ Logout",
        key="sidebar_logout",

        use_container_width=True,

    ):

        sign_out()

    st.button(

        "＋ New chat",
        key="new_chat_main",

        use_container_width=True,

        type="primary", on_click=start_new_chat,

    )

    # SEARCH

    st.markdown(

        '<div class="sidebar-label">Search chats</div>',

        unsafe_allow_html=True,

    )

    search_text = st.text_input(

        "Search",

        value=st.session_state.chat_search,

        placeholder="Search conversations...",

        label_visibility="collapsed",

        key="chat_search_input",

    )

    st.session_state.chat_search = search_text

    # HISTORY

    cached = st.session_state.get("history_cache")
    if not cached or cached[0] != user_id or time.monotonic() - cached[1] > 300:
        cached = (user_id, time.monotonic(), list_conversations(user_id))
        st.session_state.history_cache = cached
    all_conversations = cached[2]
    conversations = [c for c in all_conversations if search_text.strip().casefold() in str(c.get("title", "")).casefold()]

    active_conv = next(

        (

            c for c in all_conversations

            if c["conversation_id"] == active_id

        ),

        None,

    )

    if active_id and active_conv is None:

        try:

            active_conv = get_conversation(

                user_id,

                active_id,

            )

        except Exception:

            active_conv = None

    pinned_chats = [

        c for c in conversations

        if c.get("is_pinned")

    ]

    recent_chats = [

        c for c in conversations

        if not c.get("is_pinned")

    ]

    @st.dialog("Rename chat")

    def rename_chat_dialog(cid, title):

        new_title = st.text_input("Chat name", value=title, key=f"rename_{cid}")

        if st.button("Save name", key=f"save_rename_{cid}", type="primary"):

            if new_title.strip() and rename_conversation(user_id, cid, new_title.strip()):
                st.session_state.pop("history_cache", None)

                st.rerun()

            else:

                st.warning("Unable to save title. Enter a valid name.")

    @st.dialog("Delete chat?")

    def delete_chat_dialog(cid, title):

        st.write(f"Delete ‘{title}’? This cannot be undone.")

        cancel, confirm = st.columns(2)

        if cancel.button("Cancel", key=f"cancel_delete_{cid}"):

            st.rerun()

        if confirm.button("Delete chat", key=f"confirm_delete_{cid}", type="primary"):

            delete_conversation(user_id, cid)
            st.session_state.pop("history_cache", None)

            if cid == st.session_state.conversation_id:

                start_new_chat()

            st.rerun()

    def render_chat_row(item):

        cid = item["conversation_id"]

        title = str(item.get("title") or "New conversation")

        pinned = bool(item.get("is_pinned"))

        with st.container(key=f"chat_row_{cid}"):

            left, right = st.columns([7, 1], gap="small", vertical_alignment="center")

            with left:

                if st.button(f"{'📌' if pinned else '💬'} {title}",

                             key=f"open_chat_{cid}", use_container_width=True,

                             type="primary" if cid == active_id else "secondary"):

                    load_chat(cid)

                    st.rerun()

            with right:

                with st.popover("⋯", help="Manage conversation", use_container_width=True):

                    if st.button("Rename chat", icon=":material/edit:", key=f"menu_rename_{cid}", use_container_width=True):

                        rename_chat_dialog(cid, title)

                    if st.button("Unpin chat" if pinned else "Pin chat", icon=":material/push_pin:", key=f"pin_{cid}", use_container_width=True):

                        set_pinned(user_id, cid, not pinned)
                        st.session_state.pop("history_cache", None)

                        st.rerun()

                    st.divider()

                    if st.button("Delete chat", icon=":material/delete:", key=f"delete_{cid}", use_container_width=True):

                        delete_chat_dialog(cid, title)

    st.markdown('<div class="sidebar-label">📌 Pinned</div>', unsafe_allow_html=True)

    if pinned_chats:

        for item in pinned_chats:

            render_chat_row(item)

    else:

        st.caption("No pinned chats.")

    st.markdown('<div class="sidebar-label">Recent chats</div>', unsafe_allow_html=True)

    if recent_chats:
        for item in recent_chats[:3]:
            render_chat_row(item)

        if len(recent_chats) > 3:
            if st.toggle(f"More chats ({len(recent_chats) - 3})", key="show_more_chats"):
                for item in recent_chats[3:]:
                    render_chat_row(item)
    else:
        st.caption("No recent chats.")

    # FITNESS TOOLS

    st.divider()

    st.markdown('<div class="sidebar-label">Fitness tools</div>', unsafe_allow_html=True)

    for tool in TOOLS:

        st.button(tool, key='open_tool_' + tool, use_container_width=True, on_click=open_tool, args=(tool,))


    st.divider()

    st.markdown('<div class="sidebar-label">APPEARANCE</div>', unsafe_allow_html=True)
    st.radio("Appearance", ["Light", "Dark"], horizontal=True, key="appearance", label_visibility="collapsed")
    st.divider()

    messages = st.session_state.messages
    export_text = "FitFusion AI — Conversation\n\n" + "\n\n".join(
        ("You" if m["role"] == "user" else "FitFusion AI") + ":\n" + str(m["content"])
        + ("\nSources: " + "; ".join(map(str, m.get("sources") or [])) if m.get("sources") else "")
        for m in messages
    )
    st.download_button("Export Chat", data=export_text, file_name="FitFusion-chat.txt",
                       mime="text/plain", disabled=not messages, on_click="ignore", use_container_width=True)

    st.caption(

        "Python · LangChain · FAISS · MongoDB"

    )

# ==========================================================

# HEADER

# ==========================================================

st.html('<div id="ff-page-top"></div>')

# GitHub source link, visible on authenticated pages.
render_html("""
<a class="ff-github-link" href="https://github.com/sugansinghks/FitFusion-AI/blob/main/app.py"
   target="_blank" rel="noopener noreferrer" title="View app.py on GitHub">
    <span class="ff-github-icon" aria-hidden="true"></span><span>GitHub</span>
</a>
""")

chat_title = (

    active_conv.get("title", "New conversation")

    if active_conv

    else "New conversation"

)

render_html(

    f"""

    <div class="main-header">

        <div class="main-brand"><span class="header-logo"><svg viewBox="0 0 100 100" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="FitFusion FF logo"><rect width="100" height="100" rx="18" fill="#191919"/><path d="M12 10L46 31V77L35 70V53L23 45V34L35 42V37L12 23Z M88 10L54 31V77L65 70V53L77 45V34L65 42V37L88 23Z" fill="#f4f2ed"/><path d="M12 30L21 36V65L50 84L79 65V36L88 30V71L50 96L12 71Z" fill="#d0ccc4"/></svg></span>

            FitFusion AI

        </div>

        <div class="main-description">

            Your intelligent fitness and Indian nutrition companion.

        </div>

    </div>

    <div class="chat-header">

        <div class="chat-header-title">

            💬 {escape(str(chat_title))}

        </div>

        <div class="mode-badge">

            AI fitness assistant

        </div>

    </div>

    """

)

# ==========================================================

# INPUT

# ==========================================================

active_tool = st.session_state.get("active_fitness_tool")

if active_tool in TOOLS:

    if st.button("← Back to chat", key="close_fitness_tool"):

        st.session_state.active_fitness_tool = None

        st.rerun()

    if st.session_state.pop("scroll_request", None):
        scroll_view("top")
    render_tool(active_tool, ask_question, scroll_view)

    st.stop()

question = st.chat_input(

    "Ask anything about fitness and nutrition...",
    max_chars=2000,

)

if st.session_state.pending_question:

    question = st.session_state.pending_question

    st.session_state.pending_question = None

# ==========================================================

# EMPTY HOME

# ==========================================================

requested_scroll = st.session_state.pop("scroll_request", None) if not question else None

if not st.session_state.messages and not question:

    render_html(

        f"""

        <div class="welcome-section"><div class="welcome-art"><svg viewBox="0 0 600 300" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Fitness intelligence illustration with a kettlebell, orbiting training and nutrition symbols"><defs><linearGradient id="ffbg2" x2="1" y2="1"><stop stop-color="#343434"/><stop offset="1" stop-color="#171717"/></linearGradient><linearGradient id="ffmetal2" x2="1" y2="1"><stop stop-color="#f0eee9"/><stop offset=".5" stop-color="#a5a19b"/><stop offset="1" stop-color="#535353"/></linearGradient><pattern id="ffgrid2" width="24" height="24" patternUnits="userSpaceOnUse"><path d="M24 0H0V24" fill="none" stroke="#c7c3bd" opacity=".09"/></pattern></defs><rect width="600" height="300" rx="22" fill="url(#ffbg2)"/><rect width="600" height="300" rx="22" fill="url(#ffgrid2)"/><g fill="none" stroke="#c7c3bd" opacity=".23"><ellipse cx="340" cy="150" rx="208" ry="102" transform="rotate(-18 340 150)"/><circle cx="340" cy="150" r="118" stroke-dasharray="3 8"/><circle cx="340" cy="150" r="96"/></g><ellipse cx="340" cy="259" rx="105" ry="13" fill="#090909" opacity=".7"/><path d="M295 115V83Q295 44 340 44Q385 44 385 83V115" fill="none" stroke="#494949" stroke-width="24"/><path d="M295 115V83Q295 44 340 44Q385 44 385 83V115" fill="none" stroke="url(#ffmetal2)" stroke-width="16"/><path d="M300 107Q340 91 380 107Q423 139 423 191Q423 245 340 245Q257 245 257 191Q257 139 300 107Z" fill="url(#ffmetal2)" stroke="#d0ccc4" stroke-width="2"/><path d="M281 170Q291 132 315 124" fill="none" stroke="#ffffff" stroke-width="5" stroke-linecap="round" opacity=".7"/><path d="M300 180h20l9-20 15 38 12-18h24" fill="none" stroke="#292929" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/><g font-family="Arial,sans-serif" font-size="11" font-weight="bold" fill="#dedbd5"><rect x="20" y="32" width="144" height="62" rx="13" fill="#252525" stroke="#555555"/><path d="M34 68h12l7-16 9 23 8-7h10" fill="none" stroke="#d0ccc4" stroke-width="2"/><text x="89" y="57">SMART</text><text x="89" y="73">TRAINING</text><rect x="440" y="204" width="140" height="62" rx="13" fill="#252525" stroke="#555555"/><path d="M454 244Q449 218 480 218Q480 244 454 244M454 244l20-20" fill="none" stroke="#d0ccc4" stroke-width="2"/><text x="490" y="230">BALANCED</text><text x="490" y="245">NUTRITION</text><text x="24" y="275" letter-spacing="2">FITNESS × INTELLIGENCE</text></g><g fill="#d0ccc4"><circle cx="190" cy="102" r="4"/><circle cx="475" cy="82" r="5"/><circle cx="210" cy="230" r="3"/></g></svg></div>

            <div class="welcome-badge">

                <span class="welcome-dot"></span>

                AI Fitness Assistant

            </div>

            <div class="welcome-title">

                {get_greeting()}, {escape((user_name.split() or ["User"])[0])} 👋

                <br>

                <span>

                    What are we working on today?

                </span>

            </div>

            <div class="welcome-description">

                Explore training, nutrition and recovery.

                Choose a topic below or ask your own question.

            </div>

        </div>

        <div class="section-divider"></div>

        <div class="suggestion-heading">

            Suggested topics

        </div>

        <div class="suggestion-description">

            Start exploring your fitness journey.

        </div>

        """

    )

    col1, col2 = st.columns(2)

    for i, (

        emoji,

        title,

        description,

        prompt,

    ) in enumerate(SUGGESTIONS):

        col = col1 if i % 2 == 0 else col2

        with col:

            render_html(

                f"""

                <div class="suggestion-card" data-topic="{i}">

                    <div class="suggestion-icon">

                        {emoji}

                    </div>

                    <div>

                        <div class="suggestion-title">

                            {title}

                        </div>

                        <div class="suggestion-text">

                            {description}

                        </div>

                    </div>

                </div>

                """

            )

            if st.button(

                f"Explore {title}",

                key=f"suggestion_{i}",

                use_container_width=True,

            ):

                ask_question(prompt)

            st.write("")

else:

    chip_cols = st.columns(4)

    for col, (

        emoji,

        title,

        description,

        prompt,

    ) in zip(chip_cols, SUGGESTIONS):

        with col:

            if st.button(

                f"{emoji} {title}",

                key=f"chip_{title}",

                use_container_width=True,

            ):

                ask_question(prompt)

# ==========================================================

# DISPLAY CHAT HISTORY

# ==========================================================

last_user_index = max((i for i, m in enumerate(st.session_state.messages) if m["role"] == "user"), default=-1)
for i, message in enumerate(st.session_state.messages):
    if i == last_user_index and not question:
        st.html('<div id="ff-latest-question" style="scroll-margin-top:70px"></div>')
    with st.chat_message(message["role"]):

        st.markdown(message["content"])

        if message["role"] == "assistant":

            if message.get("elapsed"):

                st.caption(

                    f"⚡ {message['elapsed']:.1f}s"

                )

# ==========================================================

# FOLLOW-UP SUGGESTIONS

# ==========================================================

if (

    st.session_state.messages

    and st.session_state.messages[-1]["role"] == "assistant"

    and not question

):

    last_question = next(

        (

            m["content"]

            for m in reversed(st.session_state.messages)

            if m["role"] == "user"

        ),

        "",

    )

    followups = [

        (

            "🧒 Explain simply",

            f"Explain this simply: {last_question}",

        ),

        (

            "📌 Give an example",

            f"Give an example of: {last_question}",

        ),

        (

            "📅 Make a plan",

            f"Turn this into a plan: {last_question}",

        ),

    ]

    st.markdown(

        '<div class="followup-label">Continue exploring</div>',

        unsafe_allow_html=True,

    )

    cols = st.columns(3)

    for col, (label, prompt) in zip(cols, followups):

        with col:

            if st.button(

                label,

                key=f"followup_{len(st.session_state.messages)}_{label}",

                use_container_width=True,

            ):

                ask_question(prompt)

# ==========================================================

# PROCESS QUESTION

# ==========================================================

@st.cache_resource(show_spinner=False)
def request_limits():
    return threading.Lock(), OrderedDict()


def allow_question(account_id):
    lock, buckets = request_limits()
    now = time.monotonic()
    with lock:
        # Expire idle accounts; never evict active buckets to bypass limits.
        for key in list(buckets):
            if now - buckets[key][-1] >= 60:
                del buckets[key]
        if account_id not in buckets and len(buckets) >= 10000:
            return False
        bucket = buckets.setdefault(account_id, deque())
        while bucket and now - bucket[0] >= 60:
            bucket.popleft()
        if len(bucket) >= 8:
            return False
        bucket.append(now)
        return True


if question:
    question = str(question).strip()
    if not question or len(question) > 2000:
        st.warning("Enter a question of 1–2000 characters.")
        st.stop()
    if not allow_question(user_id):
        st.warning("Too many requests. Please wait a minute and try again.")
        st.stop()

    try:

        if not st.session_state.conversation_id:

            st.session_state.conversation_id = (

                create_conversation(user_id)

            )

        conversation_id = st.session_state.conversation_id

        if not conversation_id:

            st.error("Could not create conversation.")

            st.stop()

        save_message(

            user_id,

            conversation_id,

            "user",

            question,

        )

    except Exception as error:

        st.error(

            "Could not save message. Please try again."

        )

        st.stop()

    st.session_state.messages.append(

        {

            "role": "user",

            "content": question,

            "sources": [],

        }

    )

    st.session_state.pop("scroll_request", None)
    st.html('<div id="ff-latest-question" style="scroll-margin-top:70px"></div>')
    with st.chat_message("user"):
        st.markdown(question)
    scroll_view("ff-latest-question")

    elapsed = None

    sources = []

    with st.chat_message("assistant"):

        thinking_slot = st.empty()

        thinking_slot.markdown(

            THINKING_HTML,

            unsafe_allow_html=True,

        )

        started = time.perf_counter()

        try:


            from rag import stream_answer
            prepared_at = time.perf_counter()

            token_stream, sources = stream_answer(

                question,

                history=st.session_state.messages[:-1],

            )

            logging.getLogger("fitfusion.performance").warning("RAG import %.2fs; preparation %.2fs", prepared_at - started, time.perf_counter() - prepared_at)

            def live_tokens():

                first = True
                buffer = []
                last_flush = time.perf_counter()

                for piece in token_stream:

                    if first:

                        thinking_slot.empty()
                        logging.getLogger("fitfusion.performance").warning("First answer token %.2fs", time.perf_counter() - started)

                        first = False

                    buffer.append(piece)
                    now = time.perf_counter()
                    if now - last_flush >= 0.06:
                        yield "".join(buffer)
                        buffer.clear()
                        last_flush = now
                if buffer:
                    yield "".join(buffer)

            answer = st.write_stream(

                live_tokens()

            )

            if not isinstance(answer, str) or not answer.strip():
                raise RuntimeError("Empty model response")
            elapsed = time.perf_counter() - started
            logging.getLogger("fitfusion.performance").warning("Complete answer %.2fs", elapsed)

        except Exception as error:

            thinking_slot.empty()

            answer = (

                "I couldn't generate an answer. "

                "Please try again in a moment."

            )

            sources = []

            logging.getLogger(__name__).warning("Answer failed: %s", type(error).__name__)

            st.markdown(answer)

        if elapsed:

            st.caption(

                f"⚡ Answered in {elapsed:.1f}s"

            )

    st.session_state.messages.append(

        {

            "role": "assistant",

            "content": answer,

            "sources": sources,

            "elapsed": elapsed,

        }

    )

    # SAVE ASSISTANT RESPONSE

    try:

        save_message(

            user_id,

            conversation_id,

            "assistant",

            answer,

            sources,

        )

    except Exception as error:

        st.error(

            "Could not save answer. Please try again."

        )

    st.session_state.pop("history_cache", None)
    st.session_state.pop("scroll_request", None)
    st.rerun()

# ==========================================================

# FOOTER

# ==========================================================

render_html(

    """

    <div class="app-footer">

        © 2026 <b>FitFusion AI</b> ·

        Fitness intelligence powered by AI

    </div>

    """

)
if requested_scroll:
    st.html('<div id="ff-chat-end"></div>')
    scroll_view("ff-latest-question" if requested_scroll == "latest-question" else requested_scroll)
