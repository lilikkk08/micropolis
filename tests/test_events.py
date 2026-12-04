from concurrent.futures import ThreadPoolExecutor

from fastapi.testclient import TestClient
from tests.test_policy import issue
from tests.test_products import ApiTestCase

class EventTest(ApiTestCase):
    def test_decision_feedback_and_policy_isolation(self):
        policy = issue(self.client)
        payload = dict(policy_id=policy["id"], event="theft", date=policy["start"], damage=1800)
        denied = self.client.post("/events/claim", json=payload).json()
        self.assertEqual(denied["amount"], 0)
        self.assertEqual(denied["citations"][0]["clause"], "3")
        self.assertEqual(self.client.get("/events/" + denied["id"]).json(), denied)
        for score in [4, 5]:
            metrics = self.client.post("/metrics", json=dict(event_id=denied["id"], understood=True,
                                                               score=score)).json()
            self.assertEqual(metrics["feedback_count"], 1)
        self.assertEqual(metrics["understanding_percent"], 100)
        with TestClient(self.server) as other:
            self.assertEqual(other.get(policy["docx_url"]).status_code, 404)
            self.assertEqual(other.post("/events/claim", json=payload).status_code, 404)

    def test_parallel_claims_pay_once(self):
        policy = issue(self.client)
        payload = dict(policy_id=policy["id"], event="drop", date=policy["start"])
        with ThreadPoolExecutor(2) as pool:
            outcomes = list(pool.map(lambda damage: self.client.post("/events/claim",
                                 json={**payload, "damage": damage}).json(), [1800, 1810]))
        self.assertEqual(sum(r["approved"] for r in outcomes), 1)
        self.assertEqual(self.client.post("/events/claim", json={**payload, "damage": 1800}).json(), outcomes[0])
