import streamlit as st
import httpx
import plotly.express as px
import plotly.graph_objects as go
from frontend.components.sidebar import render_sidebar, API_BASE

st.set_page_config(page_title="Admin Dashboard - Myntra", page_icon="📊", layout="wide")
render_sidebar()

st.title("📊 Admin Dashboard")

# Fetch dashboard stats
try:
    resp = httpx.get(f"{API_BASE}/admin/dashboard", timeout=10)
    stats = resp.json()
except Exception as e:
    st.error(f"Failed to load dashboard: {e}")
    st.stop()

# KPI row
st.markdown("### Key Metrics")
col1, col2, col3, col4 = st.columns(4)
with col1:
    st.metric("Total Returns", stats.get("total_returns", 0))
with col2:
    st.metric("Approval Rate", f"{stats.get('approval_rate', 0)}%")
with col3:
    st.metric("Escalation Rate", f"{stats.get('escalation_rate', 0)}%")
with col4:
    st.metric("Avg AI Confidence", f"{stats.get('avg_confidence', 0)}%")

st.markdown("---")

# Charts row
col_left, col_right = st.columns(2)

with col_left:
    st.markdown("### Returns by Persona")
    persona_data = stats.get("returns_by_persona", {})
    if persona_data:
        fig = px.bar(
            x=list(persona_data.keys()),
            y=list(persona_data.values()),
            labels={"x": "Persona", "y": "Return Count"},
            color=list(persona_data.keys()),
        )
        fig.update_layout(showlegend=False, height=350)
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("No persona data yet.")

with col_right:
    st.markdown("### Decision Distribution")
    decision_data = stats.get("returns_by_decision", {})
    if decision_data:
        colors = {"approve": "#2ecc71", "soft_decline": "#f39c12", "escalate": "#e74c3c"}
        fig = px.pie(
            names=list(decision_data.keys()),
            values=list(decision_data.values()),
            color=list(decision_data.keys()),
            color_discrete_map=colors,
        )
        fig.update_layout(height=350)
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("No decision data yet.")

st.markdown("---")

# AI Decisions table
st.markdown("### All AI Decisions")
try:
    resp = httpx.get(f"{API_BASE}/admin/decisions", timeout=10)
    decisions = resp.json()
    if decisions:
        for d in decisions:
            decision_val = d.get("decision", "")
            icons = {"approve": "🟢", "soft_decline": "🟡", "escalate": "🔴"}
            icon = icons.get(decision_val, "⚪")
            with st.expander(
                f"{icon} {d.get('customer_name', '')} — {d.get('product_name', '')} — "
                f"{decision_val.upper()} ({d.get('confidence_score', 0) * 100:.0f}%)"
            ):
                st.write(f"**Persona:** {d.get('persona_type', '')}")
                st.write(f"**Value:** Rs. {d.get('final_price', 0):,.0f}")
                st.write(f"**Reason:** {d.get('return_reason', '')}")
                st.write(f"**Reasoning:** {d.get('primary_reasoning', '')}")
                st.write(f"**Net Score:** {d.get('net_score', 0)}")
                st.write(f"**Recommended Window:** {d.get('recommended_future_window', 'N/A')} days")
    else:
        st.info("No AI decisions recorded yet.")
except Exception:
    st.warning("Could not load decisions.")

st.markdown("---")

# Escalated Returns - Manual Review
st.markdown("### Escalated Returns (Pending Review)")
try:
    resp = httpx.get(f"{API_BASE}/admin/escalated", timeout=10)
    escalated = resp.json()
    if escalated:
        for esc in escalated:
            with st.expander(
                f"🔴 {esc.get('customer_name', '')} — {esc.get('product_name', '')} — "
                f"Rs. {esc.get('final_price', 0):,.0f}"
            ):
                st.write(f"**Persona:** {esc.get('persona_type', '')}")
                st.write(f"**Category:** {esc.get('category_name', '')}")
                st.write(f"**Return Reason:** {esc.get('return_reason', '')}")
                st.write(f"**AI Reasoning:** {esc.get('primary_reasoning', '')}")
                if esc.get("event_name"):
                    st.write(f"**Nearby Event:** {esc['event_name']}")

                st.markdown("#### Submit Review")
                with st.form(key=f"review_{esc['return_id']}"):
                    reviewer = st.text_input("Reviewer Name", key=f"rev_name_{esc['return_id']}")
                    review_decision = st.selectbox(
                        "Decision",
                        ["approve", "reject", "partial_refund"],
                        key=f"rev_dec_{esc['return_id']}",
                    )
                    reason = st.text_area("Reason", key=f"rev_reason_{esc['return_id']}")
                    ai_correct = st.checkbox(
                        "AI decision was correct?",
                        key=f"rev_correct_{esc['return_id']}",
                    )
                    notes = st.text_area("Additional notes", key=f"rev_notes_{esc['return_id']}")

                    if st.form_submit_button("Submit Review"):
                        if not reviewer or not reason:
                            st.warning("Please fill reviewer name and reason.")
                        else:
                            try:
                                resp = httpx.post(
                                    f"{API_BASE}/admin/review",
                                    json={
                                        "return_id": esc["return_id"],
                                        "reviewer_name": reviewer,
                                        "decision": review_decision,
                                        "reason": reason,
                                        "ai_decision_correct": ai_correct,
                                        "feedback_notes": notes,
                                    },
                                    timeout=30,
                                )
                                st.success("Review submitted! Learning Agent processed feedback.")
                                st.rerun()
                            except Exception as e:
                                st.error(f"Failed to submit: {e}")
    else:
        st.info("No escalated returns pending review.")
except Exception:
    st.warning("Could not load escalated returns.")
