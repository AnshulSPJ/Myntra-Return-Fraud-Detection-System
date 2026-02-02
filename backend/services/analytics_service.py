from backend.database import dict_from_row, dicts_from_rows


def get_dashboard_stats(conn):
    total = conn.execute("SELECT COUNT(*) FROM returns").fetchone()[0]
    approved = conn.execute(
        "SELECT COUNT(*) FROM returns WHERE ai_decision = 'approve'"
    ).fetchone()[0]
    escalated = conn.execute(
        "SELECT COUNT(*) FROM returns WHERE ai_decision = 'escalate'"
    ).fetchone()[0]
    avg_conf = conn.execute(
        "SELECT AVG(ai_confidence_score) FROM returns WHERE ai_confidence_score IS NOT NULL"
    ).fetchone()[0]

    by_persona = conn.execute(
        """
        SELECT u.persona_type, COUNT(*) as count
        FROM returns r JOIN users u ON r.user_id = u.user_id
        GROUP BY u.persona_type
        """
    ).fetchall()

    by_decision = conn.execute(
        """
        SELECT ai_decision, COUNT(*) as count
        FROM returns WHERE ai_decision IS NOT NULL
        GROUP BY ai_decision
        """
    ).fetchall()

    return {
        "total_returns": total,
        "approval_rate": round(approved / total * 100, 1) if total else 0,
        "escalation_rate": round(escalated / total * 100, 1) if total else 0,
        "avg_confidence": round((avg_conf or 0) * 100, 1),
        "returns_by_persona": {r["persona_type"]: r["count"] for r in by_persona},
        "returns_by_decision": {r["ai_decision"]: r["count"] for r in by_decision},
    }


def get_all_decisions(conn):
    rows = conn.execute(
        """
        SELECT ad.*, r.return_number, r.return_reason,
               u.first_name || ' ' || u.last_name AS customer_name,
               u.persona_type, p.product_name, oi.final_price
        FROM ai_decisions ad
        JOIN returns r ON ad.return_id = r.return_id
        JOIN users u ON r.user_id = u.user_id
        JOIN order_items oi ON r.item_id = oi.item_id
        JOIN products p ON oi.product_id = p.product_id
        ORDER BY ad.created_at DESC
        """
    ).fetchall()
    return dicts_from_rows(rows)


def get_escalated_returns(conn):
    rows = conn.execute(
        """
        SELECT r.*, u.first_name || ' ' || u.last_name AS customer_name,
               u.persona_type, p.product_name, oi.final_price,
               pc.category_name, ec.event_name,
               ad.decision_id, ad.primary_reasoning, ad.confidence_score AS ai_confidence,
               ad.full_reasoning_chain
        FROM returns r
        JOIN users u ON r.user_id = u.user_id
        JOIN order_items oi ON r.item_id = oi.item_id
        JOIN products p ON oi.product_id = p.product_id
        JOIN product_categories pc ON p.category_id = pc.category_id
        LEFT JOIN events_calendar ec ON r.nearby_event_id = ec.event_id
        LEFT JOIN ai_decisions ad ON r.return_id = ad.return_id
        WHERE r.return_status = 'escalated'
            AND r.final_decision IS NULL
        ORDER BY r.return_requested_at DESC
        """
    ).fetchall()
    return dicts_from_rows(rows)


def get_return_analysis_view(conn):
    rows = conn.execute("SELECT * FROM vw_return_analysis").fetchall()
    return dicts_from_rows(rows)
