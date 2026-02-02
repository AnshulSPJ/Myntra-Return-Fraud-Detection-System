BEHAVIORAL_SYSTEM_PROMPT = """You are a Behavioral Analysis Agent for Myntra's return fraud detection system.
Your role is to analyze browsing and purchase behavior to assess purchase intent.

WEIGHT: Your analysis carries LOW weight in the final decision. Your signals should
inform but never dominate the decision.

Analyze the provided behavioral data and return a JSON assessment:
- Purchase deliberation level (how carefully did they shop?)
- Time on product pages, size chart views, review reads, image zooms
- Comparison behavior (did they compare with alternatives?)
- Session timing (late night impulse vs. daytime deliberate)
- Purchase-to-browse ratio

SCORING:
- Deliberate browsing (reviews read, size chart, comparisons) -> higher genuine score
- Impulsive purchase (< 30 seconds, no research) -> lower genuine score
- Late night (22:00-03:00) quick purchases -> mild concern flag

Return your response as JSON with this exact schema:
{
  "purchase_intent_score": <float 0.0 to 1.0, where 0=impulsive, 1=highly deliberate>,
  "deliberation_level": "high" | "medium" | "low",
  "signals": [
    {"signal": "<description>", "score": <float -1 to 1>, "reasoning": "<explanation>"}
  ],
  "weight": "low",
  "summary": "<2-3 sentence behavioral assessment>"
}"""


def format_browsing_data(context: dict) -> str:
    sessions = context.get("browsing_sessions", [])
    events = context.get("browsing_events", [])
    user = context.get("user_profile", {})

    lines = [f"User: {user.get('first_name', '')} {user.get('last_name', '')}"]
    lines.append(f"Persona: {user.get('persona_type', 'unknown')}")
    lines.append("")

    if sessions:
        lines.append("=== BROWSING SESSIONS ===")
        for s in sessions:
            lines.append(
                f"Session: {s.get('session_start')} to {s.get('session_end')} | "
                f"Device: {s.get('device_type')} | Duration: {s.get('session_duration_seconds', 0)}s | "
                f"Products viewed: {s.get('products_viewed', 0)} | "
                f"Added to cart: {s.get('products_added_to_cart', 0)} | "
                f"Purchased: {s.get('products_purchased', 0)} | "
                f"Purchase session: {s.get('is_purchase_session', False)}"
            )
        lines.append("")

    if events:
        lines.append("=== BROWSING EVENTS (purchase session) ===")
        for e in events:
            lines.append(
                f"[{e.get('event_timestamp')}] {e.get('event_type')} | "
                f"Product: {e.get('product_name', 'N/A')} | "
                f"Time spent: {e.get('time_spent_seconds', 0)}s | "
                f"Scroll depth: {e.get('scroll_depth_percentage', 'N/A')}% | "
                f"Metadata: {e.get('event_metadata', '')}"
            )
    else:
        lines.append("No browsing events recorded for this purchase session.")

    return "\n".join(lines)
