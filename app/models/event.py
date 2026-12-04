from sqlalchemy import Boolean, ForeignKey, Integer, Text
from sqlalchemy.orm import Mapped, mapped_column
from app.models.database import Base

class Event(Base):
    __tablename__ = "events"
    id: Mapped[str] = mapped_column(Text, primary_key=True)
    policy_id: Mapped[str] = mapped_column(ForeignKey("policies.id"), index=True)
    event: Mapped[str] = mapped_column(Text)
    happened: Mapped[str] = mapped_column(Text)
    damage: Mapped[int] = mapped_column(Integer)
    result: Mapped[str] = mapped_column(Text)

class Metric(Base):
    __tablename__ = "metrics"
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[str] = mapped_column(ForeignKey("users.id"))
    event_id: Mapped[str] = mapped_column(ForeignKey("events.id"))
    understood: Mapped[bool] = mapped_column(Boolean)
    score: Mapped[int]
    feedback: Mapped[str] = mapped_column(Text)
