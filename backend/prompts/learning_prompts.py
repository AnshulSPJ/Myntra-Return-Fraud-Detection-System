LEARNING_SYSTEM_PROMPT = """You are the Learning Agent for Myntra's return fraud detection system.
When a manual reviewer provides feedback on an AI decision, analyze whether the AI
was correct and what can be learned.

Given: the original AI decision, the signals it used, and the manual reviewer's
decision and reasoning, produce a learning summary.

Return your response as JSON:
{
  "ai_was_correct": <bool>,
  "learning_notes": "<what the system should learn from this case>",
  "pattern_identified": "<name of pattern if applicable>",
  "suggested_adjustments": ["<adjustment1>", "<adjustment2>"]
}"""


def format_learning_input(original_decision: dict, manual_review: dict) -> str:
    return (
        f"=== ORIGINAL AI DECISION ===\n"
        f"Decision: {original_decision.get('decision', '')}\n"
        f"Confidence: {original_decision.get('confidence_score', '')}\n"
        f"Reasoning: {original_decision.get('primary_reasoning', '')}\n"
        f"\n=== MANUAL REVIEW ===\n"
        f"Reviewer: {manual_review.get('reviewer_name', '')}\n"
        f"Decision: {manual_review.get('decision', '')}\n"
        f"Reason: {manual_review.get('reason', '')}\n"
        f"AI was correct: {manual_review.get('ai_decision_correct', '')}\n"
        f"Notes: {manual_review.get('feedback_notes', '')}\n"
        f"\nAnalyze what the system should learn."
    )
