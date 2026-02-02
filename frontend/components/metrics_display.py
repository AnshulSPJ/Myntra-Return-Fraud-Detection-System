import streamlit as st


def render_trust_metrics(user_data: dict):
    """Render trust score and return window metrics."""
    trust = user_data.get("trust_score", {})
    profile = user_data.get("profile", {})

    if not trust:
        return

    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Trust Score", f"{trust.get('trust_score', 0):.2f}")
    with col2:
        st.metric("Return Window", f"{trust.get('return_window_days', 'N/A')} days")
    with col3:
        lt_orders = profile.get("lifetime_orders", 0)
        lt_returns = profile.get("lifetime_returns", 0)
        rate = round(lt_returns / lt_orders * 100, 1) if lt_orders else 0
        st.metric("Return Rate", f"{rate}%")
    with col4:
        st.metric("Persona", profile.get("persona_type", "N/A"))
