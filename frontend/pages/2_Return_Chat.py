import streamlit as st
import httpx
import json
from frontend.components.sidebar import render_sidebar, API_BASE
from frontend.components.chat_widget import render_chat_history
from frontend.components.decision_card import render_decision_card

st.set_page_config(page_title="Return Chat - Myntra", page_icon="💬", layout="wide")
user_id = render_sidebar()

st.title("💬 Return Chat")

if not user_id:
    st.info("Please select a user from the sidebar.")
    st.stop()

# Check if an item is selected for return
return_item = st.session_state.get("return_item")
if not return_item and not st.session_state.get("active_return_id"):
    st.info("Please go to **My Orders** and click **Return** on an item first.")
    st.page_link("pages/1_My_Orders.py", label="Go to My Orders", icon="📦")
    st.stop()

# Show item being returned
if return_item:
    st.markdown(
        f"**Returning:** {return_item.get('product_name', '')} | "
        f"**Rs. {return_item.get('final_price', 0):,.0f}** | "
        f"Size: {return_item.get('size', 'N/A')}"
    )
    st.markdown("---")

# Initialize chat state
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []
if "return_initiated" not in st.session_state:
    st.session_state.return_initiated = False
if "return_result" not in st.session_state:
    st.session_state.return_result = None

# Step 1: Select return reason and initiate
if not st.session_state.return_initiated and not st.session_state.get("active_return_id"):
    st.subheader("What's the reason for return?")
    reason_options = [
        "quality_issue", "size_issue", "color_mismatch",
        "not_as_described", "changed_mind", "wrong_item_received", "other"
    ]
    reason_labels = {
        "quality_issue": "Quality Issue",
        "size_issue": "Size Didn't Fit",
        "color_mismatch": "Color Mismatch",
        "not_as_described": "Different from Image",
        "changed_mind": "Changed My Mind",
        "wrong_item_received": "Wrong Item Received",
        "other": "Other",
    }
    selected_reason = st.selectbox(
        "Select reason",
        reason_options,
        format_func=lambda x: reason_labels.get(x, x),
    )
    detail = st.text_area("Tell us more (optional)", max_chars=500)

    if st.button("Start Return", type="primary"):
        with st.spinner("Connecting you with our AI assistant..."):
            try:
                resp = httpx.post(
                    f"{API_BASE}/returns/initiate",
                    json={
                        "user_id": user_id,
                        "order_id": st.session_state.return_order_id,
                        "item_id": st.session_state.return_item_id,
                        "return_reason": selected_reason,
                        "return_reason_detail": detail,
                    },
                    timeout=180,
                )
                result = resp.json()
                st.session_state.active_return_id = result["return_id"]
                st.session_state.return_initiated = True
                st.session_state.chat_history.append({
                    "sender": "ai",
                    "message_text": result["ai_message"],
                    "options": result.get("options"),
                })
                if result.get("pipeline_log"):
                    st.session_state.pipeline_log = result["pipeline_log"]
                if result.get("decision"):
                    st.session_state.return_result = result
                st.rerun()
            except Exception as e:
                st.error(f"Failed to initiate return: {e}")

# Step 2: Chat conversation
if st.session_state.return_initiated or st.session_state.get("active_return_id"):
    render_chat_history(st.session_state.chat_history)

    # Show decision if available
    if st.session_state.return_result and st.session_state.return_result.get("decision"):
        render_decision_card(st.session_state.return_result)
        if st.button("Start New Return"):
            for key in ["return_item", "return_order_id", "return_item_id",
                        "active_return_id", "return_initiated", "return_result", "chat_history",
                        "pipeline_log"]:
                st.session_state.pop(key, None)
            st.rerun()
    else:
        # Chat input
        user_input = st.chat_input("Type your message...")
        if user_input:
            st.session_state.chat_history.append({
                "sender": "user",
                "message_text": user_input,
            })
            with st.spinner("AI is thinking..."):
                try:
                    resp = httpx.post(
                        f"{API_BASE}/returns/{st.session_state.active_return_id}/message",
                        json={
                            "return_id": st.session_state.active_return_id,
                            "user_message": user_input,
                        },
                        timeout=180,
                    )
                    result = resp.json()
                    st.session_state.chat_history.append({
                        "sender": "ai",
                        "message_text": result["ai_message"],
                        "options": result.get("options"),
                    })
                    if result.get("pipeline_log"):
                        st.session_state.pipeline_log = result["pipeline_log"]
                    if result.get("decision"):
                        st.session_state.return_result = result
                    st.rerun()
                except Exception as e:
                    st.error(f"Failed to send message: {e}")
