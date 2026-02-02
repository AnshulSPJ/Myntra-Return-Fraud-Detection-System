import streamlit as st
import httpx
from frontend.components.sidebar import render_sidebar, API_BASE
from frontend.components.order_card import render_order_card

st.set_page_config(page_title="My Orders - Myntra", page_icon="📦", layout="wide")
user_id = render_sidebar()

st.title("📦 My Orders")

if not user_id:
    st.info("Please select a user from the sidebar.")
    st.stop()

# Fetch orders
try:
    resp = httpx.get(f"{API_BASE}/orders/user/{user_id}", timeout=10)
    orders = resp.json()
except Exception as e:
    st.error(f"Failed to load orders: {e}")
    st.stop()

if not orders:
    st.info("No orders found for this user.")
    st.stop()

st.markdown(f"Showing **{len(orders)}** orders")
st.markdown("---")


def handle_return_click(order_id, item_id, item):
    st.session_state.return_order_id = order_id
    st.session_state.return_item_id = item_id
    st.session_state.return_item = item
    st.session_state.return_initiated = False
    st.session_state.chat_history = []
    st.session_state.return_result = None


for order in orders:
    render_order_card(order, on_return_click=handle_return_click)

# Check if a return was just clicked
if st.session_state.get("return_item"):
    item = st.session_state.return_item
    st.success(
        f"Ready to return: **{item.get('product_name', '')}** "
        f"(Rs. {item.get('final_price', 0):,.0f}). "
        f"Go to the **Return Chat** page to proceed."
    )
    st.page_link("pages/2_Return_Chat.py", label="Go to Return Chat →", icon="💬")
