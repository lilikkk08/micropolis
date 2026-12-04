import csv
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from datetime import date, timedelta
from pathlib import Path
from unittest.mock import patch
from uuid import uuid4

import app
from agent import explain, evaluate
from core import TERMS

class ProjectTest(unittest.TestCase):
    def test_forty_verdicts(self):
        anchor = date(2026, 12, 2)
        with Path(__file__).with_name("cases.csv").open(encoding="utf-8-sig", newline="") as stream:
            cases = list(csv.DictReader(stream))
        self.assertEqual(len(cases), 40)
        correct = missing = 0
        for row in cases:
            policy = dict(start=anchor.isoformat(), end=(anchor + timedelta(days=29)).isoformat(),
                          paid=bool(int(row["already_paid"])), limit=int(row["limit"]),
                          deductible=200, terms=TERMS)
            result = evaluate(policy, row["event"], (anchor + timedelta(days=int(row["day_offset"]))).isoformat(),
                              int(row["damage"]))
            expected = int(row["expected_amount"])
            citations = result["citations"]
            correct += (result["approved"] == (expected > 0) and result["amount"] == expected
                        and "+".join(c["clause"] for c in citations) == row["expected_clauses"])
            missing += not result["approved"] and not citations
            with self.subTest(case=row["id"]):
                for cite in citations:
                    self.assertEqual(cite["text"], TERMS[cite["clause"]])
        print(f"Verdict, amount, and clause: {correct}/40. Denials without citation: {missing}.")
        self.assertEqual((correct, missing), (40, 0))

    def test_registry_retry_and_concurrency(self):
        with tempfile.TemporaryDirectory() as folder, patch.object(app, "DATABASE", Path(folder) / "test.sqlite3"):
            app.init()
            policy_id = str(uuid4())
            policy = app.issue("headphones", policy_id)
            self.assertEqual(policy, app.issue("headphones", policy_id))
            sample = dict(policy=policy_id, event="drop", date=policy["start"], damage=1800)
            with ThreadPoolExecutor(2) as pool:
                results = list(pool.map(app.claim, [sample, {**sample, "damage": 1810}]))
            self.assertEqual(sum(r["approved"] for r in results), 1)
            self.assertEqual(app.claim(sample), results[0])

    def test_offer(self):
        for product in ("headphones", "tablet", "speaker"):
            self.assertEqual(len(explain(product)["explanation"]), 3)

if __name__ == "__main__":
    unittest.main()

