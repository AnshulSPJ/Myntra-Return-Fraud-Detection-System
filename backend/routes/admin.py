from fastapi import APIRouter
from backend.database import get_db
from backend.models.schemas import ManualReviewRequest
from backend.services import analytics_service, return_service
from backend.agents.learning_agent import LearningAgent

router = APIRouter(prefix="/api/admin", tags=["admin"])


@router.get("/dashboard")
def get_dashboard():
    with get_db() as conn:
        return analytics_service.get_dashboard_stats(conn)


@router.get("/decisions")
def get_all_decisions():
    with get_db() as conn:
        return analytics_service.get_all_decisions(conn)


@router.get("/escalated")
def get_escalated():
    with get_db() as conn:
        return analytics_service.get_escalated_returns(conn)


@router.get("/return-analysis")
def get_return_analysis():
    with get_db() as conn:
        return analytics_service.get_return_analysis_view(conn)


@router.post("/review")
def submit_manual_review(req: ManualReviewRequest):
    with get_db() as conn:
        # Get the AI decision for this return
        decisions = conn.execute(
            "SELECT * FROM ai_decisions WHERE return_id = ? ORDER BY created_at DESC LIMIT 1",
            (req.return_id,),
        ).fetchone()
        decision_id = dict(decisions)["decision_id"] if decisions else None

        return_service.save_manual_review(
            conn, req.return_id, decision_id,
            req.reviewer_name, req.decision,
            req.reason, req.ai_decision_correct, req.feedback_notes
        )

        # Learning Agent processes the feedback
        if decisions:
            learning_agent = LearningAgent()
            learning_result = learning_agent.process_feedback(
                dict(decisions),
                {
                    "reviewer_name": req.reviewer_name,
                    "decision": req.decision,
                    "reason": req.reason,
                    "ai_decision_correct": req.ai_decision_correct,
                    "feedback_notes": req.feedback_notes,
                }
            )
            return {"status": "reviewed", "learning": learning_result}

        return {"status": "reviewed"}
