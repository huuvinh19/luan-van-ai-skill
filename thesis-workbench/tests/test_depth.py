import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from audit_self_review import audit_review
from build_prompt import assemble
from quality import budget, closure_issue


class DepthTests(unittest.TestCase):
    def setUp(self):
        self.policy = dict(kind="hard", max=800, source="brief p1", scope="incl. captions")
        self.p = dict(word_policy=self.policy)
        self.s = dict(project_memory={"outline": [{"id": "A"}, {"id": "B"}]},
                      word_budget={"A": dict(min=50, max=90, reason="define"),
                                   "B": dict(min=560, max=710, reason="evaluate 3 trials")},
                      document_version="v2", count_basis="Word including captions",
                      count_version="v2", word_count=801)

    def test_limits(self):
        self.assertTrue(budget(self.p, self.s)["blocks_submission"])
        for kind in ("recommended", "flexible", "preference"):
            self.assertFalse(budget({"word_policy": dict(self.policy, kind=kind)}, self.s)["blocks_submission"])
        self.assertEqual(budget({"word_limit": 800}, self.s)["kind"], "unspecified")
        self.s["word_count"] = 800
        self.assertFalse(budget(self.p, self.s)["blocks_submission"])
        self.s["count_version"] = "v1"
        self.assertEqual(budget(self.p, self.s)["count_status"], "unchecked")

    def test_budget_conflict(self):
        self.policy["max"] = 500
        self.assertTrue(budget(self.p, self.s)["conflict"])
        self.s["word_budget"]["A"]["min"] = 100
        with self.assertRaises(ValueError):
            budget(self.p, self.s)

    def test_lifecycle(self):
        events = [{"status": "OPEN", "version": "v1"}]
        row = dict(id="E2", requirement_id="P1", location="2.1", action="restore scope",
                   issue="overclaim", evidence="always", history=events, severity="major")
        report = dict(scope="2.1", artifact="v2", document_version="v2", review_basis="brief",
                      reviewer_mode="same_assistant_separate_pass", remaining_limits=[],
                      findings=[row], overall_verdict="ready_for_scope", tracked_errors=["E2"],
                      criteria=[dict(id="P1", judgment="met", criterion="scope", evidence="p1", reason="bounded")])

        def codes():
            row["status"] = events[-1]["status"]
            return {x["code"] for x in audit_review(report)["issues"]}

        events.append(dict(status="VERIFIED", version="v2", verification="agreed"))
        self.assertIn("invalid_transition", codes())
        events[-1] = dict(status="FIXED_PENDING_VERIFICATION", version="v2")
        self.assertIn("premature_ready_verdict", codes())
        events.append(dict(status="VERIFIED", version="v2"))
        self.assertIn("unverified_fix", codes())
        events[-1]["verification"] = "p1 now says below 100 requests/s"
        self.assertEqual(codes(), set())
        self.assertEqual(closure_issue(row, "v3"), "stale_verification")
        events.append(dict(status="REOPENED", version="v3"))
        self.assertIn("premature_ready_verdict", codes())
        report["findings"] = []
        self.assertIn("missing_tracked_error", codes())

    def test_receipt_cli(self):
        with tempfile.TemporaryDirectory() as tmp:
            receipt, prompt = Path(tmp) / "receipt.json", Path(tmp) / "prompt.md"
            cmd = [sys.executable, ROOT / "scripts/build_prompt.py", "--out", prompt]
            subprocess.run(cmd + ["--receipt", receipt], check=True, capture_output=True)
            data = json.loads(receipt.read_text())
            self.assertEqual(data["application"], "UNVERIFIED")
            self.assertNotIn("prompts/07-draft.md", data["inputs"])
            check = cmd + ["--check-receipt", receipt]
            out = subprocess.run(check, check=True, capture_output=True)
            self.assertEqual(json.loads(out.stdout)["builder"], "LOADED")
            prompt.write_text("changed")
            self.assertEqual(subprocess.run(check, capture_output=True).returncode, 1)

    def test_resume_and_routing(self):
        demo = ROOT / "examples/demo-project"
        p, s = [json.loads((demo / name).read_text()) for name in ("project.json", "project_state.json")]
        s.update(execution={"version": "old", "status": "APPLIED"}, tracked_errors=["E2"])
        for task in ("draft", "self-review", "review", "outline", "export"):
            receipt = {}
            out = assemble(task, p, state=s, receipt=receipt)
            self.assertEqual(out.count("## 6. Dung lượng"), 1)
            self.assertNotIn("APPLIED\"", out)
            self.assertIn("Đối chiếu lại phiên bản", out)
            if task != "outline":
                self.assertEqual(out.count("## Đóng lỗi"), 1)
        self.assertEqual(s["execution"]["status"], "APPLIED")
        receipt = {}
        out = assemble("general", quick=True, request="9+8?", receipt=receipt)
        self.assertEqual(set(receipt["inputs"]), {"VERSION"})
        self.assertNotIn("## 6.", out)
