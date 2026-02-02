from backend.database import dict_from_row, dicts_from_rows


def get_product_details(conn, product_id: int):
    row = conn.execute(
        """
        SELECT p.*, pc.category_name, pc.avg_return_rate AS category_return_rate,
               pc.wardrobing_risk AS category_wardrobing_risk,
               pc.common_return_reasons AS category_return_reasons
        FROM products p
        JOIN product_categories pc ON p.category_id = pc.category_id
        WHERE p.product_id = ?
        """,
        (product_id,),
    ).fetchone()
    return dict_from_row(row)


def get_product_reviews(conn, product_id: int):
    rows = conn.execute(
        """
        SELECT rv.*, u.first_name, u.last_name, u.persona_type
        FROM reviews rv
        JOIN users u ON rv.user_id = u.user_id
        WHERE rv.product_id = ?
        ORDER BY rv.review_date DESC
        """,
        (product_id,),
    ).fetchall()
    return dicts_from_rows(rows)


def get_similar_products(conn, product_id: int):
    rows = conn.execute(
        """
        SELECT ps.*, p1.product_name AS product_1_name, p2.product_name AS product_2_name
        FROM product_similarities ps
        JOIN products p1 ON ps.product_id_1 = p1.product_id
        JOIN products p2 ON ps.product_id_2 = p2.product_id
        WHERE ps.product_id_1 = ? OR ps.product_id_2 = ?
        """,
        (product_id, product_id),
    ).fetchall()
    return dicts_from_rows(rows)


def get_category_return_rate(conn, category_id: int):
    row = conn.execute(
        "SELECT * FROM product_categories WHERE category_id = ?",
        (category_id,),
    ).fetchone()
    return dict_from_row(row)
