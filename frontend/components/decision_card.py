import streamlit as st


def render_decision_card(result: dict):
    """Render the AI decision card with reasoning."""
    decision = result.get("decision", "").upper()
    confidence = result.get("confidence", 0)
    reasoning = result.get("reasoning", "")
    window = result.get("return_window_days")
    alternatives = result.get("alternatives")

    if decision == "APPROVE":
        color = "green"
        icon = "✅"
    elif decision == "SOFT_DECLINE":
        color = "orange"
        icon = "⚠️"
        decision = "ALTERNATIVES OFFERED"
    elif decision == "ESCALATE":
        color = "red"
        icon = "🔍"
        decision = "SENT FOR REVIEW"
    else:
        color = "gray"
        icon = "⏳"

    st.markdown(f"""
    <div style="padding: 16px; border-radius: 8px; border: 2px solid {color};
                background-color: rgba(0,0,0,0.02); margin: 8px 0;">
        <h3 style="color: {color}; margin: 0;">{icon} Decision: {decision}</h3>
        <p><strong>Confidence:</strong> {confidence * 100 if confidence else 0:.0f}%</p>
        <p><strong>Reasoning:</strong> {reasoning}</p>
        {f'<p><strong>Your return window:</strong> {window} days</p>' if window else ''}
    </div>
    """, unsafe_allow_html=True)

    if alternatives:
        st.markdown("**Alternatives offered:**")
        for alt in alternatives:
            label = alt.replace("_", " ").title()
            st.markdown(f"- {label}")
