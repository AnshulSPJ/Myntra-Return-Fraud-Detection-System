import streamlit as st
from datetime import datetime, date


def render_order_card(order: dict, on_return_click=None):
    """Render a single order card with items and return buttons."""
    with st.container(border=True):
        col1, col2, col3 = st.columns([2, 1, 1])
        with col1:
            st.markdown(f"**Order #{order.get('order_number', '')}**")
            st.caption(f"Ordered: {order.get('order_date', '')[:10]}")
        with col2:
            st.markdown(f"**Rs. {order.get('total_amount', 0):,.0f}**")
            st.caption(f"Status: {order.get('order_status', '').upper()}")
        with col3:
            deadline = order.get("return_deadline", "")
            if deadline:
                try:
                    dl = date.fromisoformat(str(deadline)[:10])
                    days_left = (dl - date.today()).days
                    if days_left > 0:
                        st.caption(f"Return by: {deadline}")
                        st.caption(f"({days_left} days left)")
                    else:
                        st.caption("Return window expired")
                except (ValueError, TypeError):
                    st.caption(f"Return by: {deadline}")

            event = order.get("nearby_event")
            if event:
                st.caption(f"Event: {event}")

        items = order.get("items", [])
        for item in items:
            with st.container():
                c1, c2, c3 = st.columns([3, 1, 1])
                with c1:
                    st.write(f"**{item.get('product_name', '')}**")
                    st.caption(
                        f"{item.get('brand', '')} | Size: {item.get('size', 'N/A')} | "
                        f"{item.get('category_name', '')}"
                    )
                with c2:
                    st.write(f"Rs. {item.get('final_price', 0):,.0f}")
                    st.caption(f"Status: {item.get('item_status', '')}")
                with c3:
                    is_returnable = (
                        order.get("order_status") == "delivered"
                        and item.get("item_status") in ("delivered", "ordered")
                    )
                    if is_returnable and on_return_click:
                        if st.button(
                            "Return",
                            key=f"return_{order['order_id']}_{item['item_id']}",
                            type="primary",
                        ):
                            on_return_click(order["order_id"], item["item_id"], item)
