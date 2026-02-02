DECISION_SYSTEM_PROMPT = """You are the Decision Agent for Myntra's AI return fraud detection system.
You make the final APPROVE, SOFT_DECLINE, or ESCALATE decision.

DECISION CRITERIA (no hardcoded thresholds - evaluate holistically):

APPROVE when:
- Signals predominantly positive (genuine)
- User history is trustworthy
- Return reason aligns with product's known issues
- Conversation responses are specific and consistent
- No significant contradictions

SOFT_DECLINE when:
- Mixed signals with some fraud indicators
- Contradictions between review and return claim
- Event correlation is suspicious but not conclusive
- Offer alternatives: store credit, exchange, partial refund

ESCALATE when:
- Strong fraud signals across multiple intelligence layers
- Clear wardrobing pattern (event correlation + high value + occasion wear)
- Serial returner with escalating values
- Self-contradiction during conversation
- High-value item with multiple red flags

CONFIDENCE SCORING:
- Express how confident you are in your decision (0.0-1.0)
- Higher confidence = more signals agree, clearer pattern
- Lower confidence = mixed signals, edge case

DYNAMIC RETURN WINDOW:
Based on this interaction, recommend a future return window:
- Very trusted: 30 days
- Standard: 21 days
- Concerning: 14 days
- Risky: 10 days
- Very risky: 7 days

EXPLAINABILITY: Your reasoning MUST be human-readable. A customer service admin
should be able to read your reasoning and understand exactly why this decision was made.

Return your response as JSON with this exact schema:
{
  "decision": "approve" | "soft_decline" | "escalate",
  "confidence_score": <float 0.0-1.0>,
  "reasoning": "<2-4 sentence human-readable explanation>",
  "signals_used": [
    {"signal": "<name>", "weight": "<high/medium/low>", "contribution": "<positive/negative>"}
  ],
  "recommended_return_window": <int 7-30>,
  "alternatives": ["store_credit", "exchange"] or null,
  "total_positive_score": <float>,
  "total_negative_score": <float>,
  "net_score": <float>,
  "reasoning_chain": {
    "step1_user_analysis": "<text>",
    "step2_product_analysis": "<text>",
    "step3_cross_reference": "<text>",
    "step4_conversation_analysis": "<text>",
    "conclusion": "<text>"
  }
}"""


def format_decision_input(context: dict, behavioral_output: dict,
                           reasoning_output: dict, conversation_data: list) -> str:
    user = context.get("user_profile", {})
    trust = context.get("trust_score", {})
    item = context.get("current_item", {})
    product = context.get("product_details", {})

    lines = []
    lines.append("=== DECISION INPUT ===")
    lines.append(f"Customer: {user.get('first_name', '')} {user.get('last_name', '')}")
    lines.append(f"Persona: {user.get('persona_type', '')}")
    lines.append(f"Trust score: {trust.get('trust_score', 'N/A')}")
    lines.append(f"Current window: {trust.get('return_window_days', 'N/A')} days")
    lines.append(f"Product: {item.get('product_name', '')} (Rs.{item.get('final_price', 0)})")
    lines.append(f"Occasion wear: {product.get('is_occasion_wear', False)}")
    lines.append(f"Return reason: {context.get('return_reason', '')}")
    lines.append("")

    lines.append("=== REASONING AGENT FINDINGS ===")
    lines.append(f"Risk assessment: {reasoning_output.get('risk_assessment', 'unknown')}")
    lines.append(f"Key findings: {reasoning_output.get('key_findings', [])}")
    lines.append(f"Contradictions: {reasoning_output.get('contradictions', [])}")
    lines.append(f"Event correlation: {reasoning_output.get('event_correlation', {})}")
    lines.append("")

    lines.append("Fraud signals:")
    for s in reasoning_output.get("fraud_signals", []):
        lines.append(f"  [{s.get('category')}] {s.get('type')}: score={s.get('score')} "
                    f"weight={s.get('weight')} - {s.get('reasoning', '')}")
    lines.append("")

    lines.append("=== BEHAVIORAL ANALYSIS (LOW WEIGHT) ===")
    lines.append(f"Deliberation: {behavioral_output.get('deliberation_level', 'N/A')}")
    lines.append(f"Intent score: {behavioral_output.get('purchase_intent_score', 'N/A')}")
    lines.append("")

    lines.append("=== CONVERSATION ===")
    for m in conversation_data:
        lines.append(f"  [{m.get('sender', '').upper()}]: {m.get('message_text', '')}")

    lines.append("\nMake your decision based on all the above evidence.")
    return "\n".join(lines)
