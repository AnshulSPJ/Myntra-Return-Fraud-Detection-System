from backend.database import dict_from_row, dicts_from_rows


def get_all_users(conn):
    rows = conn.execute(
        "SELECT user_id, first_name, last_name, email, persona_type, city, state "
        "FROM users ORDER BY user_id"
    ).fetchall()
    return dicts_from_rows(rows)


def get_user_profile(conn, user_id: int):
    row = conn.execute(
        """
        SELECT u.*, rp.tier, rp.avg_fraud_rate, rp.avg_return_rate,
               rp.cod_fraud_rate, rp.primary_fraud_type
        FROM users u
        LEFT JOIN regional_patterns rp ON u.region_id = rp.region_id
        WHERE u.user_id = ?
        """,
        (user_id,),
    ).fetchone()
    return dict_from_row(row)


def get_user_trust_score(conn, user_id: int):
    row = conn.execute(
        "SELECT * FROM user_trust_scores WHERE user_id = ? ORDER BY calculated_at DESC LIMIT 1",
        (user_id,),
    ).fetchone()
    return dict_from_row(row)


def get_user_return_history(conn, user_id: int):
    rows = conn.execute(
        """
        SELECT r.*, p.product_name, p.category_id, pc.category_name,
               oi.final_price, ec.event_name
        FROM returns r
        JOIN order_items oi ON r.item_id = oi.item_id
        JOIN products p ON oi.product_id = p.product_id
        JOIN product_categories pc ON p.category_id = pc.category_id
        LEFT JOIN events_calendar ec ON r.nearby_event_id = ec.event_id
        WHERE r.user_id = ?
        ORDER BY r.return_requested_at DESC
        """,
        (user_id,),
    ).fetchall()
    return dicts_from_rows(rows)


def get_user_reviews(conn, user_id: int):
    rows = conn.execute(
        """
        SELECT rv.*, p.product_name, p.category_id
        FROM reviews rv
        JOIN products p ON rv.product_id = p.product_id
        WHERE rv.user_id = ?
        ORDER BY rv.review_date DESC
        """,
        (user_id,),
    ).fetchall()
    return dicts_from_rows(rows)


def get_user_summary(conn, user_id: int):
    row = conn.execute(
        "SELECT * FROM vw_user_return_summary WHERE user_id = ?",
        (user_id,),
    ).fetchone()
    return dict_from_row(row)


def get_regional_patterns(conn, user_id: int):
    row = conn.execute(
        """
        SELECT rp.* FROM regional_patterns rp
        JOIN users u ON u.region_id = rp.region_id
        WHERE u.user_id = ?
        """,
        (user_id,),
    ).fetchone()
    return dict_from_row(row)
