import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from build_prompt import TASKS, assemble
from project_gate import TASK_NAMES
from quality import digest, execution_status
from web_runtime import load_routes, contract_text


class RuntimeIntegrationTests(unittest.TestCase):
    def test_shared_catalog_and_gate(self):
        self.assertEqual(set(TASKS), TASK_NAMES)
        receipt = {}
        out = assemble("draft", receipt=receipt)
        self.assertEqual(receipt["selected"], "clarify")
        self.assertIn(contract_text(load_routes(), "clarify"), out)
        self.assertNotIn(contract_text(load_routes(), "draft"), out)
        self.assertIn("config/module-routing.json", receipt["inputs"])

    def test_current_receipt_and_version(self):
        receipt = {}
        out = assemble("general", receipt=receipt).encode()
        receipt["prompt_sha256"] = digest(out)
        self.assertEqual(execution_status(ROOT, receipt, out), "LOADED")
        receipt["version"] = "old"
        self.assertEqual(execution_status(ROOT, receipt, out), "UNVERIFIED")

    def test_stale_execution_by_task_and_document(self):
        demo = ROOT / "examples/demo-project"
        profile, state = [json.loads((demo / name).read_text()) for name in ("project.json", "project_state.json")]
        state["document_version"] = "v4"
        state["execution"] = dict(version=(ROOT / "VERSION").read_text().strip(),
                                  revision=state["project_memory"].get("revision"),
                                  task="review", document_version="v3", status="APPLIED",
                                  loaded_paths=["prompts/08-review.md"], evidence="older finding")
        out = assemble("draft", profile, state=state)
        self.assertIn("stale_or_missing_task", out)
        self.assertIn("stale_or_missing_document_version", out)
        self.assertEqual(state["execution"]["status"], "APPLIED")
