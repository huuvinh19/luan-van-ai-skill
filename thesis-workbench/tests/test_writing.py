import json
from pathlib import Path
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from audit_self_review import inspect_text
from build_prompt import TASKS, assemble, writing_rules
from project_gate import load_state, validate_state


class WritingTests(unittest.TestCase):
    def setUp(self):
        demo = ROOT / "examples/demo-project"
        self.profile = json.loads((demo / "project.json").read_text())
        self.state = load_state(demo / "project_state.json")
        doc = (ROOT / "rules/project-memory.vi.md").read_text()
        self.example = json.loads(doc.split("```json")[-1].split("```")[0])

    def test_direct_and_generated_routes(self):
        rules = writing_rules(ROOT)
        self.assertIn("thesis-workbench/rules/core.vi.md#", (ROOT.parent / "SKILL.md").read_text())
        self.assertEqual(assemble("general").count(rules), 1)
        for task in ("draft", "translate", "review", "self-review", "export"):
            with self.subTest(task=task):
                module = (ROOT / "prompts" / TASKS[task]).read_text()
                self.assertIn("../rules/core.vi.md#", module)
                self.state["active_prompt"].update(task=task, content=module)
                out = assemble(task, self.profile, state=self.state)
                self.assertEqual(out.count(rules), 1)
                self.assertEqual(out.count(module.splitlines()[0]), 1)
                self.assertLess(out.index("(1) kiểm đề"), out.index("(2) đọc cùng"))
                self.assertIn("So lại ý đã duyệt", out)

    def test_scope_and_round_trip(self):
        self.state.update(self.example)
        lesson = self.state["learning_lessons"][0]
        lesson["tasks"] = ["draft"]
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "project_state.json"
            path.write_text(json.dumps(self.state))
            state = load_state(path)
            out = assemble("draft", self.profile, state=state)
            self.assertIn("British English", out)
            self.assertIn(lesson["replacement"], out)
            self.assertIn('"status": "ready"', out)
            self.assertNotIn(lesson["replacement"], assemble("review", self.profile, state=state))
            self.assertEqual(load_state(path), self.state)
        lesson["status"] = "retired"
        out = assemble("draft", self.profile, state=self.state)
        saved = json.loads(out.rsplit("```json\n", 1)[1].split("\n```", 1)[0])
        self.assertNotIn("W1", saved["known_errors"])
        self.assertFalse(any(x.get("id") == "W1" for x in saved["learning_lessons"]))

    def test_skip_nonwriting(self):
        self.state.update(self.example)
        for task in ("optimize", "intake", "clarify"):
            out = assemble(task, self.profile, state=self.state)
            self.assertNotIn(writing_rules(ROOT), out)
            self.assertNotIn("British English", out)

    def test_duplicate_or_missing_check(self):
        self.state.update(self.example)
        lessons = self.state["learning_lessons"]
        lessons.append(dict(lessons[0]))
        with self.assertRaises(ValueError):
            validate_state(self.state)
        lessons.pop()
        del lessons[0]["check"]
        with self.assertRaises(ValueError):
            validate_state(self.state)

    def test_text_warnings_are_local(self):
        doc = "Mẫu có 12 ca.\n\nMẫu có 12 ca.\n\nGhi chú nội bộ: [TODO]\nKhai báo sử dụng AI."
        findings = inspect_text(doc)
        self.assertEqual([(f["line"], f["code"]) for f in findings],
                         [(3, "duplicate_paragraph"), (5, "placeholder"), (5, "possible_internal_note")])
        self.assertEqual(inspect_text("However, 12 cases remained (A, 2024)."), [])
