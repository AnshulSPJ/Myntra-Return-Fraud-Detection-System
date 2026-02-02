import streamlit as st
import httpx
from frontend.components.sidebar import render_sidebar, API_BASE

st.set_page_config(page_title="My Returns - Myntra", page_icon="🔄", layout="wide")
user_id = render_sidebar()

st.title("🔄 My Returns")

if not user_id:
    st.info("Please select a user from the sidebar.")
    st.stop()

try:
    resp = httpx.get(f"{API_BASE}/returns/user/{user_id}", timeout=10)
    returns = resp.json()
except Exception as e:
    st.error(f"Failed to load returns: {e}")
    st.stop()

if not returns:
    st.info("No returns found for this user.")
    st.stop()

st.markdown(f"Showing **{len(returns)}** returns")
st.markdown("---")

for ret in returns:
    status = ret.get("return_status", "pending")
    decision = ret.get("ai_decision", "pending")

    status_colors = {
        "approved": "🟢", "completed": "🟢",
        "pending": "🟡", "escalated": "🔴",
        "rejected": "🔴",
    }
    icon = status_colors.get(status, "⚪")

    with st.expander(
        f"{icon} {ret.get('return_number', 'N/A')} — "
        f"{ret.get('product_name', '')} | Rs. {ret.get('final_price', 0):,.0f} | "
        f"AI: {decision.upper() if decision else 'PENDING'}"
    ):
        col1, col2, col3 = st.columns(3)
        with col1:
            st.write(f"**Product:** {ret.get('product_name', '')}")
            st.write(f"**Category:** {ret.get('category_name', '')}")
            st.write(f"**Value:** Rs. {ret.get('final_price', 0):,.0f}")
        with col2:
            st.write(f"**Reason:** {ret.get('return_reason', '')}")
            st.write(f"**Detail:** {ret.get('return_reason_detail', 'N/A')}")
            st.write(f"**Days since delivery:** {ret.get('days_since_delivery', 'N/A')}")
        with col3:
            st.write(f"**AI Decision:** {(ret.get('ai_decision') or 'pending').upper()}")
            conf = ret.get("ai_confidence_score")
            st.write(f"**Confidence:** {conf * 100:.0f}%" if conf else "**Confidence:** N/A")
            st.write(f"**Final Decision:** {(ret.get('final_decision') or 'pending').upper()}")
            st.write(f"**Decided by:** {ret.get('final_decision_by', 'N/A')}")

        # Load conversation
        try:
            resp2 = httpx.get(f"{API_BASE}/returns/{ret['return_id']}", timeout=10)
            detail = resp2.json()
            conversation = detail.get("conversation", [])
            if conversation:
                st.markdown("**Conversation:**")
                for msg in conversation:
                    sender = msg.get("sender", "").upper()
                    text = msg.get("message_text", "")
                    st.markdown(f"**{sender}:** {text}")
        except Exception:
            pass
