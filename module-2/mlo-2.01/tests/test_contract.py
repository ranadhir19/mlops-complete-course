"""Contract tests for MLO 2.01: they pin the contract, not accuracy."""
import csv
import json
import sys
import threading
import unittest
import urllib.error
import urllib.request
from pathlib import Path

TOPIC = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(TOPIC))

from serving import batch_score  # noqa: E402
from serving.api_server import make_handler  # noqa: E402
from serving.predict import ContractError, load_bundle, predict  # noqa: E402
from http.server import ThreadingHTTPServer  # noqa: E402

GOOD = {"store": "S1", "family": "fresh",
        "recent_units": [149, 152, 152, 155], "promotion_uplift": 5}


class ContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle = load_bundle(TOPIC / "bundle")
        cls.server = ThreadingHTTPServer(("127.0.0.1", 0), make_handler(cls.bundle))
        cls.port = cls.server.server_address[1]
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()

    def call(self, method, path, payload=None):
        data = json.dumps(payload).encode() if payload is not None else None
        req = urllib.request.Request(
            f"http://127.0.0.1:{self.port}{path}", data=data, method=method,
            headers={"Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(req) as resp:
                return resp.status, json.loads(resp.read())
        except urllib.error.HTTPError as exc:
            return exc.code, json.loads(exc.read())

    def test_response_fields_and_version(self):
        result = predict(self.bundle, GOOD)
        self.assertEqual(set(result), {"forecast", "model_name", "model_version"})
        self.assertEqual(result["model_version"],
                         self.bundle["manifest"]["model_version"])
        self.assertEqual(result["forecast"], 157.0)

    def test_missing_field_refused_with_field_named(self):
        bad = {k: v for k, v in GOOD.items() if k != "family"}
        with self.assertRaises(ContractError) as ctx:
            predict(self.bundle, bad)
        self.assertEqual(ctx.exception.field, "family")

    def test_wrong_type_refused_with_field_named(self):
        bad = dict(GOOD, promotion_uplift="five")
        with self.assertRaises(ContractError) as ctx:
            predict(self.bundle, bad)
        self.assertEqual(ctx.exception.field, "promotion_uplift")

    def test_unknown_store_refused(self):
        bad = dict(GOOD, store="S9")
        with self.assertRaises(ContractError) as ctx:
            predict(self.bundle, bad)
        self.assertEqual(ctx.exception.field, "store")

    def test_api_version_endpoint_agrees_with_bundle(self):
        status, payload = self.call("GET", "/version")
        self.assertEqual(status, 200)
        self.assertEqual(payload["artefact_hash"],
                         self.bundle["manifest"]["artefact_hash"])
        status, payload = self.call("GET", "/health")
        self.assertEqual(payload["status"], "up")

    def test_api_refusal_shape(self):
        status, payload = self.call("POST", "/predict", {"store": "S1"})
        self.assertEqual(status, 400)
        self.assertIn("field", payload)

    def test_batch_rows_carry_version_and_date_and_agree_with_api(self):
        answers = TOPIC / "answers.csv"
        errors = TOPIC / "errors.csv"
        answered, refused = batch_score.score(
            TOPIC / "data" / "questions.csv", answers, errors, TOPIC / "bundle")
        self.assertEqual((answered, refused), (4, 1))
        with open(answers, newline="") as fh:
            rows = list(csv.DictReader(fh))
        self.assertTrue(all(r["model_version"] == "1.0.0" for r in rows))
        self.assertTrue(all(r["run_date"] for r in rows))
        api_result = predict(self.bundle, GOOD)
        row0 = [r for r in rows if r["store"] == "S1" and r["family"] == "fresh"][0]
        self.assertEqual(float(row0["forecast"]), api_result["forecast"])
        with open(errors, newline="") as fh:
            erows = list(csv.DictReader(fh))
        self.assertEqual(erows[0]["field"], "recent_units")


if __name__ == "__main__":
    unittest.main(verbosity=2)
