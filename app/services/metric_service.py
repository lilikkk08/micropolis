import json
from sqlalchemy import select
from app.models.event import Event, Metric
from app.services.claim_service import event_for_user
from app.services.product_service import ensure_user

def summary(db):
    decisions = [json.loads(value) for value in db.scalars(select(Event.result))]
    reviews = list(db.scalars(select(Metric.understood)))
    return dict(events=len(decisions), payouts=sum(d["approved"] for d in decisions),
                denials_without_citation=sum(not d["approved"] and not d["citations"] for d in decisions),
                feedback_count=len(reviews),
                understanding_percent=round(100 * sum(reviews) / len(reviews), 1) if reviews else None)

def record(db, user_id, data):
    db.connection().exec_driver_sql("BEGIN IMMEDIATE")
    event_id = str(data.event_id)
    event_for_user(db, event_id, user_id)
    ensure_user(db, user_id)
    row = db.scalar(select(Metric).where(Metric.event_id == event_id, Metric.user_id == user_id))
    if row is None:
        row = Metric(event_id=event_id, user_id=user_id)
        db.add(row)
    row.understood, row.score, row.feedback = data.understood, data.score, data.feedback
    db.commit()
    return summary(db)
