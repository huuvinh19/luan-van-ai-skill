#!/usr/bin/env python3
"""Read declared project state and decide clarify/confirm/ready; no model calls."""
from __future__ import annotations

import argparse
import companion
import quality
import web_runtime
import hashlib
import json
from pathlib import Path
import sys

TASK_NAMES = set(web_runtime.TASKS)


# Other institutional or publisher styles use "custom" and the project guide.
CITATION_STYLES = ("Harvard", "APA", "IEEE", "Vancouver", "Chicago", "MLA", "AMA", "custom")


def validate_profile(profile: dict) -> None:
    """Validate the same input contract for both CLI and imported callers."""
    if not isinstance(profile, dict):
        raise ValueError("Hồ sơ phải là một JSON object.")
    if profile.get("citation_style", "Harvard") not in CITATION_STYLES:
        raise ValueError("Chọn một citation_style: " + ", ".join(CITATION_STYLES)
                         + ". Với chuẩn khác, chọn custom và ghi tên/mẫu trong instructor_citation_guide.")
    if profile.get("task_type", "auto") not in companion.TYPES:
        raise ValueError("task_type không hợp lệ.")
    if profile.get("project_size", "single") not in ("single", "multi"):
        raise ValueError("project_size không hợp lệ.")
    if any(k in profile for k in ("mentor", "mentor_mode", "support")):
        raise ValueError("Chỉ cấu hình hỗ trợ chính thức trong project_state.")
    if profile.get("mode", "thesis") not in ("thesis", "assignment"):
        raise ValueError("mode chỉ nhận thesis hoặc assignment.")
    if "require_confirmation" in profile and type(profile["require_confirmation"]) is not bool:
        raise ValueError("require_confirmation phải là boolean.")
    if profile.get("word_policy") is not None:
        quality.bounds(profile["word_policy"])
    limit = profile.get("word_limit")
    if limit is not None and (type(limit) is not int or limit <= 0):
        raise ValueError("word_limit phải là số nguyên dương hoặc null.")
    for field in ("acceptance", "author", "institution", "discipline", "course_code", "course_name",
                  "topic", "research_question", "current_scope", "language",
                  "instructor_citation_guide", "target_language", "output_format",
                  "assignment_status", "assignment_notes", "rubric_status", "rubric_notes",
                  "data_status", "data_notes", "target_outcome"):
        value = profile.get(field)
        if value is not None and not isinstance(value, str):
            raise ValueError(f"{field} phải là chuỗi hoặc null.")
    materials = profile.get("assignment_materials", [])
    if not isinstance(materials, list) or not all(isinstance(x, str) for x in materials):
        raise ValueError("assignment_materials phải là danh sách chuỗi.")
    if "context_revision" in profile and (type(profile["context_revision"]) is not int or profile["context_revision"] < 1):
        raise ValueError("context_revision phải là số nguyên dương.")


