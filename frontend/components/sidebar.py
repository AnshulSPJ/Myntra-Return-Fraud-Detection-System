import streamlit as st
import httpx

API_BASE = "http://127.0.0.1:8000/api"


def render_sidebar():
    """Render user selector sidebar. Returns selected user_id or None."""
    st.sidebar.title("Myntra Returns AI")
    st.sidebar.markdown("---")

    # Fetch users
    if "users_list" not in st.session_state:
        try:
            resp = httpx.get(f"{API_BASE}/users", timeout=10)
            st.session_state.users_list = resp.json()
        except Exception:
            st.sidebar.error("Cannot connect to backend. Is the API running on port 8000?")
            return None

    users = st.session_state.users_list
    if not users:
        st.sidebar.warning("No users found.")
        return None

    user_labels = [
        f"{u['first_name']} {u['last_name']} ({u['persona_type']})"
        for u in users
    ]
    user_ids = [u["user_id"] for u in users]

    # Restore previously selected index so selection persists across pages
    default_index = 0
    prev_id = st.session_state.get("selected_user_id")
    if prev_id and prev_id in user_ids:
        default_index = user_ids.index(prev_id)

    selected_label = st.sidebar.selectbox(
        "Select User", user_labels, index=default_index, key="sidebar_user_select"
    )
    selected_index = user_labels.index(selected_label)
    user_id = user_ids[selected_index]

    # Fetch and display user profile; clear stale return state on user switch
    if st.session_state.get("selected_user_id") != user_id:
        st.session_state.selected_user_id = user_id
        # Clear any in-progress return from the previous user
        for key in ["return_item", "return_order_id", "return_item_id",
                     "active_return_id", "return_initiated", "return_result",
                     "chat_history", "pipeline_log"]:
            st.session_state.pop(key, None)
        try:
            resp = httpx.get(f"{API_BASE}/users/{user_id}", timeout=10)
            st.session_state.user_data = resp.json()
        except Exception:
            st.session_state.user_data = None

    user_data = st.session_state.get("user_data")
    if user_data:
        profile = user_data.get("profile", {})
        trust = user_data.get("trust_score", {})

        st.sidebar.markdown("### User Profile")
        st.sidebar.write(f"**Persona:** {profile.get('persona_type', 'N/A')}")
        st.sidebar.write(f"**City:** {profile.get('city', '')} ({profile.get('tier', '')})")
        st.sidebar.write(f"**Orders:** {profile.get('lifetime_orders', 0)}")
        st.sidebar.write(f"**Returns:** {profile.get('lifetime_returns', 0)}")

        lt_orders = profile.get("lifetime_orders", 0)
        lt_returns = profile.get("lifetime_returns", 0)
        rate = round(lt_returns / lt_orders * 100, 1) if lt_orders else 0
        st.sidebar.write(f"**Return Rate:** {rate}%")

        if trust:
            score = trust.get("trust_score", 0)
            window = trust.get("return_window_days", "N/A")
            st.sidebar.markdown("### Trust Score")
            st.sidebar.progress(float(score) if score else 0)
            st.sidebar.write(f"**Score:** {score}")
            st.sidebar.write(f"**Return Window:** {window} days")

    return user_id
