from pydantic import BaseModel

class Citation(BaseModel):
    clause: str
    text: str

class Decision(BaseModel):
    id: str
    approved: bool
    amount: int
    citations: list[Citation]