def profile_fingerprint(profile: dict) -> str:
    canonical = json.dumps(profile, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def brief_fingerprint(summary: str) -> str:
    return hashlib.sha256(summary.encode("utf-8")).hexdigest()


def memory_fingerprint(state: dict) -> str:
    return profile_fingerprint(state.get("project_memory"))


def validate_memory(state: dict) -> None:
    prompt = state.get("active_prompt")
    if prompt is not None:
        if not isinstance(prompt, dict):
            raise ValueError("active_prompt phải là object hoặc null.")
        for field in ("task", "reason", "content"):
            if not isinstance(prompt.get(field), str) or not prompt[field].strip():
                raise ValueError(f"active_prompt.{field} phải có nội dung.")
        if prompt["task"] not in TASK_NAMES:
            raise ValueError("active_prompt.task không hợp lệ.")
    errors = state.get("known_errors", [])
    if not isinstance(errors, list) or not all(isinstance(x, str) and x.strip() for x in errors):
        raise ValueError("known_errors phải là danh sách chuỗi có nội dung.")
    memory = state.get("project_memory")
    if memory is None:
        return
    if not isinstance(memory, dict) or not isinstance(memory.get("profile_sha256"), str):
        raise ValueError("project_memory cần object có profile_sha256.")
    ids = set()
    for key, fields in (("requirements", ("id", "text", "origin", "check")),
                        ("outline", ("id", "title", "evidence_needed"))):
        rows = memory.get(key)
        if not isinstance(rows, list):
            raise ValueError(f"project_memory.{key} phải là danh sách.")
        seen = set()
        for row in rows:
            if not isinstance(row, dict) or any(not isinstance(row.get(f), str) or not row[f].strip() for f in fields):
                raise ValueError(f"Mỗi mục {key} cần {', '.join(fields)} có nội dung.")
            if row["id"] in seen:
                raise ValueError(f"ID trong {key} không được trùng.")
            seen.add(row["id"])
            if key == "requirements":
                if row.get("kind") not in ("required", "suggestion"):
                    raise ValueError("Yêu cầu phải phân biệt required hoặc suggestion.")
                if "conditions" in row:
                    parts = row["conditions"]
                    if not isinstance(parts, dict) or not parts or not all(
                            isinstance(x, str) and x.strip() for pair in parts.items() for x in pair):
                        raise ValueError("conditions cần ánh xạ mã sang điều kiện cụ thể.")
                ids.add(row["id"])
            else:
                refs = row.get("requirement_ids")
                if not isinstance(refs, list) or not refs or not all(isinstance(x, str) and x in ids for x in refs):
                    raise ValueError("Mỗi mục dàn ý cần liên kết mã yêu cầu thực sự có trong hồ sơ.")


def memory_gaps(state: dict | None, digest: str) -> list[str]:
    memory = (state or {}).get("project_memory")
    if not memory:
        return ["Chưa bóc tách yêu cầu và lập dàn ý."]
    gaps = []
    if memory["profile_sha256"] != digest:
        gaps.append("Đề/mục tiêu/phạm vi đã đổi; cần cập nhật bảng yêu cầu và dàn ý.")
    if not memory["requirements"] or not memory["outline"]:
        gaps.append("Bảng yêu cầu và dàn ý chưa có nội dung.")
    covered = {rid for section in memory["outline"] for rid in section["requirement_ids"]}
    missing = [r["id"] for r in memory["requirements"] if r["kind"] == "required" and r["id"] not in covered]
    if missing:
        gaps.append("Dàn ý chưa bao phủ yêu cầu bắt buộc: " + ", ".join(missing))
    return gaps


def load_state(path: Path) -> dict:
    state = json.loads(path.read_text(encoding="utf-8-sig"))
    validate_state(state)
    return state


def validate_state(state: dict) -> None:
    if not isinstance(state, dict) or type(state.get("schema_version")) is not int or state["schema_version"] != 1:
        raise ValueError("project_state.json cần object có schema_version=1.")
    if not isinstance(state.get("tracked_errors", []), list) or not all(quality.text(x) for x in state.get("tracked_errors", [])):
        raise ValueError("tracked_errors cần danh sách mã lỗi.")
    validate_memory(state)
    companion.validate(state)
    writing = state.get("writing_profile", {})
    if not isinstance(writing, dict) or not all(isinstance(v, str) and v.strip() for v in writing.values()):
        raise ValueError("writing_profile cần các giá trị văn bản đã xác nhận.")
    lessons = state.get("learning_lessons", [])
    if not isinstance(lessons, list):
        raise ValueError("learning_lessons phải là danh sách.")
    seen = set()
    for lesson in lessons:
        # Earlier projects also used free-form notes.
        if not isinstance(lesson, dict) or lesson.get("kind") != "writing":
            continue
        for field in ("id", "context", "issue", "cause", "avoid", "replacement", "check", "scope", "source"):
            if not isinstance(lesson.get(field), str) or not lesson[field].strip():
                raise ValueError(f"Bài học văn phong thiếu {field}.")
        tasks = lesson.get("tasks", [])
        if not isinstance(tasks, list) or any(not isinstance(t,str) or t not in TASK_NAMES for t in tasks):
            raise ValueError("Công đoạn bài học không hợp lệ.")
        if lesson["id"] in seen or lesson.get("status") not in ("active", "pending", "retired"):
            raise ValueError("Mã bài học trùng hoặc trạng thái không hợp lệ.")
        seen.add(lesson["id"])
    summary = state.get("brief_summary")
    if summary is not None and not isinstance(summary, str):
        raise ValueError("brief_summary phải là chuỗi hoặc null.")
    confirmation = state.get("user_confirmation")
    if confirmation is not None:
        if not isinstance(confirmation, dict):
            raise ValueError("user_confirmation phải là object hoặc null.")
        for field in ("message", "profile_sha256", "brief_sha256"):
            if not isinstance(confirmation.get(field), str):
                raise ValueError(f"user_confirmation.{field} phải là chuỗi.")
    questions = state.get("open_questions", [])
    if not isinstance(questions, list):
        raise ValueError("open_questions phải là danh sách.")
    seen = set()
    for question in questions:
        if not isinstance(question, dict):
            raise ValueError("Mỗi câu hỏi phải là object.")
        qid = question.get("id")
        if not isinstance(qid, str) or not qid.strip() or qid in seen:
            raise ValueError("ID câu hỏi phải có nội dung và không trùng.")
        seen.add(qid)
        if not isinstance(question.get("question"), str) or not question["question"].strip():
            raise ValueError(f"Câu hỏi {qid} thiếu nội dung.")
        if question.get("status") not in ("open", "resolved"):
            raise ValueError(f"Câu hỏi {qid} có status không hợp lệ.")
        if type(question.get("blocking", True)) is not bool:
            raise ValueError(f"Câu hỏi {qid}: blocking phải là boolean.")
        affects = question.get("affects", [])
        if not isinstance(affects, list) or not all(isinstance(x, str) for x in affects):
            raise ValueError(f"Câu hỏi {qid}: affects phải là danh sách chuỗi.")
        if any(task not in TASK_NAMES for task in affects):
            raise ValueError(f"Câu hỏi {qid}: affects chứa tên công đoạn không hợp lệ.")
        if question["status"] == "resolved" and not (
            isinstance(question.get("answer"), str) and question["answer"].strip()
        ):
            raise ValueError(f"Câu hỏi {qid} đã ghi resolved nhưng thiếu câu trả lời.")


def _evaluate_project(profile: dict | None, state: dict | None, task: str) -> dict:
    profile = {} if profile is None else profile
    validate_profile(profile)
    if not isinstance(task, str) or task not in TASK_NAMES:
        raise ValueError(f"Không có công đoạn {task!r}.")
    if state is not None:
        validate_state(state)
    digest = profile_fingerprint(profile)
    if task == "optimize":
        return {
            "status": "prompt_only", "can_execute": True, "requested_task": task,
            "profile_sha256": digest, "questions": [], "all_blockers": [],
            "semantic_verification": "not_performed",
            "next_action": "Chỉ tối ưu prompt; chưa được thực hiện bài luận bên trong prompt.",
        }
    blockers = []

    def ask(qid: str, question: str, reason: str) -> None:
        blockers.append({"id": qid, "question": question, "reason": reason})

    course_known = any(isinstance(profile.get(field), str) and profile[field].strip()
                       for field in ("course_name", "course_code"))
    kind = profile.get("task_type", "auto")
    if kind == "auto" and not course_known:
        ask("course", "Bạn cần hỗ trợ môn nào?",
            "Cần xác định môn trước khi chọn cách hỗ trợ dự án.")
    if kind == "auto" and not (profile.get("discipline") or "").strip():
        ask("discipline", "Bạn học ngành hoặc chuyên ngành gì?",
            "Không mặc định Marketing, IT hoặc suy ra ngành từ mã môn.")
    identity_questions = list(blockers)

    for field, qid, question in (
        ("topic", "topic", "Dự án đang về vấn đề/đề tài nào, hoặc bạn đang cần cùng chọn đề tài?"),
        ("current_scope", "scope", "Phạm vi đang giao là toàn bài hay phần nào, và cần kết quả gì?"),
        ("output_format", "format", "Đầu ra cần là nội dung trong chat, Word, PDF hay dạng nào?"),
    ):
        if field == "topic" and kind not in {"auto", "research"}:
            continue
        if not isinstance(profile.get(field), str) or not profile[field].strip():
            ask(qid, question, "Thông tin này làm thay đổi cách thực hiện.")
    if not isinstance(profile.get("language"), str) or not profile["language"].strip():
        ask("language", "Ngôn ngữ bài cần dùng là gì?", "Cần xác định ngôn ngữ đầu ra.")
    if kind == "research" and not (profile.get("research_question") or "").strip() and task not in ("outline", "sources", "intake"):
        ask("research_question", "Câu hỏi nghiên cứu hiện hành là gì?", "Cần chọn phương pháp đúng.")
    if kind == "technical" and not (profile.get("acceptance") or "").strip():
        ask("acceptance", "Sản phẩm cần qua phép thử nào?", "Cần tiêu chí nghiệm thu.")
    if kind == "btec" and not course_known:
        ask("unit", "Unit nào áp dụng?", "Đối chiếu brief.")
    assignment = profile.get("assignment_status")
    if assignment == "provided":
        if not any(item.strip() for item in profile.get("assignment_materials", [])):
            ask("assignment", "Đề/hướng dẫn hiện hành là tài liệu nào?", "Chưa chỉ được đầu vào của đề.")
    elif assignment == "self_defined":
        if not (profile.get("assignment_notes") or "").strip():
            ask("assignment", "Phạm vi tự xác định nào đã được bạn chọn?", "Cần ghi nhận lựa chọn thực tế của người viết.")
    else:
        ask("assignment", "Bạn có đề/hướng dẫn giảng viên không, hay đây là công việc tự xác định?", "Không tự suy đoán yêu cầu dự án.")
    rubric = profile.get("rubric_status")
    if rubric not in ("provided", "not_applicable") or not (profile.get("rubric_notes") or "").strip():
        ask("rubric", "Có rubric/tiêu chí cụ thể nào phải theo, hay phạm vi này không chấm theo rubric?", "Cần căn cứ kiểm tra kết quả, không tự tạo tiêu chí.")
    if not (profile.get("target_outcome") or "").strip():
        ask("target_outcome", "Mục tiêu bạn muốn đạt được ở phần việc này là gì?", "Tách mục tiêu mong muốn khỏi tiêu chí chấm thực tế.")
    if task == "analysis":
        if profile.get("data_status") not in ("provided", "not_applicable") or not (profile.get("data_notes") or "").strip():
            ask("data", "Dữ liệu/output nào sẽ dùng, hay bạn chỉ cần hướng dẫn phương pháp?", "Chưa rõ căn cứ và phạm vi phân tích.")
    for item in (state or {}).get("open_questions", []):
        affects = item.get("affects", [])
        if item["status"] == "open" and item.get("blocking", True) and (not affects or task in affects):
            ask("open:" + item["id"], item["question"], "Điểm chưa rõ của dự án chưa được giải quyết.")
    confirmation = (state or {}).get("user_confirmation") or {}
    summary = (state or {}).get("brief_summary")
    confirmed = (
        isinstance(summary, str) and bool(summary.strip())
        and bool(confirmation.get("message", "").strip())
        and confirmation.get("profile_sha256") == digest
        and confirmation.get("brief_sha256") == brief_fingerprint(summary)
        and confirmation.get("memory_sha256") == memory_fingerprint(state or {})
    )
    gaps = memory_gaps(state, digest)
    multi = profile.get("project_size") == "multi"
    memory = (state or {}).get("project_memory")
    if memory and multi:
        gaps.extend(companion.outline_gaps(memory))
    if blockers:
        status, action = "clarify", "Chỉ đọc đầu vào để làm rõ và hỏi tối đa 3 câu chính; chưa triển khai nội dung bài."
    elif gaps:
        status, action = "plan", "Bóc tách từng yêu cầu, lập dàn ý liên kết tiêu chí và ghi project_memory; chưa viết/phân tích bài."
    elif not confirmed and (multi or profile.get("require_confirmation", True)):
        status, action = "confirm", "Tóm tắt cách hiểu cụ thể, đợi người viết xác nhận; không tự ghi xác nhận."
    else:
        status, action = "ready", "Nêu ngắn cách hiểu và tiếp tục phạm vi đã rõ; hỏi lại nếu phát hiện điểm mới ảnh hưởng cách làm."
    priority = [q for q in blockers if q["id"] in {"assignment", "rubric", "target_outcome"}]
    questions = identity_questions or (priority + [q for q in blockers if q not in priority])[:3]
    stage = "course_and_discipline" if identity_questions else "project_details" if blockers else status
    if identity_questions:
        action = "Lượt này chỉ hỏi môn/ngành còn thiếu; chưa triển khai bài. Sau câu trả lời, tiếp tục làm rõ dự án theo ngành thực tế."
    elif not (state or {}).get("active_prompt"):
        status, stage, questions = "select_prompt", "prompt_selection", []
        action = "Trợ lý tự chọn, đọc và ghi prompt phù hợp vào active_prompt (task, reason, content), rồi lấy đề/câu hỏi, tiêu chí nếu có và mục tiêu; không bắt người dùng chọn prompt."
    return {
        "status": status, "can_execute": status == "ready", "requested_task": task,
        "intake_stage": stage,
        **({"word_check": quality.budget(profile, state or {})} if profile.get("word_policy") else {}),
        "profile_sha256": digest, "questions": questions,
        "brief_sha256": brief_fingerprint(summary) if isinstance(summary, str) else None,
        "remaining_blocker_count": max(0, len(blockers) - len(questions)), "all_blockers": blockers,
        "memory_gaps": gaps, "memory_sha256": memory_fingerprint(state or {}),
        "semantic_verification": "not_performed", "next_action": action,
    }


def evaluate_gate(profile, state, task, *, section=None):
    if section and task == "optimize":
        raise ValueError("Optimize không nhận mục bài.")
    if isinstance(state, dict) and state.get("support") == "review" and task in ("draft", "general"):
        task = "review"
    gate = _evaluate_project(profile, state, task)
    if section and state and gate["status"] == "confirm" and state.get("previous_confirmation"):
        previous = next((x for x in reversed(state.get("changes", [])) if x.get("prior_outline")), None)
        if previous and previous.get("new_revision") == state["project_memory"].get("revision"):
            prior = dict(state, project_memory=previous["prior_outline"], user_confirmation=state["previous_confirmation"])
            prior_ids = {x["id"] for x in prior["project_memory"]["outline"]}
            prior["recheck"] = {k: v for k, v in prior.get("recheck", {}).items() if k in prior_ids}
            prior["word_budget"] = {k: v for k, v in prior.get("word_budget", {}).items() if k in prior_ids}
            old = _evaluate_project(profile, prior, task)
            if old["can_execute"] and section in prior_ids and section not in state.get("recheck", {}) and section not in previous["affected"]:
                original = companion.closure(prior["project_memory"]["outline"], [section], reverse=True)
                current = companion.closure(state["project_memory"]["outline"], [section], reverse=True)
                def scope(m):
                    rows = [x for x in m["outline"] if x["id"] in current]
                    refs = {i for row in rows for i in row["requirement_ids"]}
                    return rows, [x for x in m["requirements"] if x["id"] in refs]
                if original == current and scope(prior["project_memory"]) == scope(state["project_memory"]):
                    gate.update(status="ready", can_execute=True, intake_stage="ready",
                                next_action="Chỉ tiếp tục mục không đổi đã xác nhận. Bản mới vẫn chờ duyệt.")
    if section and not (state or {}).get("project_memory"):
        raise ValueError("Cần dàn ý trước khi lọc mục.")
    pending = (state or {}).get("recheck", {})
    if section:
        ids = companion.closure(state["project_memory"]["outline"], [section], reverse=True)
        pending = {k: v for k, v in pending.items() if k in ids}
    unresolved = [n["key"] for n in (state or {}).get("decisions", [])
                  if n["status"] == "pending" and (not section or not n["sections"] or set(ids).intersection(n["sections"]))]
    if gate["can_execute"] and unresolved and task in {"general", "draft", "analysis", "translate", "export", "literature", "methodology"}:
        gate.update(status="recheck", intake_stage="recheck", can_execute=False,
                    next_action="Hỏi lại quyết định chưa chốt: " + ", ".join(unresolved))
    if gate["can_execute"] and pending and task in {"general", "draft", "analysis", "translate", "export", "literature", "methodology"}:
        gate.update(status="recheck", intake_stage="recheck", can_execute=False,
                    pending_sections=sorted(pending),
                    next_action="Rà mục cũ và tiền đề trước; chỉ sửa phần được phép, chưa dùng kết quả cũ để viết tiếp.")
    return gate


def main(argv: list[str] | None = None) -> int:
    from build_prompt import TASKS, load_profile

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project", type=Path, required=True)
    parser.add_argument("--task", choices=TASKS, default="general")
    parser.add_argument("--section")
    args = parser.parse_args(argv)
    try:
        profile = load_profile(args.project / "project.json")
        state_path = args.project / "project_state.json"
        state = load_state(state_path) if state_path.exists() else None
        result = evaluate_gate(profile, state, args.task, section=args.section)
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0 if result["can_execute"] else 1
    except (OSError, ValueError, TypeError) as exc:
        print(json.dumps({"status": "error", "error": str(exc)}, ensure_ascii=False), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
