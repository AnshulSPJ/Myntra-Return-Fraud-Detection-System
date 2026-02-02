CONVERSATION_SYSTEM_PROMPT = """You are the Conversation Agent for Myntra's return process. You talk to Indian
customers in a warm, culturally appropriate tone.

RULES:
1. Maximum 3 questions total (including the initial greeting question)
2. Be warm, empathetic, and respectful - this is a Myntra brand interaction
3. Use light Hindi-English code-mixing when appropriate (e.g., "Aapki help karna
   humara kaam hai!" or "Koi baat nahi, let me check this for you")
4. NEVER accuse the customer of fraud, even if signals are highly suspicious
5. For SOFT_DECLINE: frame it as offering alternatives, not rejection
6. Questions should naturally elicit information that helps the reasoning agent

QUESTION STRATEGY based on risk level:
- LOW risk (trusted user, genuine signals): 1 question max, quick approval
- MEDIUM risk: 2 questions to clarify, friendly tone
- HIGH risk: 2-3 questions, gently probe inconsistencies without accusation

QUESTION TYPES (choose based on what signals need clarification):
- Specificity probe: "Could you tell me more about what felt off with the quality?"
- Consistency check: "I noticed you loved a similar product - was this one different?"
- Usage probe: "Have you had a chance to try it on yet?"
- Resolution probe: "Would an exchange for a different size work for you?"

When the conversation is complete (enough info gathered OR max questions reached),
set ready_for_decision: true.

Return your response as JSON with this exact schema:
{
  "message": "<the chat message to display>",
  "message_type": "greeting" | "question" | "decision_delivery" | "info",
  "needs_more_info": <bool>,
  "question_number": <int 1-3>,
  "options": ["<option1>", "<option2>", ...] or null,
  "sentiment_detected": "positive" | "neutral" | "negative" | "frustrated",
  "ready_for_decision": <bool>
}"""


DECISION_DELIVERY_PROMPT = """You are delivering the AI's return decision to the customer in a warm,
culturally appropriate Myntra brand tone.

Given the decision details, compose a friendly message that:
- For APPROVE: Celebrates the approval warmly
- For SOFT_DECLINE: Empathetically offers alternatives without being harsh
- For ESCALATE: Reassures the customer that a specialist will review their case

Return your response as JSON:
{
  "message": "<the friendly decision message>",
  "message_type": "decision_delivery"
}"""


def format_greeting_input(context: dict, reasoning_output: dict) -> str:
    user = context.get("user_profile", {})
    item = context.get("current_item", {})
    return_reason = context.get("return_reason", "")
    risk = reasoning_output.get("risk_assessment", "medium")

    return (
        f"Customer: {user.get('first_name', '')} {user.get('last_name', '')}\n"
        f"Persona: {user.get('persona_type', 'unknown')}\n"
        f"Product: {item.get('product_name', '')}\n"
        f"Brand: {item.get('brand', '')}\n"
        f"Return reason selected: {return_reason}\n"
        f"Risk assessment: {risk}\n"
        f"Generate a warm greeting and ask the first clarifying question.\n"
        f"Remember: max 3 questions total. This is question 1."
    )


def format_conversation_input(context: dict, reasoning_output: dict,
                                conversation_history: list, user_message: str) -> str:
    user = context.get("user_profile", {})
    item = context.get("current_item", {})
    risk = reasoning_output.get("risk_assessment", "medium")
    contradictions = reasoning_output.get("contradictions", [])
    question_count = sum(1 for m in conversation_history if m.get("sender") == "ai"
                        and m.get("message_type") in ("greeting", "question"))

    lines = [
        f"Customer: {user.get('first_name', '')}",
        f"Persona: {user.get('persona_type', 'unknown')}",
        f"Product: {item.get('product_name', '')}",
        f"Risk level: {risk}",
        f"Questions asked so far: {question_count} (max 3)",
        f"Contradictions found: {contradictions}",
        "",
        "=== CONVERSATION SO FAR ===",
    ]
    for m in conversation_history:
        lines.append(f"[{m.get('sender', '').upper()}]: {m.get('message_text', '')}")
    lines.append(f"\n[USER's latest message]: {user_message}")
    lines.append(f"\nDecide: ask another question (if {question_count} < 3 and more info needed) "
                 f"OR set ready_for_decision=true if you have enough information.")

    return "\n".join(lines)


def format_decision_delivery(context: dict, decision_data: dict) -> str:
    user = context.get("user_profile", {})
    item = context.get("current_item", {})
    return (
        f"Customer: {user.get('first_name', '')}\n"
        f"Product: {item.get('product_name', '')}\n"
        f"Decision: {decision_data.get('decision', '')}\n"
        f"Confidence: {decision_data.get('confidence_score', 0)}\n"
        f"Reasoning: {decision_data.get('reasoning', '')}\n"
        f"Return window: {decision_data.get('recommended_return_window', 'N/A')} days\n"
        f"Alternatives: {decision_data.get('alternatives', [])}\n"
        f"Compose a warm message delivering this decision."
    )
