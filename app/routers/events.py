from uuid import UUID
from fastapi import APIRouter, Request
from app.routers.dependencies import Db
from app.schemas.event import ClaimRequest
from app.schemas.response import Decision
from app.services.claim_service import event_for_user, event_view, process

router = APIRouter(prefix="/events", tags=["События"])

@router.post("/claim", response_model=Decision)
def claim(data: ClaimRequest, request: Request, db: Db):
    return process(db, request.state.user_id, data)

@router.get("/{event_id}", response_model=Decision)
def decision(event_id: UUID, request: Request, db: Db):
    return event_view(event_for_user(db, str(event_id), request.state.user_id))
