from uuid import UUID
from fastapi import APIRouter, Request, Response
from app.generators.policy_docx import document
from app.routers.dependencies import Db
from app.schemas.policy import CheckoutRequest, PolicyView
from app.services.policy_service import issue, lookup, policies, view

router = APIRouter(tags=["Полисы"])

@router.post("/checkout", response_model=PolicyView)
def checkout(data: CheckoutRequest, request: Request, db: Db):
    return issue(db, request.state.user_id, data.product_id, str(data.request_id))

@router.get("/policies", response_model=list[PolicyView])
def list_policies(request: Request, db: Db):
    return policies(db, request.state.user_id)

@router.get("/policies/{policy_id}")
def download(policy_id: UUID, request: Request, db: Db):
    policy = view(lookup(db, str(policy_id), request.state.user_id))
    return Response(document(policy),
                    media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                    headers={"Content-Disposition": f'attachment; filename="policy-{policy_id}.docx"',
                             "Cache-Control": "no-store"})
