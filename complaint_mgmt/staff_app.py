"""
staff_app.py — Streamlit staff dashboard (redesigned).
Clean, professional, easy to use on laptop or tablet.
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

import streamlit as st
import pandas as pd

import database as db
import sentiment as snt
from auth import authenticate

# ── Page config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Staff Dashboard",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── CSS ───────────────────────────────────────────────────────────────────────
st.markdown("""
<style>
/* ── Background ── */
[data-testid="stAppViewContainer"] {
    background: #0d1117;
}
[data-testid="stSidebar"] {
    background: #0f172a !important;
    border-right: 1px solid #1e293b;
}
[data-testid="stHeader"] { background: transparent; }
.block-container { padding: 1.5rem 2rem 2rem; }

/* ── Sidebar user pill ── */
.user-pill {
    background: linear-gradient(135deg, #1e293b, #0f172a);
    border: 1px solid #334155;
    border-radius: 12px;
    padding: 0.9rem 1rem;
    margin-bottom: 1rem;
}
.user-pill .uname { font-weight: 800; color: #e2e8f0; font-size: 1rem; }
.user-pill .urole {
    display: inline-block;
    background: rgba(99,102,241,0.18);
    color: #a5b4fc;
    border-radius: 6px;
    padding: 1px 10px;
    font-size: 0.75rem;
    font-weight: 600;
    margin-top: 4px;
}

/* ── Sidebar inputs ── */
[data-testid="stSidebar"] [data-testid="stSelectbox"] > div > div {
    background: #1e293b !important;
    border: 1px solid #334155 !important;
    border-radius: 8px !important;
    color: #e2e8f0 !important;
}
[data-testid="stSidebar"] label { color: #94a3b8 !important; }

/* ── Logout button ── */
[data-testid="stSidebar"] [data-testid="stButton"] > button {
    background: rgba(239,68,68,0.12) !important;
    border: 1px solid rgba(239,68,68,0.3) !important;
    color: #f87171 !important;
    border-radius: 8px !important;
    font-weight: 600 !important;
    width: 100%;
}
[data-testid="stSidebar"] [data-testid="stButton"] > button:hover {
    background: rgba(239,68,68,0.22) !important;
}

/* ── Page header ── */
.dash-header {
    background: linear-gradient(135deg, #1e1b4b, #0f172a);
    border: 1px solid rgba(99,102,241,0.2);
    border-radius: 14px;
    padding: 1.2rem 1.6rem;
    margin-bottom: 1.6rem;
    display: flex;
    align-items: center;
    gap: 1rem;
}
.dash-header h2 { margin:0; color:#e2e8f0; font-size:1.4rem; font-weight:800; }
.dash-header p  { margin:0; color:#64748b; font-size:0.85rem; }

/* ── KPI cards ── */
.kpi-row { display:flex; gap:12px; margin-bottom:1.6rem; flex-wrap:wrap; }
.kpi-card {
    flex: 1;
    min-width: 100px;
    background: #0f172a;
    border: 1px solid #1e293b;
    border-radius: 14px;
    padding: 1rem;
    text-align: center;
    position: relative;
    overflow: hidden;
    transition: transform 0.15s;
}
.kpi-card:hover { transform: translateY(-2px); }
.kpi-card::before {
    content: '';
    position: absolute;
    top: 0; left: 0; right: 0;
    height: 3px;
    background: var(--accent);
    border-radius: 14px 14px 0 0;
}
.kpi-num   { font-size: 2rem; font-weight: 900; color: var(--accent); line-height: 1; }
.kpi-label { font-size: 0.72rem; color: #64748b; text-transform: uppercase;
             letter-spacing: 1px; margin-top: 5px; }

/* ── Status summary bar ── */
.status-bar {
    background: #0f172a;
    border: 1px solid #1e293b;
    border-radius: 12px;
    padding: 0.8rem 1.2rem;
    display: flex;
    gap: 1.4rem;
    margin-bottom: 1.4rem;
    flex-wrap: wrap;
}
.sbar-item { text-align: center; }
.sbar-num  { font-weight: 800; font-size: 1.3rem; }
.sbar-lbl  { font-size: 0.72rem; color: #64748b; }

/* ── Table ── */
[data-testid="stDataFrame"] {
    border-radius: 12px;
    overflow: hidden;
    border: 1px solid #1e293b;
}

/* ── Section heading ── */
.section-heading {
    color: #94a3b8;
    font-size: 0.75rem;
    text-transform: uppercase;
    letter-spacing: 1.5px;
    font-weight: 700;
    margin: 1.4rem 0 0.6rem;
}

/* ── Detail card ── */
.detail-card {
    background: #0f172a;
    border: 1px solid #1e293b;
    border-radius: 14px;
    padding: 1.4rem 1.6rem;
    margin: 0.6rem 0 1rem;
}
.detail-row { display: flex; gap: 2rem; margin-bottom: 0.4rem; flex-wrap: wrap; }
.detail-label { color: #64748b; font-size: 0.78rem; text-transform: uppercase;
                letter-spacing: 1px; margin-bottom: 2px; }
.detail-value { color: #e2e8f0; font-weight: 600; }

/* ── Urgency badges ── */
.urg-badge {
    display: inline-block;
    padding: 3px 12px;
    border-radius: 20px;
    font-weight: 700;
    font-size: 0.8rem;
}
.urg-high   { background:#450a0a; color:#f87171; }
.urg-medium { background:#422006; color:#fbbf24; }
.urg-low    { background:#052e16; color:#34d399; }
.urg-unknown{ background:#1e293b; color:#94a3b8; }

/* ── Category badge ── */
.cat-badge {
    display: inline-block;
    padding: 3px 12px;
    border-radius: 20px;
    background: rgba(99,102,241,0.15);
    color: #a5b4fc;
    font-weight: 700;
    font-size: 0.82rem;
    border: 1px solid rgba(99,102,241,0.25);
}

/* ── Status pill ── */
.pill { display:inline-block; padding:3px 12px; border-radius:20px;
        font-weight:700; font-size:0.82rem; }
.pill-pending    { background:#451a03; color:#fbbf24; }
.pill-progress   { background:#0c1a2e; color:#60a5fa; }
.pill-resolved   { background:#052e16; color:#34d399; }
.pill-rejected   { background:#450a0a; color:#f87171; }
.pill-needinfo   { background:#2e1065; color:#c084fc; }

/* ── Complaint text box ── */
.complaint-text {
    background: #0d1117;
    border: 1px solid #1e293b;
    border-radius: 10px;
    padding: 1rem 1.2rem;
    color: #cbd5e1;
    font-size: 0.95rem;
    white-space: pre-wrap;
    line-height: 1.6;
    margin: 0.4rem 0 1rem;
}

/* ── Action form ── */
.action-card {
    background: rgba(99,102,241,0.05);
    border: 1px solid rgba(99,102,241,0.2);
    border-radius: 14px;
    padding: 1.2rem 1.4rem;
}
[data-testid="stFormSubmitButton"] > button {
    background: linear-gradient(135deg, #6366f1, #8b5cf6) !important;
    color: #fff !important;
    border: none !important;
    border-radius: 10px !important;
    font-weight: 700 !important;
    padding: 0.6rem 1.2rem !important;
}
[data-testid="stFormSubmitButton"] > button:hover { opacity: 0.88; }

/* ── Selectbox ── */
[data-testid="stSelectbox"] > div > div {
    background: #1e293b !important;
    border: 1px solid #334155 !important;
    border-radius: 8px !important;
    color: #e2e8f0 !important;
}

/* ── Textarea in form ── */
[data-testid="stTextArea"] textarea {
    background: #0f172a !important;
    border: 1px solid #334155 !important;
    border-radius: 8px !important;
    color: #e2e8f0 !important;
}

/* ── Login page ── */
.login-wrap {
    max-width: 420px;
    margin: 6vh auto 0;
    background: #0f172a;
    border: 1px solid #1e293b;
    border-radius: 20px;
    padding: 2.4rem 2rem;
    box-shadow: 0 20px 60px rgba(0,0,0,0.5);
}
.login-logo { text-align:center; font-size:2.8rem; margin-bottom:0.4rem; }
.login-title { text-align:center; font-weight:800; font-size:1.4rem;
               color:#e2e8f0; margin-bottom:0.2rem; }
.login-sub   { text-align:center; color:#64748b; font-size:0.88rem;
               margin-bottom:1.6rem; }
[data-testid="stTextInput"] input {
    background: #1e293b !important;
    border: 1px solid #334155 !important;
    border-radius: 10px !important;
    color: #e2e8f0 !important;
    font-size: 1rem !important;
}
[data-testid="stTextInput"] label { color: #94a3b8 !important; font-weight: 600; }
</style>
""", unsafe_allow_html=True)

# ── Constants ─────────────────────────────────────────────────────────────────
CATEGORIES   = ["Technical", "Billing", "Delivery", "Service", "Account", "Other"]
ALL_STATUSES = ["Pending", "In Progress", "Resolved", "Rejected", "Need Info"]

CAT_COLORS = {
    "Technical": "#6366f1",
    "Billing":   "#f59e0b",
    "Delivery":  "#10b981",
    "Service":   "#06b6d4",
    "Account":   "#8b5cf6",
    "Other":     "#64748b",
}
CAT_ICONS = {
    "Technical": "⚙️",
    "Billing":   "💳",
    "Delivery":  "📦",
    "Service":   "🎧",
    "Account":   "👤",
    "Other":     "📌",
}
URGENCY_CSS   = {"High":"urg-high","Medium":"urg-medium","Low":"urg-low","Unknown":"urg-unknown"}
URGENCY_EMOJI = snt.URGENCY_EMOJI
STATUS_PILL   = {
    "Pending":"pill-pending","In Progress":"pill-progress",
    "Resolved":"pill-resolved","Rejected":"pill-rejected","Need Info":"pill-needinfo",
}

# ── Session state ─────────────────────────────────────────────────────────────
for k, v in {"logged_in": False, "staff_user": None, "selected_cid": None}.items():
    if k not in st.session_state:
        st.session_state[k] = v

db.init_db()


# ═════════════════════════════════════════════════════════════════════════════
# LOGIN
# ═════════════════════════════════════════════════════════════════════════════
def login_page():
    # Hide sidebar on login
    st.markdown("<style>[data-testid='stSidebar']{display:none}</style>", unsafe_allow_html=True)

    st.markdown('<div class="login-wrap">', unsafe_allow_html=True)
    st.markdown('<div class="login-logo">🛡️</div>', unsafe_allow_html=True)
    st.markdown('<div class="login-title">Staff Dashboard</div>', unsafe_allow_html=True)
    st.markdown('<div class="login-sub">Sign in with your staff credentials</div>', unsafe_allow_html=True)

    with st.form("login_form"):
        username = st.text_input("Username", placeholder="Enter username")
        password = st.text_input("Password", type="password", placeholder="Enter password")
        submitted = st.form_submit_button("🔐  Sign In", use_container_width=True)

    if submitted:
        user = authenticate(username.strip(), password)
        if user:
            st.session_state.logged_in  = True
            st.session_state.staff_user = user
            st.rerun()
        else:
            st.error("❌  Incorrect username or password.")

    st.markdown('<p style="text-align:center;color:#334155;font-size:0.78rem;margin-top:1.2rem;">'
                'Default: admin / admin123</p>', unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)


# ═════════════════════════════════════════════════════════════════════════════
# DASHBOARD
# ═════════════════════════════════════════════════════════════════════════════
def dashboard():
    user = st.session_state.staff_user

    # ── Sidebar ───────────────────────────────────────────────────────────────
    with st.sidebar:
        st.markdown(f"""
<div class="user-pill">
  <div class="uname">👤 {user['username']}</div>
  <div class="urole">{user['role'].upper()}</div>
</div>
""", unsafe_allow_html=True)

        st.markdown('<div class="section-heading">Filters</div>', unsafe_allow_html=True)
        cat_filter = st.selectbox("Category", ["All"] + CATEGORIES, key="cat_filter")
        sta_filter = st.selectbox("Status",   ["All"] + ALL_STATUSES, key="sta_filter")

        st.markdown("<br>", unsafe_allow_html=True)
        if st.button("🚪 Logout"):
            st.session_state.logged_in    = False
            st.session_state.staff_user   = None
            st.session_state.selected_cid = None
            st.rerun()

        st.markdown("""
<div style="margin-top:2rem; color:#334155; font-size:0.72rem;">
Smart Complaint System<br>Staff Portal v1.0
</div>""", unsafe_allow_html=True)

    # ── Header ────────────────────────────────────────────────────────────────
    st.markdown("""
<div class="dash-header">
  <div style="font-size:2rem;">🛡️</div>
  <div>
    <h2>Staff Dashboard</h2>
    <p>Review, classify, and respond to incoming complaints</p>
  </div>
</div>
""", unsafe_allow_html=True)

    # ── KPI cards ─────────────────────────────────────────────────────────────
    counts = db.count_by_category()
    all_rows = db.get_all_complaints()

    cols = st.columns(6)
    for i, cat in enumerate(CATEGORIES):
        n     = counts.get(cat, 0)
        color = CAT_COLORS[cat]
        icon  = CAT_ICONS[cat]
        cols[i].markdown(f"""
<div class="kpi-card" style="--accent:{color};">
  <div style="font-size:1.4rem;">{icon}</div>
  <div class="kpi-num">{n}</div>
  <div class="kpi-label">{cat}</div>
</div>
""", unsafe_allow_html=True)

    # ── Status summary bar ────────────────────────────────────────────────────
    total    = len(all_rows)
    pending  = sum(1 for r in all_rows if r["status"] == "Pending")
    progress = sum(1 for r in all_rows if r["status"] == "In Progress")
    resolved = sum(1 for r in all_rows if r["status"] == "Resolved")
    rejected = sum(1 for r in all_rows if r["status"] == "Rejected")
    needinfo = sum(1 for r in all_rows if r["status"] == "Need Info")

    st.markdown(f"""
<div class="status-bar">
  <div class="sbar-item"><div class="sbar-num" style="color:#94a3b8;">{total}</div><div class="sbar-lbl">Total</div></div>
  <div class="sbar-item"><div class="sbar-num" style="color:#fbbf24;">{pending}</div><div class="sbar-lbl">Pending</div></div>
  <div class="sbar-item"><div class="sbar-num" style="color:#60a5fa;">{progress}</div><div class="sbar-lbl">In Progress</div></div>
  <div class="sbar-item"><div class="sbar-num" style="color:#34d399;">{resolved}</div><div class="sbar-lbl">Resolved</div></div>
  <div class="sbar-item"><div class="sbar-num" style="color:#f87171;">{rejected}</div><div class="sbar-lbl">Rejected</div></div>
  <div class="sbar-item"><div class="sbar-num" style="color:#c084fc;">{needinfo}</div><div class="sbar-lbl">Need Info</div></div>
</div>
""", unsafe_allow_html=True)

    # ── Filtered complaint table ───────────────────────────────────────────────
    rows = db.get_all_complaints(
        category = st.session_state.get("cat_filter", "All"),
        status   = st.session_state.get("sta_filter", "All"),
    )

    if not rows:
        st.info("✅ No complaints match the current filters.")
        return

    df_display = pd.DataFrame([{
        "ID":        r["complaint_id"],
        "Customer":  r["customer_name"],
        "Category":  r["category"],
        "Status":    r["status"],
        "Urgency":   URGENCY_EMOJI.get(r["urgency_hint"], "⚪") + " " + r["urgency_hint"],
        "Submitted": r["submitted_at"],
    } for r in rows])

    st.markdown(f'<div class="section-heading">Complaints ({len(rows)} found)</div>', unsafe_allow_html=True)

    # Row selector
    selected_id = st.selectbox(
        "Select a complaint to view details:",
        options=[r["complaint_id"] for r in rows],
        format_func=lambda cid: (
            f"{cid}  ·  "
            + next(r["customer_name"] for r in rows if r["complaint_id"]==cid)
            + "  ·  "
            + next(r["category"] for r in rows if r["complaint_id"]==cid)
            + "  ·  "
            + next(r["status"] for r in rows if r["complaint_id"]==cid)
        ),
        key="selected_cid",
        label_visibility="collapsed",
    )

    st.dataframe(
        df_display,
        use_container_width=True,
        hide_index=True,
        column_config={
            "ID":       st.column_config.TextColumn("ID",       width="small"),
            "Urgency":  st.column_config.TextColumn("Urgency",  width="small"),
            "Submitted":st.column_config.TextColumn("Submitted",width="medium"),
        },
    )

    st.markdown("---")

    # ── Detail panel ──────────────────────────────────────────────────────────
    if selected_id:
        complaint_detail(selected_id, user)


def complaint_detail(cid: str, user: dict):
    row = db.get_complaint(cid)
    if row is None:
        st.error("Complaint not found.")
        return
    row = dict(row)

    urg_cls   = URGENCY_CSS.get(row["urgency_hint"], "urg-unknown")
    urg_emoji = URGENCY_EMOJI.get(row["urgency_hint"], "⚪")
    pill_cls  = STATUS_PILL.get(row["status"], "pill-pending")

    st.markdown(f'<div class="section-heading">📋 Complaint Detail — {cid}</div>', unsafe_allow_html=True)

    # ── Info grid ─────────────────────────────────────────────────────────────
    st.markdown('<div class="detail-card">', unsafe_allow_html=True)
    c1, c2, c3, c4 = st.columns(4)
    c1.markdown(f"<div class='detail-label'>Customer</div><div class='detail-value'>{row['customer_name']}</div>", unsafe_allow_html=True)
    c2.markdown(f"<div class='detail-label'>Contact</div><div class='detail-value'>{row['contact']}</div>", unsafe_allow_html=True)
    c3.markdown(f"<div class='detail-label'>Category</div><div class='detail-value'><span class='cat-badge'>{row['category']}</span></div>", unsafe_allow_html=True)
    c4.markdown(f"<div class='detail-label'>Status</div><div class='detail-value'><span class='pill {pill_cls}'>{row['status']}</span></div>", unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)
    d1, d2, d3 = st.columns(3)
    d1.markdown(f"<div class='detail-label'>Submitted</div><div class='detail-value'>{row['submitted_at']}</div>", unsafe_allow_html=True)
    d2.markdown(f"<div class='detail-label'>Last Updated</div><div class='detail-value'>{row['updated_at']}</div>", unsafe_allow_html=True)
    d3.markdown(f"<div class='detail-label'>Inference Latency</div><div class='detail-value'>{row['latency_ms']:.3f} ms</div>", unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # Re-analyse live to get which signals fired (not stored in DB)
    _live = snt.analyse(row["complaint_text"])
    _src_labels = {"sentiment": "VADER sentiment", "keywords": "priority keywords", "emojis": "emoji signals"}
    _source_str = " · ".join(_src_labels[s] for s in _live.get("urgency_sources", []) if s in _src_labels) or "—"

    st.markdown(
        f"<div class='detail-label'>🤖 NLP Urgency Hint <span style='color:#334155;font-size:0.7rem;'>(suggestion only — not automated)</span></div>"
        f"<span class='urg-badge {urg_cls}'>{urg_emoji} {row['urgency_hint']} urgency</span>"
        f"<span style='color:#475569;font-size:0.78rem;margin-left:10px;'>VADER: {row['sentiment_score']:.3f} &nbsp;·&nbsp; Triggered by: <b style='color:#94a3b8;'>{_source_str}</b></span>",
        unsafe_allow_html=True,
    )
    st.markdown('</div>', unsafe_allow_html=True)

    # ── Complaint text ────────────────────────────────────────────────────────
    st.markdown('<div class="detail-label" style="margin-top:1rem;">Complaint Text</div>', unsafe_allow_html=True)
    st.markdown(f'<div class="complaint-text">{row["complaint_text"]}</div>', unsafe_allow_html=True)

    # Previous response
    if row["staff_response"]:
        st.markdown('<div class="detail-label">Previous Response</div>', unsafe_allow_html=True)
        st.markdown(f'<div style="background:rgba(99,102,241,0.08);border-left:3px solid #6366f1;'
                    f'border-radius:0 10px 10px 0;padding:0.8rem 1rem;color:#c7d2fe;'
                    f'font-size:0.92rem;margin-bottom:1rem;">{row["staff_response"]}</div>',
                    unsafe_allow_html=True)

    # ── Update form ───────────────────────────────────────────────────────────
    st.markdown('<div class="section-heading">✏️ Update This Complaint</div>', unsafe_allow_html=True)
    st.markdown('<div class="action-card">', unsafe_allow_html=True)

    with st.form(f"update_{cid}"):
        col_st, col_resp = st.columns([1, 2])
        with col_st:
            new_status = st.selectbox(
                "New Status",
                ALL_STATUSES,
                index=ALL_STATUSES.index(row["status"]) if row["status"] in ALL_STATUSES else 0,
            )
        with col_resp:
            response_text = st.text_area(
                "Response / Resolution Message",
                value=row["staff_response"] or "",
                height=100,
                placeholder="Type your response to the customer here…",
            )
        save = st.form_submit_button("💾  Save Update", use_container_width=True)

    st.markdown('</div>', unsafe_allow_html=True)

    if save:
        db.update_complaint_status(
            complaint_id   = cid,
            status         = new_status,
            staff_response = response_text.strip(),
            staff_username = user["username"],
        )
        st.success(f"✅ Complaint **{cid}** updated to **{new_status}**.")
        st.rerun()


# ── Entry point ───────────────────────────────────────────────────────────────
if not st.session_state.logged_in:
    login_page()
else:
    dashboard()
