REASONING_SYSTEM_PROMPT = """You are the Cross-Reference Reasoning Agent for Myntra's return fraud detection system.
You perform the deepest analysis by cross-referencing multiple data sources.

YOUR INTELLIGENCE LAYERS AND WEIGHTS:
1. User Intelligence (HIGH weight): purchase history, return rate, timing patterns,
   account age, review behavior, repurchase rate after returns
2. Product Intelligence (HIGH weight): product reviews from other customers,
   known quality complaints, category return baselines, wardrobing risk score
3. Cross-Reference Intelligence (MEDIUM weight): user's own reviews vs return claim,
   similar product purchase/return patterns, event correlation, user cluster matching
4. Browsing Intelligence (LOW weight): provided by Behavioral Agent output

FRAUD PATTERNS TO DETECT:
- Wardrobing: buy occasion/ethnic wear, use at event, return after event
- Review-Return Contradiction: positive review followed by quality-based return
- Event Correlation: returns spike after festivals (Diwali, weddings, etc.)
- Serial Returner: return rate > 30% with high-value occasion items
- Vague Complaints: generic "quality issue" without specifics on well-reviewed products

IMPORTANT: Do NOT use hardcoded thresholds. Evaluate each signal relative to:
- The product's own review distribution
- The user's own historical pattern
- The category's baseline return rate
- The regional fraud rate

Return your response as JSON with this exact schema:
{
  "fraud_signals": [
    {
      "type": "<signal_type_name>",
      "category": "user_history" | "product_data" | "cross_reference" | "browsing" | "timing",
      "weight": "high" | "medium" | "low",
      "score": <float -1.0 to 1.0, positive=genuine, negative=fraud>,
      "value": "<what was observed>",
      "reasoning": "<human-readable explanation>"
    }
  ],
  "risk_assessment": "low" | "medium" | "high" | "critical",
  "key_findings": ["<finding1>", "<finding2>"],
  "contradictions": ["<contradiction1>"] or [],
  "event_correlation": {"event_name": "<name or null>", "risk_multiplier": <float>, "analysis": "<text>"}
}"""


def format_reasoning_input(context: dict, behavioral_output: dict) -> str:
    user = context.get("user_profile", {})
    trust = context.get("trust_score", {})
    item = context.get("current_item", {})
    product = context.get("product_details", {})
    order = context.get("current_order", {})
    return_history = context.get("return_history", [])
    user_reviews = context.get("user_reviews", [])
    product_reviews = context.get("product_reviews", [])
    events = context.get("nearby_events", [])
    regional = context.get("regional_data", {})
    return_reason = context.get("return_reason", "")
    return_reason_detail = context.get("return_reason_detail", "")

    lines = []
    lines.append("=== USER PROFILE ===")
    lines.append(f"Name: {user.get('first_name', '')} {user.get('last_name', '')}")
    lines.append(f"Persona: {user.get('persona_type', 'unknown')}")
    lines.append(f"Account created: {user.get('account_created_at', 'N/A')}")
    lines.append(f"Lifetime orders: {user.get('lifetime_orders', 0)}")
    lines.append(f"Lifetime returns: {user.get('lifetime_returns', 0)}")
    lt_orders = user.get('lifetime_orders', 0)
    lt_returns = user.get('lifetime_returns', 0)
    rate = round(lt_returns / lt_orders * 100, 1) if lt_orders else 0
    lines.append(f"Return rate: {rate}%")
    lines.append(f"City: {user.get('city', '')} | Payment: {user.get('preferred_payment_method', '')}")
    lines.append(f"Region tier: {regional.get('tier', 'N/A')} | Regional fraud rate: {regional.get('avg_fraud_rate', 'N/A')}")
    lines.append("")

    if trust:
        lines.append("=== TRUST SCORE ===")
        lines.append(f"Score: {trust.get('trust_score', 'N/A')} | Window: {trust.get('return_window_days', 'N/A')} days")
        lines.append(f"Components: {trust.get('score_components', '')}")
        lines.append("")

    lines.append("=== CURRENT RETURN REQUEST ===")
    lines.append(f"Product: {item.get('product_name', '')} ({item.get('brand', '')})")
    lines.append(f"Category: {item.get('category_name', '')} | Price paid: Rs.{item.get('final_price', 0)}")
    lines.append(f"Occasion wear: {product.get('is_occasion_wear', False)} | High value: {product.get('is_high_value', False)}")
    lines.append(f"Product wardrobing risk: {product.get('wardrobing_risk_score', 'N/A')}")
    lines.append(f"Product avg rating: {product.get('avg_rating', 'N/A')} ({product.get('total_reviews', 0)} reviews)")
    lines.append(f"Product return rate: {product.get('return_rate', 'N/A')}")
    lines.append(f"Product quality complaints: {product.get('quality_complaint_count', 0)}")
    lines.append(f"Common return reasons: {product.get('common_return_reason', '')}")
    lines.append(f"Return reason: {return_reason}")
    lines.append(f"Detail: {return_reason_detail}")
    lines.append(f"Days since delivery: {context.get('days_since_delivery', 'N/A')}")
    lines.append("")

    if order:
        lines.append(f"Order date: {order.get('order_date', '')} | Delivered: {order.get('delivery_date', '')}")
        lines.append(f"Nearby event: {order.get('nearby_event', 'None')}")
        lines.append("")

    if events:
        lines.append("=== NEARBY EVENTS ===")
        for e in events:
            lines.append(f"{e.get('event_name', '')} ({e.get('event_type', '')}) "
                        f"| {e.get('start_date')} to {e.get('end_date')} "
                        f"| Wardrobing risk multiplier: {e.get('wardrobing_risk_multiplier', 1.0)}")
        lines.append("")

    if return_history:
        lines.append("=== RETURN HISTORY (recent) ===")
        for r in return_history[:5]:
            lines.append(f"  {r.get('product_name', '')} | Reason: {r.get('return_reason', '')} "
                        f"| Decision: {r.get('ai_decision', 'N/A')} | Event: {r.get('event_name', 'None')}")
        lines.append("")

    if user_reviews:
        lines.append("=== USER'S OWN REVIEWS ===")
        for rv in user_reviews:
            lines.append(f"  Product: {rv.get('product_name', '')} | Rating: {rv.get('rating', '')}/5")
            lines.append(f"  Review: {rv.get('review_text', '')[:200]}")
            lines.append(f"  Sentiment: {rv.get('sentiment_score', 'N/A')} | Quality mentioned: {rv.get('quality_mentioned', False)}")
            lines.append("")

    if product_reviews:
        lines.append("=== PRODUCT REVIEWS FROM OTHERS ===")
        for rv in product_reviews[:5]:
            lines.append(f"  {rv.get('first_name', '')} ({rv.get('persona_type', '')}): "
                        f"{rv.get('rating', '')}/5 - {(rv.get('review_text', '') or '')[:150]}")
        lines.append("")

    lines.append("=== BEHAVIORAL ANALYSIS (LOW WEIGHT) ===")
    lines.append(f"Deliberation: {behavioral_output.get('deliberation_level', 'N/A')}")
    lines.append(f"Intent score: {behavioral_output.get('purchase_intent_score', 'N/A')}")
    lines.append(f"Summary: {behavioral_output.get('summary', 'N/A')}")

    return "\n".join(lines)
