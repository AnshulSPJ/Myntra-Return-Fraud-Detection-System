from backend.services import (
    user_service, product_service, order_service,
    browsing_service, return_service,
)


class ContextAgent:
    """Assembles all relevant context from the database. No LLM call."""

    def assemble_context(self, conn, user_id: int, order_id: int, item_id: int,
                          return_reason: str = "", return_reason_detail: str = "") -> dict:
        user_profile = user_service.get_user_profile(conn, user_id)
        trust_score = user_service.get_user_trust_score(conn, user_id)
        current_order = order_service.get_order_detail(conn, order_id)
        current_item = order_service.get_item_detail(conn, item_id)

        product_id = current_item.get("product_id") if current_item else None
        product_details = product_service.get_product_details(conn, product_id) if product_id else {}
        product_reviews = product_service.get_product_reviews(conn, product_id) if product_id else []
        similar_products = product_service.get_similar_products(conn, product_id) if product_id else []
        category_id = current_item.get("category_id") if current_item else (
            product_details.get("category_id") if product_details else None
        )
        category_data = product_service.get_category_return_rate(conn, category_id) if category_id else {}

        return_history = user_service.get_user_return_history(conn, user_id)
        user_reviews = user_service.get_user_reviews(conn, user_id)
        regional_data = user_service.get_regional_patterns(conn, user_id)

        order_date = current_order.get("order_date", "") if current_order else ""
        nearby_events = return_service.get_nearby_events(conn, order_date) if order_date else []

        browsing_sessions = browsing_service.get_user_sessions(conn, user_id)
        browsing_events = browsing_service.get_purchase_session_events(conn, user_id, order_id)

        delivery_date = current_order.get("delivery_date", "") if current_order else ""
        days_since_delivery = 0
        if delivery_date:
            from datetime import datetime
            try:
                delivered = datetime.fromisoformat(delivery_date)
                days_since_delivery = (datetime.now() - delivered).days
            except (ValueError, TypeError):
                pass

        return {
            "user_profile": user_profile or {},
            "trust_score": trust_score or {},
            "current_order": current_order or {},
            "current_item": current_item or {},
            "product_details": product_details or {},
            "product_reviews": product_reviews,
            "similar_products": similar_products,
            "category_data": category_data or {},
            "return_history": return_history,
            "user_reviews": user_reviews,
            "regional_data": regional_data or {},
            "nearby_events": nearby_events,
            "browsing_sessions": browsing_sessions,
            "browsing_events": browsing_events,
            "return_reason": return_reason,
            "return_reason_detail": return_reason_detail,
            "days_since_delivery": days_since_delivery,
        }
