from backend.database import dict_from_row, dicts_from_rows


def get_user_orders(conn, user_id: int):
    rows = conn.execute(
        """
        SELECT o.*, ec.event_name AS nearby_event
        FROM orders o
        LEFT JOIN events_calendar ec ON o.nearby_event_id = ec.event_id
        WHERE o.user_id = ?
        ORDER BY o.order_date DESC
        """,
        (user_id,),
    ).fetchall()
    orders = dicts_from_rows(rows)
    for order in orders:
        order["items"] = get_order_items(conn, order["order_id"])
    return orders


def get_order_detail(conn, order_id: int):
    row = conn.execute(
        """
        SELECT o.*, ec.event_name AS nearby_event
        FROM orders o
        LEFT JOIN events_calendar ec ON o.nearby_event_id = ec.event_id
        WHERE o.order_id = ?
        """,
        (order_id,),
    ).fetchone()
    order = dict_from_row(row)
    if order:
        order["items"] = get_order_items(conn, order_id)
    return order


def get_order_items(conn, order_id: int):
    rows = conn.execute(
        """
        SELECT oi.*, p.product_name, p.brand, p.sku, p.mrp, p.selling_price,
               p.avg_rating, p.wardrobing_risk_score, p.is_occasion_wear,
               pc.category_name
        FROM order_items oi
        JOIN products p ON oi.product_id = p.product_id
        JOIN product_categories pc ON p.category_id = pc.category_id
        WHERE oi.order_id = ?
        """,
        (order_id,),
    ).fetchall()
    return dicts_from_rows(rows)


def get_item_detail(conn, item_id: int):
    row = conn.execute(
        """
        SELECT oi.*, p.product_name, p.brand, p.sku, p.product_id,
               p.wardrobing_risk_score, p.is_occasion_wear, p.is_high_value,
               p.avg_rating, p.total_reviews, p.return_rate,
               p.common_return_reason, p.quality_complaint_count,
               pc.category_name, pc.avg_return_rate AS category_return_rate
        FROM order_items oi
        JOIN products p ON oi.product_id = p.product_id
        JOIN product_categories pc ON p.category_id = pc.category_id
        WHERE oi.item_id = ?
        """,
        (item_id,),
    ).fetchone()
    return dict_from_row(row)
