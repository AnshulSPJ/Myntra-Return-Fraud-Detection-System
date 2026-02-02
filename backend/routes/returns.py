import traceback
from fastapi import APIRouter, HTTPException
from backend.database import get_db
from backend.models.schemas import ReturnInitiateRequest, ChatMessageRequest
from backend.agents.orchestrator import ReturnOrchestrator
from backend.services import return_service

router = APIRouter(prefix="/api/returns", tags=["returns"])

# Store active orchestrators per return_id (in-memory for MVP)
_active_orchestrators: dict[int, ReturnOrchestrator] = {}


@router.post("/initiate")
def initiate_return(req: ReturnInitiateRequest):
    try:
        orchestrator = ReturnOrchestrator()
        result = orchestrator.initiate_return(
            req.user_id, req.order_id, req.item_id,
            req.return_reason, req.return_reason_detail
        )
        # Keep orchestrator alive for follow-up messages
        _active_orchestrators[result["return_id"]] = orchestrator
        return result
    except Exception as e:
        print(f"[INITIATE ERROR] {e}")
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/{return_id}/message")
def send_message(return_id: int, req: ChatMessageRequest):
    try:
        orchestrator = _active_orchestrators.get(return_id)
        if not orchestrator:
            # Re-create orchestrator if not in memory
            orchestrator = ReturnOrchestrator()
            _active_orchestrators[return_id] = orchestrator

        result = orchestrator.handle_message(return_id, req.user_message)
        if result.get("decision"):
            _active_orchestrators.pop(return_id, None)
        return result
    except Exception as e:
        print(f"[MESSAGE ERROR] {e}")
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{return_id}")
def get_return(return_id: int):
    with get_db() as conn:
        detail = return_service.get_return_detail(conn, return_id)
        conversation = return_service.get_conversation_history(conn, return_id)
        return {"return_detail": detail, "conversation": conversation}


@router.get("/user/{user_id}")
def get_user_returns(user_id: int):
    with get_db() as conn:
        return return_service.get_user_returns(conn, user_id)
