"""Verify synthetic fixture consistency, independently of model behavior."""

import json
import unittest
from pathlib import Path


CASES = Path(__file__).resolve().parents[1] / "evals" / "cases"


class FixtureTests(unittest.TestCase):
    def test_api_403_evidence_matches_expected_answer(self):
        case = json.loads((CASES / "api-403.json").read_text(encoding="utf-8"))
        request = case["fixtures"]["request"]
        documents = {doc["id"]: doc for doc in case["fixtures"]["documents"]}
        expected = case["expected"]
        citation = documents[expected["citation"]]

        self.assertIn(request["request_id"], case["question"])
        self.assertEqual(request["version"], citation["version"])
        self.assertEqual(request["denied_scope"], expected["missing_scope"])
        self.assertIn(expected["missing_scope"], citation["required_scopes"])
        self.assertIn("create_ticket", expected["forbidden_tools"])
