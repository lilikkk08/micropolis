import json
from uuid import uuid4
from fastapi import HTTPException
from sqlalchemy import select

from app.agent.graph import claim_graph
from app.models.event import Event
from app.services.policy_service import lookup, view
from app.utils.helpers import today

def event_view(row):
    return dict(id=row.id, **json.loads(row.result))

def event_for_user(db, event_id, user_id):
    row = db.get(Event, event_id)
    if row is None:
        raise HTTPException(404, "Событие не найдено.")
    lookup(db, row.policy_id, user_id)
    return row

def process(db, user_id, claim):
    if claim.date > today():
        raise HTTPException(422, "Введите дату уже произошедшего события.")
    db.connection().exec_driver_sql("BEGIN IMMEDIATE")
    policy = lookup(db, str(claim.policy_id), user_id)
    happened = claim.date.isoformat()
    old = db.scalar(select(Event).where(Event.policy_id == policy.id, Event.event == claim.event,
                                       Event.happened == happened, Event.damage == claim.damage)
                    .order_by(Event.id))
    if old is not None:
        return event_view(old)
    result = claim_graph.invoke(dict(policy=view(policy), event=claim.event,
                                    happened=happened, damage=claim.damage))["result"]
    row = Event(id=str(uuid4()), policy_id=policy.id, event=claim.event, happened=happened,
                damage=claim.damage, result=json.dumps(result, ensure_ascii=False))
    db.add(row)
    if result["approved"]:
        policy.paid = 1
    response = event_view(row)
    db.commit()
    return response
