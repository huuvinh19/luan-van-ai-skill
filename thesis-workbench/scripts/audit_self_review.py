#!/usr/bin/env python3
"""Check consistency of a declared self-review; does not judge the work itself."""
from __future__ import annotations

import argparse
import quality
import re
import json
from pathlib import Path
import sys

JUDGMENTS = {"met", "partly_met", "not_met", "not_checked"}
VERDICTS = {"ready_for_scope", "needs_revision", "not_fully_checked"}
REVIEW_AREAS = {"content", "source_verification", "in_text_citations", "reference_list", "language_presentation"}


def audit_review(report: dict, *, requirements=None, text=None) -> dict:
    if not isinstance(report, dict):
        raise ValueError("Báo cáo phải là JSON object.")
    for key in ("criteria", "findings", "remaining_limits"):
        if not isinstance(report.get(key), list):
            raise ValueError(f"{key} phải là danh sách.")
    issues = []

    def has_text(value) -> bool:
        return isinstance(value, str) and bool(value.strip())

    def flag(code: str, location: str, message: str) -> None:
        issues.append({"code": code, "location": location, "message": message})

    for field in ("scope", "artifact", "review_basis"):
        if not has_text(report.get(field)):
            flag("missing_review_context", field, f"Chưa ghi {field}.")
    if report.get("reviewer_mode") != "same_assistant_separate_pass":
        flag("reviewer_mode_mismatch", "reviewer_mode", "Mẫu này là cùng trợ lý tự rà ở lượt riêng, không phải reviewer độc lập.")
    if not report["criteria"]:
        flag("no_criteria", "criteria", "Chưa có tiêu chí để tự đánh giá.")
    review_type = report.get("review_type", "general")
    if review_type not in ("general", "academic"):
        flag("invalid_review_type", "review_type", "review_type chỉ nhận general hoặc academic.")
    areas_seen = set()
    criteria_ids = set()
    required = {r["id"]: r for r in requirements or [] if r["kind"] == "required"}
    judgments = []
    for index, item in enumerate(report["criteria"], 1):
        if not isinstance(item, dict):
            raise ValueError("Mỗi tiêu chí phải là object.")
        loc = f"criteria[{index}]"
        if review_type == "academic":
            area = item.get("review_area")
            if not isinstance(area, str) or area not in REVIEW_AREAS:
                flag("invalid_review_area", loc, "Tiêu chí học thuật cần review_area thuộc một trong năm nhóm kiểm tra.")
            else:
                areas_seen.add(area)
        cid = item.get("id")
        if not has_text(cid) or cid in criteria_ids:
            flag("invalid_criterion_id", loc, "ID tiêu chí trống hoặc trùng.")
        if isinstance(cid, str):
            criteria_ids.add(cid)
        if not has_text(item.get("criterion")) or not has_text(item.get("reason")):
            flag("missing_criterion_reason", loc, "Cần tiêu chí và lý do đánh giá cụ thể.")
        judgment = item.get("judgment")
        if not isinstance(judgment, str) or judgment not in JUDGMENTS:
            flag("invalid_judgment", loc, "Trạng thái tiêu chí không hợp lệ.")
        judgments.append(judgment)
        if isinstance(cid, str) and cid in required:
            spec = required[cid]
            expected = spec.get("conditions")
            if not expected or not has_text(spec.get("verb")):
                flag("missing_decomposition", loc, "Tách điều kiện và ghi động từ từ đề trước khi chấm.")
                continue
            parts = item.get("conditions", [])
            if not isinstance(parts, list) or not all(isinstance(x, dict) and has_text(x.get("id")) for x in parts):
                raise ValueError("Sai cấu trúc điều kiện.")
            if len(parts) != len(expected) or {x["id"] for x in parts} != set(expected):
                flag("condition_coverage", loc, "Thiếu, thừa hoặc trùng mã điều kiện so với hồ sơ.")
                continue
            statuses = []
            for part in parts:
                status = part.get("judgment")
                statuses.append(status)
                where = loc + "." + part["id"]
                if status not in ("met", "partly_met", "not_met") or not has_text(part.get("reason")):
                    flag("condition_basis", where, "Thiếu trạng thái hoặc lý do.")
                if status != "not_met":
                    quote = part.get("evidence")
                    if not (has_text(part.get("location")) and has_text(quote) and text and quote in text):
                        flag("condition_evidence", where, "Cần vị trí và trích đoạn có trong bản thảo --text.")
                if status != "met" and not has_text(part.get("next_action")):
                    flag("condition_fix", where, "Nêu phần thiếu và cách sửa.")
            derived = ("met" if all(v == "met" for v in statuses) else
                       "not_met" if all(v == "not_met" for v in statuses) else "partly_met")
            if judgment != derived:
                flag("condition_mismatch", loc, "Kết quả phải là " + derived)
        if judgment in ("met", "partly_met", "not_met") and not has_text(item.get("evidence")):
            flag("missing_review_evidence", loc, "Kết luận tiêu chí cần vị trí/bằng chứng.")
        if judgment in ("partly_met", "not_met", "not_checked") and not has_text(item.get("next_action")):
            flag("missing_next_action", loc, "Cần ghi việc sửa/kiểm tra tiếp theo.")
    if required and report.get("grade") is not None and any(
            x.get("id") in required and x.get("judgment") != "met" for x in report["criteria"] if isinstance(x.get("id"), str)):
        flag("incomplete_grade", "grade", "Không cấp mức khi còn thiếu điều kiện bắt buộc.")
    for missing in required.keys() - criteria_ids:
        flag("unmapped_requirement", missing, "Thiếu tiêu chí bắt buộc.")
    missing_areas = REVIEW_AREAS - areas_seen if review_type == "academic" else set()
    if missing_areas:
        flag("missing_review_areas", "criteria", "Chưa ghi kết quả các nhóm: " + ", ".join(sorted(missing_areas)))
    finding_ids = set()
    open_findings = False
    for index, item in enumerate(report["findings"], 1):
        if not isinstance(item, dict):
            raise ValueError("Mỗi lỗi phải là object.")
        loc = f"findings[{index}]"
        fid = item.get("id")
        if not has_text(fid) or fid in finding_ids:
            flag("invalid_finding_id", loc, "ID lỗi trống hoặc trùng.")
        if isinstance(fid, str):
            finding_ids.add(fid)
        for field in ("location", "issue", "action"):
            if not has_text(item.get(field)):
                flag("missing_finding_detail", loc, f"Lỗi cần {field} cụ thể.")
        if item.get("severity") not in ("critical", "major", "minor"):
            flag("invalid_severity", loc, "Mức ảnh hưởng cần critical/major/minor.")
        status = item.get("status")
        if "history" in item or status in quality.FLOW:
            problem = quality.closure_issue(item, report.get("document_version"))
            if problem:
                flag(problem, loc, "Thiếu căn cứ đóng lỗi hoặc lịch sử không hợp lệ.")
            if item.get("requirement_id") not in criteria_ids:
                flag("unlinked_finding", loc, "Không tìm thấy mã yêu cầu.")
                problem = "unlinked_finding"
            if problem or status != "VERIFIED":
                open_findings = True
        elif status == "resolved" and has_text(item.get("verification")):
            if fid in report.get("tracked_errors", []) or (report.get("document_version") and item.get("severity") != "minor"):
                open_findings = True
                flag("legacy_fix", loc, "Kiểm lại lỗi cũ trên phiên bản hiện tại.")
        else:
            open_findings = True
            if status == "resolved":
                flag("unverified_fix", loc, "Thiếu căn cứ kiểm tra sau sửa.")
            elif status != "open":
                flag("invalid_finding_status", loc, "Trạng thái lỗi không hợp lệ.")
    if not all(has_text(x) for x in report["remaining_limits"]):
        flag("invalid_limits", "remaining_limits", "Giới hạn cần ghi bằng chuỗi có nội dung.")
    if "not_checked" in judgments and not report["remaining_limits"]:
        flag("undisclosed_unchecked_item", "remaining_limits", "Có tiêu chí chưa kiểm tra nhưng chưa nêu giới hạn.")
    verdict = report.get("overall_verdict")
    if not isinstance(verdict, str) or verdict not in VERDICTS:
        flag("invalid_overall_verdict", "overall_verdict", "Kết luận chung không hợp lệ.")
    if verdict == "ready_for_scope" and (not judgments or any(x != "met" for x in judgments) or open_findings or missing_areas):
        flag("premature_ready_verdict", "overall_verdict", "Chưa thể ghi sẵn sàng khi tiêu chí chưa đạt/chưa kiểm tra hoặc lỗi còn mở.")
    if verdict == "ready_for_scope":
        for fid in report.get("tracked_errors", []):
            if fid not in finding_ids:
                flag("missing_tracked_error", "findings", f"Thiếu lịch sử lỗi {fid}.")
        for rid in report.get("required_ids", []):
            if rid not in criteria_ids:
                flag("missing_required_check", "criteria", f"Thiếu đối chiếu {rid}.")
        if report.get("recheck"):
            flag("stale_review", "recheck", "Còn phần chưa rà sau thay đổi.")
    grade = report.get("grade")
    if grade is not None:
        basis = report.get("grading_basis")
        if not isinstance(basis, dict) or basis.get("provided") is not True or not has_text(basis.get("source")) or not has_text(basis.get("scale")):
            flag("unsupported_grade", "grading_basis", "Điểm/mức đạt cần thang/rubric thực tế và nguồn được cung cấp.")
        if not isinstance(grade, dict):
            flag("invalid_grade", "grade", "grade cần object hoặc null.")
        else:
            ids = grade.get("criterion_ids")
            if not has_text(grade.get("value")) or not isinstance(ids, list) or not ids or not all(isinstance(x, str) and x in criteria_ids for x in ids):
                flag("grade_without_criteria", "grade", "Điểm cần giá trị và liên kết tiêu chí đã đánh giá.")
        if verdict != "ready_for_scope":
            flag("premature_grade", "grade", "Chưa đủ căn cứ ghi điểm/mức đạt hoàn thành cho phạm vi còn thiếu.")
    return {
        "mechanical_status": "findings" if issues else "clear",
        "issues": issues,
        "semantic_checks": "not_performed",
        "limits": "Chỉ kiểm tra mâu thuẫn và thiếu khai báo. Không xác minh bằng chứng, đọc bài, tính điểm hoặc chứng minh đánh giá không thiên vị.",
    }


