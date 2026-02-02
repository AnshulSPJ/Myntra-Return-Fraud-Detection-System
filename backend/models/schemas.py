from pydantic import BaseModel
from typing import Optional


class ReturnInitiateRequest(BaseModel):
    user_id: int
    order_id: int
    item_id: int
    return_reason: str
    return_reason_detail: str = ""


class ChatMessageRequest(BaseModel):
    return_id: int
    user_message: str


class ManualReviewRequest(BaseModel):
    return_id: int
    reviewer_name: str
    decision: str
    reason: str
    ai_decision_correct: bool
    feedback_notes: str = ""


class ChatMessage(BaseModel):
    sender: str
    message: str
    message_type: Optional[str] = None
    options: Optional[list[str]] = None
    timestamp: Optional[str] = None


class ReturnResponse(BaseModel):
    return_id: int
    ai_message: str
    conversation_history: list[ChatMessage]
    decision: Optional[str] = None
    confidence: Optional[float] = None
    reasoning: Optional[str] = None
    return_window_days: Optional[int] = None
    alternatives: Optional[list[str]] = None
