import json
from datetime import datetime
from backend.database import dict_from_row, dicts_from_rows


def create_return(conn, user_id: int, order_id: int, item_id: int,
                  return_reason: str, return_reason_detail: str):
    order = conn.execute(
        "SELECT delivery_date, return_window_days FROM orders WHERE order_id = ?",
        (order_id,),
    ).fetchone()

    delivery_date = order["delivery_date"] if order else None
    days_since = 0
    if delivery_date:
        delivered = datetime.fromisoformat(delivery_date)
        days_since = (datetime.now() - delivered).days

    nearby_event = conn.execute(
        """
        SELECT event_id FROM events_calendar
        WHERE date('now') BETWEEN date(start_date, '-7 days') AND date(end_date, '+7 days')
        ORDER BY wardrobing_risk_multiplier DESC LIMIT 1
        """
    ).fetchone()

    return_number = f"RET{datetime.now().strftime('%Y%m%d%H%M%S%f')}"
    is_near_deadline = False
    if order and order["return_window_days"]:
        is_near_deadline = days_since >= (order["return_window_days"] - 5)

    cursor = conn.execute(
        """
        INSERT INTO returns (return_number, order_id, item_id, user_id,
            return_requested_at, return_reason, return_reason_detail,
            days_since_delivery, is_near_deadline, return_status, nearby_event_id)
        VALUES (?, ?, ?, ?, datetime('now'), ?, ?, ?, ?, 'pending', ?)
        """,
        (return_number, order_id, item_id, user_id,
         return_reason, return_reason_detail, days_since,
         is_near_deadline, nearby_event["event_id"] if nearby_event else None),
    )
    conn.commit()
    return cursor.lastrowid


def save_conversation_message(conn, return_id: int, sender: str, message: str,
                               message_type: str, options: list = None,
                               option_selected: str = None,
                               sentiment: str = None):
    seq = conn.execute(
        "SELECT COALESCE(MAX(message_sequence), 0) + 1 FROM return_conversations WHERE return_id = ?",
        (return_id,),
    ).fetchone()[0]

    conn.execute(
        """
        INSERT INTO return_conversations (return_id, message_sequence, sender,
            message_text, message_type, options_presented, option_selected,
            sentiment_detected, timestamp)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, datetime('now'))
        """,
        (return_id, seq, sender, message, message_type,
         json.dumps(options) if options else None,
         option_selected, sentiment),
    )
    conn.commit()


def get_conversation_history(conn, return_id: int):
    rows = conn.execute(
        """
        SELECT * FROM return_conversations
        WHERE return_id = ?
        ORDER BY message_sequence
        """,
        (return_id,),
    ).fetchall()
    return dicts_from_rows(rows)


def save_fraud_signals(conn, return_id: int, signals: list):
    for s in signals:
        conn.execute(
            """
            INSERT INTO fraud_signals (return_id, signal_type, signal_category,
                signal_weight, signal_value, signal_score, reasoning)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (return_id, s["type"], s["category"], s["weight"],
             s["value"] if "value" in s else s.get("signal", ""),
             s["score"], s["reasoning"]),
        )
    conn.commit()


def save_ai_decision(conn, return_id: int, decision_data: dict):
    cursor = conn.execute(
        """
        INSERT INTO ai_decisions (return_id, decision, confidence_score,
            total_positive_score, total_negative_score, net_score,
            recommended_future_window, primary_reasoning,
            full_reasoning_chain, alternatives_offered, processing_time_ms)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (return_id, decision_data["decision"], decision_data["confidence_score"],
         decision_data.get("total_positive_score", 0),
         decision_data.get("total_negative_score", 0),
         decision_data.get("net_score", 0),
         decision_data.get("recommended_return_window"),
         decision_data["reasoning"],
         json.dumps(decision_data.get("reasoning_chain", {})),
         json.dumps(decision_data.get("alternatives")) if decision_data.get("alternatives") else None,
         decision_data.get("processing_time_ms")),
    )
    conn.commit()

    # Update the returns table
    conn.execute(
        """
        UPDATE returns SET ai_decision = ?, ai_confidence_score = ?,
            ai_decision_at = datetime('now'), return_status = ?,
            updated_at = datetime('now')
        WHERE return_id = ?
        """,
        (decision_data["decision"], decision_data["confidence_score"],
         "approved" if decision_data["decision"] == "approve" else
         "escalated" if decision_data["decision"] == "escalate" else "pending",
         return_id),
    )
    conn.commit()
    return cursor.lastrowid


def get_return_detail(conn, return_id: int):
    row = conn.execute(
        """
        SELECT r.*, p.product_name, p.brand, oi.final_price,
               pc.category_name, ec.event_name,
               u.first_name, u.last_name, u.persona_type
        FROM returns r
        JOIN order_items oi ON r.item_id = oi.item_id
        JOIN products p ON oi.product_id = p.product_id
        JOIN product_categories pc ON p.category_id = pc.category_id
        JOIN users u ON r.user_id = u.user_id
        LEFT JOIN events_calendar ec ON r.nearby_event_id = ec.event_id
        WHERE r.return_id = ?
        """,
        (return_id,),
    ).fetchone()
    return dict_from_row(row)


def get_user_returns(conn, user_id: int):
    rows = conn.execute(
        """
        SELECT r.*, p.product_name, oi.final_price, pc.category_name
        FROM returns r
        JOIN order_items oi ON r.item_id = oi.item_id
        JOIN products p ON oi.product_id = p.product_id
        JOIN product_categories pc ON p.category_id = pc.category_id
        WHERE r.user_id = ?
        ORDER BY r.return_requested_at DESC
        """,
        (user_id,),
    ).fetchall()
    return dicts_from_rows(rows)


def get_nearby_events(conn, reference_date: str):
    rows = conn.execute(
        """
        SELECT * FROM events_calendar
        WHERE date(?) BETWEEN date(start_date, '-7 days') AND date(end_date, '+7 days')
        ORDER BY wardrobing_risk_multiplier DESC
        """,
        (reference_date,),
    ).fetchall()
    return dicts_from_rows(rows)


def save_manual_review(conn, return_id: int, decision_id: int,
                        reviewer_name: str, decision: str,
                        reason: str, ai_correct: bool, notes: str):
    conn.execute(
        """
        INSERT INTO manual_reviews (return_id, decision_id, reviewer_id,
            reviewer_name, reviewer_role, review_started_at, review_completed_at,
            manual_decision, decision_reason, ai_decision_correct, feedback_notes)
        VALUES (?, ?, 'ADMIN', ?, 'fraud_analyst', datetime('now'), datetime('now'),
                ?, ?, ?, ?)
        """,
        (return_id, decision_id, reviewer_name, decision, reason, ai_correct, notes),
    )
    conn.execute(
        """
        UPDATE returns SET final_decision = ?, final_decision_by = 'manual_review',
            final_decision_at = datetime('now'), return_status = ?,
            updated_at = datetime('now')
        WHERE return_id = ?
        """,
        (decision, "completed", return_id),
    )
    conn.commit()