def inspect_text(text: str) -> list[dict]:
    """Return locations, never a quality score or a copy of private text."""
    warnings = []
    seen = {}
    for paragraph in re.finditer(r"\S[^\n]*(?:\n(?![ \t]*\n)[^\n]+)*", text):
        line = text.count("\n", 0, paragraph.start()) + 1
        key = " ".join(paragraph.group().split())
        if key in seen:
            warnings.append({"code": "duplicate_paragraph", "line": line, "first_line": seen[key]})
        else:
            seen[key] = line
    for line, value in enumerate(text.splitlines(), 1):
        if re.search(r"\[(?:TODO|TBD|bổ sung|chèn nguồn)\b|\{\{[^}]+\}\}", value, re.I):
            warnings.append({"code": "placeholder", "line": line})
        if re.match(r"\s*(?:assistant|system|user|ghi chú nội bộ|prompt|chatgpt)\s*:", value, re.I):
            warnings.append({"code": "possible_internal_note", "line": line})
    return warnings


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--report", type=Path)
    parser.add_argument("--state", type=Path, help="Đối chiếu báo cáo toàn bài với hồ sơ.")
    parser.add_argument("--text", type=Path, help="Bản văn bản thuần UTF-8 để cảnh báo hình thức.")

    args = parser.parse_args(argv)
    try:
        if not (args.report or args.text):
            parser.error("Cần --report hoặc --text.")
        if args.state and not args.report:
            parser.error("--state cần --report.")
        if args.report:
            report = json.loads(args.report.read_text(encoding="utf-8-sig"))
            if args.state:
                from project_gate import load_state
                state = load_state(args.state)
                memory = state.get("project_memory") or {}
                if state.get("document_version") and state["document_version"] != report.get("document_version"):
                    raise ValueError("Báo cáo khác phiên bản tài liệu.")
                report["review_type"] = "academic"
                current = [x["id"] for x in memory.get("requirements", []) if x["kind"] == "required"]
                for key, values in (("tracked_errors", state.get("tracked_errors", [])), ("required_ids", current)):
                    saved = report.get(key, [])
                    if not isinstance(saved, list) or not all(isinstance(x, str) and x.strip() for x in saved):
                        raise ValueError("Danh sách mã không hợp lệ: " + key)
                    report[key] = sorted(set(saved).union(values))
                report["recheck"] = (report.get("recheck") or state.get("recheck") or not current
                                     or any(n["status"] == "pending" for n in state.get("decisions", []))
                                     or report.get("revision") != memory.get("revision"))
            result = audit_review(report, requirements=memory.get("requirements", []) if args.state else None,
                                  text=args.text.read_text(encoding="utf-8-sig") if args.text else None)
        else:
            result = {"semantic_checks": "not_performed", "issues": [], "mechanical_status": "not_requested"}
        if args.text:
            result["text_warnings"] = inspect_text(args.text.read_text(encoding="utf-8-sig"))
            result["text_limits"] = "Xét theo ngữ cảnh; không tự xóa, không chấm chất lượng hay nhận diện AI."
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 1 if result["issues"] else 0
    except (OSError, ValueError, TypeError) as exc:
        print(json.dumps({"mechanical_status": "error", "error": str(exc)}, ensure_ascii=False), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
