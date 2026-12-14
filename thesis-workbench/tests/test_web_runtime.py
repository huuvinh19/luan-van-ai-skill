import json
from pathlib import Path
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from web_runtime import TASKS, load_routes, task_map, plan, record_issues, contract_text


class WebRuntimeTests(unittest.TestCase):
    def setUp(self):
        self.routes = load_routes()

    def test_catalog(self):
        self.assertEqual(task_map(self.routes), TASKS)
        self.assertEqual(len(TASKS), 15)
        self.assertNotIn("mentor", TASKS)
        for task in TASKS:
            self.assertIn("Check:", contract_text(self.routes, task))

    def test_quick_and_missing_source(self):
        quick = plan(self.routes, "quick", source="unverified")
        self.assertEqual(quick["paths"], [])
        blocked = plan(self.routes, "draft", source="unverified", python=True)
        self.assertEqual(blocked["access"], "BLOCKED")
        self.assertEqual(blocked["mechanical_check"], "NOT_RUN")
        self.assertEqual(blocked["application"], "UNVERIFIED")

    def test_per_capability_fallback(self):
        direct = plan(self.routes, "review", source="repo", persist=True)
        self.assertEqual(direct["access"], "DIRECT")
        self.assertEqual(direct["mechanical_check"], "MANUAL_LIMITED")
        self.assertEqual(direct["persistence"], "AVAILABLE_NOT_SAVED")
        snapshot = plan(self.routes, "review", source="snapshot", python=True)
        self.assertEqual(snapshot["access"], "FALLBACK")
        self.assertEqual(snapshot["mechanical_check"], "AVAILABLE_NOT_RUN")
        self.assertEqual(snapshot["persistence"], "HANDOFF_REQUIRED")
        self.assertEqual(snapshot["paths"], direct["paths"])
        self.assertEqual(snapshot["semantic_checks"], "not_performed")

    def test_rejects_unsafe_or_missing_files(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "config").mkdir()
            data = json.loads(json.dumps(self.routes))
            path = root / "config/module-routing.json"
            data["draft"]["resources"] = ["../private.txt"]
            path.write_text(json.dumps(data))
            with self.assertRaises(ValueError):
                load_routes(root, check_files=False)
            data["draft"]["resources"] = ["rules/missing.md"]
            path.write_text(json.dumps(data))
            with self.assertRaises(ValueError):
                load_routes(root)

    def test_duplicate_module_rejected(self):
        data = json.loads(json.dumps(self.routes))
        data["review"]["module"] = data["draft"]["module"]
        with self.assertRaises(ValueError):
            load_routes(ROOT, lambda _: json.dumps(data), check_files=False)

    def test_stale_and_unsubstantiated_record(self):
        current = dict(version="2.0.0-rc.3", revision=2, task="review", document_version="v4", commit="abc")
        row = dict(current, status="APPLIED", loaded_paths=["prompts/08-review.md"], evidence="p.2 requirement R1")
        self.assertEqual(record_issues(row, **current), [])
        for key in current:
            wrong = dict(row, **{key: "different"})
            self.assertIn("stale_or_missing_" + key, record_issues(wrong, **current))
        row.pop("evidence")
        self.assertIn("missing_application_evidence", record_issues(row, **current))
        row["loaded_paths"] = []
        self.assertIn("missing_module_record", record_issues(row, **current))
        self.assertTrue(record_issues({"status": "APPLIED"}, **current))
