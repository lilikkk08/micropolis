from typing import TypedDict
from langgraph.graph import END, START, StateGraph
from app.agent.nodes import calculate, coverage

class OfferState(TypedDict, total=False):
    offer: dict
    question: str
    result: dict

class ClaimState(TypedDict, total=False):
    policy: dict
    event: str
    happened: str
    damage: int
    result: dict

offers = StateGraph(OfferState)
offers.add_node("explain_coverage", coverage)
offers.add_edge(START, "explain_coverage")
offers.add_edge("explain_coverage", END)
offer_graph = offers.compile()

claims = StateGraph(ClaimState)
claims.add_node("calculate_decision", calculate)
claims.add_edge(START, "calculate_decision")
claims.add_edge("calculate_decision", END)
claim_graph = claims.compile()
