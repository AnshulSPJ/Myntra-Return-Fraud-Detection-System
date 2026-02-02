from backend.database import dict_from_row, dicts_from_rows


def get_user_sessions(conn, user_id: int):
    rows = conn.execute(
        """
        SELECT * FROM browsing_sessions
        WHERE user_id = ?
        ORDER BY session_start DESC
        """,
        (user_id,),
    ).fetchall()
    return dicts_from_rows(rows)


def get_session_events(conn, session_id: int):
    rows = conn.execute(
        """
        SELECT be.*, p.product_name
        FROM browsing_events be
        LEFT JOIN products p ON be.product_id = p.product_id
        WHERE be.session_id = ?
        ORDER BY be.event_timestamp
        """,
        (session_id,),
    ).fetchall()
    return dicts_from_rows(rows)


def get_purchase_session_events(conn, user_id: int, order_id: int):
    """Get browsing events from the session that led to a specific order."""
    order = conn.execute(
        "SELECT order_date FROM orders WHERE order_id = ?", (order_id,)
    ).fetchone()
    if not order:
        return []

    sessions = conn.execute(
        """
        SELECT * FROM browsing_sessions
        WHERE user_id = ? AND is_purchase_session = 1
        ORDER BY ABS(julianday(session_start) - julianday(?))
        LIMIT 1
        """,
        (user_id, order["order_date"]),
    ).fetchone()

    if not sessions:
        return []

    return get_session_events(conn, sessions["session_id"])
