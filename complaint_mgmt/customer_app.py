"""
customer_app.py — Streamlit customer portal (redesigned).
Mobile-first, clean, and welcoming.
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

import streamlit as st
import database as db
import classifier as clf
import sentiment as snt

# ── Page config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Complaint Portal",
    page_icon="📋",
    layout="centered",
    initial_sidebar_state="collapsed",
)

# ── Global CSS ────────────────────────────────────────────────────────────────
st.markdown("""
<style>
/* ── Layout ── */
.block-container { max-width: 680px; padding: 0 1rem 3rem 1rem; }
[data-testid="stAppViewContainer"] {
    background: linear-gradient(160deg, #0f172a 0%, #1e1b4b 60%, #0f172a 100%);
    min-height: 100vh;
}
[data-testid="stHeader"] { background: transparent; }

/* ── Top banner ── */
.portal-banner {
    background: linear-gradient(135deg, #6366f1, #8b5cf6);
    border-radius: 16px;
    padding: 2rem 1.6rem 1.4rem;
    text-align: center;
    margin-bottom: 1.8rem;
    box-shadow: 0 8px 32px rgba(99,102,241,0.3);
}
.portal-banner h1 {
    color: #fff !important;
    font-size: 1.7rem !important;
    font-weight: 800 !important;
    margin: 0 0 0.3rem 0 !important;
    padding: 0 !important;
}
.portal-banner p { color: rgba(255,255,255,0.75); font-size: 0.95rem; margin: 0; }

/* ── Tab pills ── */
[data-testid="stTabs"] [data-baseweb="tab-list"] {
    gap: 8px;
    background: #1e293b;
    border-radius: 12px;
    padding: 6px;
    margin-bottom: 1.4rem;
}
[data-testid="stTabs"] [data-baseweb="tab"] {
    border-radius: 8px;
    color: #94a3b8 !important;
    font-weight: 600;
    padding: 0.5rem 1.2rem;
    transition: all 0.2s;
}
[data-testid="stTabs"] [aria-selected="true"] {
    background: linear-gradient(135deg, #6366f1, #8b5cf6) !important;
    color: #fff !important;
}

/* ── Form card ── */
.form-card {
    background: rgba(30,41,59,0.6);
    border: 1px solid rgba(99,102,241,0.2);
    border-radius: 16px;
    padding: 1.6rem;
    backdrop-filter: blur(10px);
    margin-bottom: 1rem;
}

/* ── Input overrides ── */
[data-testid="stTextInput"] input,
[data-testid="stTextArea"] textarea {
    background: #0f172a !important;
    border: 1.5px solid #334155 !important;
    border-radius: 10px !important;
    color: #e2e8f0 !important;
    font-size: 1rem !important;
    padding: 0.6rem 0.9rem !important;
}
[data-testid="stTextInput"] input:focus,
[data-testid="stTextArea"] textarea:focus {
    border-color: #6366f1 !important;
    box-shadow: 0 0 0 3px rgba(99,102,241,0.15) !important;
}
[data-testid="stTextInput"] label,
[data-testid="stTextArea"] label { color: #94a3b8 !important; font-weight: 600; }

/* ── Submit button ── */
[data-testid="stFormSubmitButton"] > button,
[data-testid="stButton"] > button {
    background: linear-gradient(135deg, #6366f1, #8b5cf6) !important;
    color: #fff !important;
    border: none !important;
    border-radius: 10px !important;
    font-weight: 700 !important;
    font-size: 1rem !important;
    padding: 0.65rem 1.4rem !important;
    width: 100%;
    transition: opacity 0.2s;
}
[data-testid="stFormSubmitButton"] > button:hover,
[data-testid="stButton"] > button:hover { opacity: 0.88; }

/* ── Success / result card ── */
.success-banner {
    background: linear-gradient(135deg, #064e3b, #065f46);
    border: 1px solid #34d399;
    border-radius: 14px;
    padding: 1.4rem 1.6rem;
    margin: 1rem 0;
    text-align: center;
}
.success-banner .cid {
    font-size: 2rem;
    font-weight: 900;
    color: #34d399;
    letter-spacing: 3px;
    display: block;
    margin: 0.4rem 0;
}
.success-banner p { color: #a7f3d0; font-size: 0.88rem; margin: 0.3rem 0 0; }

/* ── Status result card ── */
.status-card {
    background: rgba(30,41,59,0.7);
    border: 1px solid rgba(99,102,241,0.25);
    border-radius: 14px;
    padding: 1.4rem 1.6rem;
    margin: 1rem 0;
}
.status-card .label { color: #64748b; font-size: 0.78rem; text-transform: uppercase;
                       letter-spacing: 1px; margin-bottom: 2px; }
.status-card .value { color: #e2e8f0; font-weight: 600; font-size: 0.98rem;
                       margin-bottom: 0.9rem; }

/* ── Category badge ── */
.cat-badge {
    display: inline-block;
    padding: 3px 14px;
    border-radius: 20px;
    background: rgba(99,102,241,0.18);
    color: #a5b4fc;
    font-weight: 700;
    font-size: 0.88rem;
    border: 1px solid rgba(99,102,241,0.3);
}

/* ── Status pills ── */
.pill {
    display: inline-block;
    padding: 4px 14px;
    border-radius: 20px;
    font-weight: 700;
    font-size: 0.9rem;
}
.pill-pending    { background:#451a03; color:#fbbf24; }
.pill-progress   { background:#0c1a2e; color:#60a5fa; }
.pill-resolved   { background:#052e16; color:#34d399; }
.pill-rejected   { background:#450a0a; color:#f87171; }
.pill-needinfo   { background:#2e1065; color:#c084fc; }

/* ── Info box ── */
.info-box {
    background: rgba(6,182,212,0.08);
    border: 1px solid rgba(6,182,212,0.25);
    border-radius: 10px;
    padding: 0.8rem 1rem;
    color: #67e8f9;
    font-size: 0.88rem;
    margin-top: 0.6rem;
}

/* ── Staff response box ── */
.response-box {
    background: rgba(99,102,241,0.08);
    border-left: 3px solid #6366f1;
    border-radius: 0 10px 10px 0;
    padding: 1rem 1.2rem;
    color: #c7d2fe;
    font-size: 0.95rem;
    margin-top: 0.4rem;
}

/* ── Footer ── */
.footer { text-align:center; color:#334155; font-size:0.78rem; margin-top:2.5rem; }
</style>
""", unsafe_allow_html=True)

# ── Init DB ───────────────────────────────────────────────────────────────────
db.init_db()

# ── Banner ────────────────────────────────────────────────────────────────────
st.markdown("""
<div class="portal-banner">
  <h1>📋 Complaint Portal</h1>
  <p>Submit your complaint or track its status — quick &amp; easy</p>
</div>
""", unsafe_allow_html=True)

# ── Tabs (replace sidebar for mobile) ────────────────────────────────────────
tab_submit, tab_check = st.tabs(["📝 Submit Complaint", "🔍 Track Status"])

# ═══════════════════════════════════════════════════════════════════
# TAB 1 — SUBMIT
# ═══════════════════════════════════════════════════════════════════
with tab_submit:
    st.markdown('<div class="form-card">', unsafe_allow_html=True)

    with st.form("complaint_form", clear_on_submit=False):
        name = st.text_input("👤 Your Name", placeholder="e.g. Priya Sharma")
        contact = st.text_input(
            "📞 Phone or Email",
            placeholder="e.g. priya@email.com  or  9876543210",
        )
        text = st.text_area(
            "✍️ Describe your complaint",
            placeholder="Tell us what happened — the more detail, the better…",
            height=160,
            max_chars=2000,
        )
        submitted = st.form_submit_button("🚀  Submit Complaint", use_container_width=True)

    st.markdown('</div>', unsafe_allow_html=True)

    if submitted:
        errors = []
        if not name.strip():   errors.append("Please enter your name.")
        if not contact.strip(): errors.append("Please enter your phone or email.")
        if not text.strip():   errors.append("Please describe your complaint.")

        if errors:
            for e in errors:
                st.error(e)
        else:
            with st.spinner("Processing your complaint…"):
                result = clf.classify(text.strip())
                sent   = snt.analyse(text.strip())
                cid    = db.create_complaint(
                    customer_name   = name.strip(),
                    contact         = contact.strip(),
                    complaint_text  = text.strip(),
                    category        = result["category"],
                    urgency_hint    = sent["urgency_hint"],
                    sentiment_score = sent["compound"],
                    latency_ms      = result["latency_ms"],
                )

            st.markdown(f"""
<div class="success-banner">
  ✅ &nbsp;<strong style="color:#a7f3d0;">Complaint submitted!</strong>
  <span class="cid">{cid}</span>
  <p>📌 Save this ID — you'll need it to track your complaint.</p>
</div>
""", unsafe_allow_html=True)

            col1, col2 = st.columns(2)
            col1.metric("Category", result["category"])
            col2.metric("Processed in", f"{result['latency_ms']:.2f} ms")

            st.markdown('<div class="info-box">ℹ️ Switch to the <strong>Track Status</strong> tab above to check updates anytime.</div>', unsafe_allow_html=True)


# ═══════════════════════════════════════════════════════════════════
# TAB 2 — STATUS CHECK
# ═══════════════════════════════════════════════════════════════════
with tab_check:
    st.markdown('<div class="form-card">', unsafe_allow_html=True)
    cid_input = st.text_input(
        "🔑 Enter your Complaint ID",
        placeholder="e.g. CMP-A3F2BC",
        max_chars=12,
    )
    check_btn = st.button("🔎  Check My Status", use_container_width=True)
    st.markdown('</div>', unsafe_allow_html=True)

    if check_btn:
        cid_clean = cid_input.strip().upper()
        if not cid_clean:
            st.warning("Please enter your Complaint ID.")
        else:
            row = db.get_complaint(cid_clean)
            if row is None:
                st.error(f"No complaint found with ID **{cid_clean}**. Please double-check and try again.")
            else:
                STATUS_PILL = {
                    "Pending":     "pill-pending",
                    "In Progress": "pill-progress",
                    "Resolved":    "pill-resolved",
                    "Rejected":    "pill-rejected",
                    "Need Info":   "pill-needinfo",
                }
                pill_cls = STATUS_PILL.get(row["status"], "pill-pending")

                st.markdown(f"""
<div class="status-card">
  <div class="label">Complaint ID</div>
  <div class="value" style="font-size:1.1rem;color:#a5b4fc;letter-spacing:1px;">{row['complaint_id']}</div>

  <div class="label">Category</div>
  <div class="value"><span class="cat-badge">{row['category']}</span></div>

  <div class="label">Current Status</div>
  <div class="value"><span class="pill {pill_cls}">{row['status']}</span></div>

  <div class="label">Submitted</div>
  <div class="value">{row['submitted_at']}</div>

  <div class="label">Last Updated</div>
  <div class="value">{row['updated_at']}</div>
</div>
""", unsafe_allow_html=True)

                resp = (row["staff_response"] or "").strip()
                if resp:
                    st.markdown("**💬 Message from our team:**")
                    st.markdown(f'<div class="response-box">{resp}</div>', unsafe_allow_html=True)
                else:
                    st.markdown('<div class="info-box">⏳ No response yet — our team is reviewing your complaint. Please check back soon.</div>', unsafe_allow_html=True)

st.markdown('<div class="footer">Smart Complaint System · All data stored locally · Secure &amp; Private</div>', unsafe_allow_html=True)
