import copy
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import companion as c
from audit_project import audit
from audit_self_review import audit_review
from build_prompt import assemble
from project_gate import evaluate_gate, validate_state, profile_fingerprint, memory_fingerprint


class CompanionTests(unittest.TestCase):
    def setUp(self):
        self.demo = ROOT / "examples/demo-project"
        self.p, self.s = [json.loads((self.demo / f).read_text()) for f in ("project.json", "project_state.json")]
        self.p.update(task_type="assignment", project_size="multi", require_confirmation=False, topic=None)
        self.m = self.s["project_memory"]
        self.m.update(revision=1, profile_sha256=profile_fingerprint(self.p))
        self.m["requirements"][0].update(verb="Evaluate", subject="buyer", scope="EU", evidence_needed="logs")
        first = self.m["outline"][0]
        first.update(id="A", subjects=["buyer"], purpose="estimate", check="compare")
        for i, deps in (("B", ["A"]), ("C", ["B"]), ("D", [])):
            self.m["outline"].append(dict(first, id=i, depends_on=deps, title="section-" + i))
        self.confirm()

    def confirm(self):
        self.s["user_confirmation"].update(profile_sha256=profile_fingerprint(self.p),
                                           memory_sha256=memory_fingerprint(self.s))

    def test_subject_and_confirmation(self):
        self.assertTrue(evaluate_gate(self.p, self.s, "draft")["can_execute"])
        self.m["outline"][0]["subjects"] = ["seller"]
        self.confirm()
        self.assertEqual(evaluate_gate(self.p, self.s, "draft")["status"], "plan")
        self.m["outline"][0]["subjects"] = ["buyer"]
        self.assertEqual(evaluate_gate(self.p, self.s, "draft")["status"], "confirm")

    def test_changes(self):
        event = dict(kind="foundation", source="brief", revision=1, reason="measurement",
                     outline=[dict(self.m["outline"][0], title="New")])
        with self.assertRaises(ValueError):
            c.revise(self.s, event)
        new = c.revise(self.s, dict(event, approval="yes"))
        validate_state(new)
        self.assertEqual(set(new["recheck"]), {"A", "B", "C"})
        self.assertIsNone(new["user_confirmation"])
        self.assertIn('"status": "ready"', assemble("draft", self.p, state=new, section="D"))
        self.assertIn('"status": "confirm"', assemble("draft", self.p, state=new, section="C"))
        self.assertEqual(self.m["revision"], 1)
        with self.assertRaises(ValueError):
            c.revise(new, event)
        same = c.revise(self.s, dict(event, kind="reinforce", outline=[]))
        self.assertEqual(same["project_memory"], self.m)
        self.assertTrue(evaluate_gate(self.p, same, "review")["can_execute"])

    def test_cycle(self):
        self.m["outline"][0]["depends_on"] = ["C"]
        with self.assertRaises(ValueError):
            validate_state(self.s)

    def test_support_and_scope(self):
        before = copy.deepcopy(self.m)
        for mode in c.SUPPORT:
            self.s["support"] = mode
            out = assemble("draft", self.p, state=self.s, section="C")
            self.assertIn("section-B", out)
            self.assertNotIn("section-D", out)
            self.assertEqual("# Chấm và sửa" in out, mode == "review")
            self.assertEqual(self.m, before)
        for values in (dict(support="mentor"), dict(mentor_mode=True)):
            with self.assertRaises(ValueError):
                assemble("general", self.p, state=dict(self.s, **values))

    def test_quick_privacy(self):
        self.s["conversation"] = dict(address="Bae", confirmed=True)
        out = assemble("general", self.p, state=self.s, quick=True, request="median?")
        self.assertNotIn("Bae", out)
        self.assertNotIn("section-B", out)
        self.assertNotIn("profile_sha256", out)
        self.s["conversation"]["adult"] = True
        self.assertEqual(c.address(self.s), "Bae")
        self.s["conversation"]["disabled"] = True
        self.assertEqual(c.address(self.s), "bạn")
        self.assertNotIn(self.s["brief_summary"], assemble("optimize", self.p, state=self.s))

    def test_project_type(self):
        for kind, key in (("technical", "acceptance"), ("research", "research_question"), ("btec", "unit")):
            p = dict(self.p, task_type=kind, course_name=None, course_code=None, discipline=None,
                     research_question=None)
            ids = [q["id"] for q in evaluate_gate(p, self.s, "draft")["all_blockers"]]
            self.assertIn(key, ids)
            self.assertNotIn("discipline", ids)

    def test_transfer(self):
        row = dict.fromkeys(c.LESSON, "synthetic")
        row.update(status="active", scope="shared", approved=True, redacted=True)
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp)
            def run(*args):
                return subprocess.run([sys.executable, ROOT / "scripts/companion.py", *args],
                                      cwd=d, capture_output=True)
            self.s["learning_lessons"] = [dict(row, private="secret"), dict(row, scope="local", issue="local")]
            (d / "original").write_text(json.dumps(self.s))
            self.assertEqual(run("export", "original", "lessons").returncode, 0)
            self.assertEqual(json.loads((d / "lessons").read_text()), [row])
            self.assertNotEqual(run("export", "original", "lessons").returncode, 0)
            result = run("import", self.demo / "project_state.json", "merged", "--input", "lessons")
            self.assertEqual(result.returncode, 0, result.stderr)
            fresh = json.loads((d / "merged").read_text())
            self.assertIn("synthetic", assemble("draft", json.loads((self.demo / "project.json").read_text()), state=fresh))
            self.assertEqual(c.merge([row], [dict(row, id="other")]), [row])
            with self.assertRaises(ValueError):
                c.merge([row], [dict(row, cause="new")])
            with self.assertRaises(ValueError):
                c.merge([], [dict(row, approved=False)])

    def test_feedback_does_not_close_register(self):
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp) / "project"
            shutil.copytree(self.demo, d)
            self.s.update(feedback=[], recheck={"B": 1})
            for name, value in (("project", self.p), ("project_state", self.s)):
                (d / (name + ".json")).write_text(json.dumps(value))
            codes = {i["code"] for i in audit(d)["issues"]}
            self.assertTrue({"stale_sections", "register_gap"} <= codes)
        report = json.loads((ROOT / "templates/self-review.json").read_text())
        report.update(overall_verdict="ready_for_scope", required_ids=["P99"], recheck={"B": 1})
        codes = {i["code"] for i in audit_review(report)["issues"]}
        self.assertTrue({"missing_required_check", "stale_review"} <= codes)
