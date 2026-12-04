import json
from datetime import timedelta
from fastapi import HTTPException
from sqlalchemy import select

from app.config.products import DAYS, DEDUCTIBLE
from app.models.policy import Policy
from app.models.user import CartItem
from app.services.product_service import ensure_user, offer
from app.utils.helpers import today

def view(policy):
    return {**json.loads(policy.snapshot), "paid": bool(policy.paid),
            "docx_url": f"/policies/{policy.id}"}

def lookup(db, policy_id, user_id):
    policy = db.get(Policy, policy_id)
    if policy is None or policy.user_id not in (None, user_id):
        raise HTTPException(404, "Полис с таким номером не найден.")
    return policy

def issue(db, user_id, sku, request_id):
    db.connection().exec_driver_sql("BEGIN IMMEDIATE")
    existing = db.get(Policy, request_id)
    if existing is not None:
        if existing.user_id != user_id or view(existing)["product"] != sku:
            raise HTTPException(409, "Номер оформления уже использован.")
        return view(existing)
    data = offer(db, sku)
    if db.get(CartItem, (user_id, sku)) is None:
        raise HTTPException(409, "Добавьте товар в корзину перед оформлением.")
    start = today()
    snapshot = dict(id=request_id, product=sku, name=data["name"], premium=data["premium"],
                    limit=data["limit"], deductible=DEDUCTIBLE, start=start.isoformat(),
                    end=(start + timedelta(days=DAYS - 1)).isoformat(), version="1.0", terms=data["terms"])
    ensure_user(db, user_id)
    row = Policy(id=request_id, user_id=user_id, snapshot=json.dumps(snapshot, ensure_ascii=False), paid=0)
    db.add(row)
    db.delete(db.get(CartItem, (user_id, sku)))
    result = view(row)
    db.commit()
    return result

def policies(db, user_id):
    rows = db.scalars(select(Policy).where(Policy.user_id == user_id))
    return [view(row) for row in rows]
