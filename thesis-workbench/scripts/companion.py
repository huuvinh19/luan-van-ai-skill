"""Local project operations. No network, implicit writes or semantic grading."""
import argparse
import copy
import json
from pathlib import Path

TYPES = {"auto", "btec", "assignment", "research", "technical", "essay", "report", "group", "other"}
SUPPORT = {"assisted", "collaborative", "review"}
LESSON = ("id", "issue", "basis", "cause", "replacement", "check", "scope", "exceptions", "status")


def filled(item, fields):
    return isinstance(item, dict) and all(isinstance(item.get(k), str) and item[k].strip() for k in fields)


def address(state):
    pref = state.get("conversation", {})
    if pref.get("confirmed") is True and not pref.get("disabled"):
        if pref.get("address") in ("Anh", "Chị", "tao/mày"):
            return pref["address"]
        if pref.get("adult") is True and pref.get("address") in ("Bae", "Cục cưng", "Tình yêu"):
            return pref["address"]
    return "bạn"


def validate(state):
    if any(k in state for k in ("mentor", "mentor_mode")):
        raise ValueError("Tính năng chưa phát hành.")
    if state.get("support", "assisted") not in SUPPORT:
        raise ValueError("Chỉ dùng assisted, collaborative hoặc review.")
    for key in ("conversation", "document_style"):
        if not isinstance(state.get(key, {}), dict):
            raise ValueError(key)
    for key in ("changes", "feedback"):
        if not isinstance(state.get(key, []), list):
            raise ValueError(key)
    if not all(isinstance(change, dict) for change in state.get("changes", [])):
        raise ValueError("Mỗi thay đổi cần object.")
    memory = state.get("project_memory") or {}
    rows = memory.get("outline", [])
    if "decisions" in state:
        if not filled(state, ("project_id",)) or not isinstance(state["decisions"], list):
            raise ValueError("Hồ sơ quyết định thiếu mã dự án hoặc sai cấu trúc.")
        for note in state["decisions"]:
            if (not filled(note, ("key", "value", "source", "status"))
                    or note["status"] not in ("active", "pending", "history", "superseded")
                    or not isinstance(note.get("sections"), list)
                    or not all(isinstance(i, str) for i in note["sections"])):
                raise ValueError("Quyết định không hợp lệ.")
    deps = {row["id"]: row.get("depends_on", []) for row in rows}
    done = set()
    while len(done) < len(rows):
        ready = {k for k, v in deps.items() if isinstance(v, list)
                 and all(isinstance(i, str) and i in done for i in v)}
        if not ready - done:
            raise ValueError("Phụ thuộc vòng, sai kiểu hoặc thiếu mục.")
        done.update(ready)
    if "revision" in memory and (type(memory["revision"]) is not int or memory["revision"] < 1):
        raise ValueError("revision phải là số nguyên dương.")
    pending = state.get("recheck", {})
    if not isinstance(pending, dict) or set(pending) - set(deps):
        raise ValueError("Mục cần rà không tồn tại.")


def outline_gaps(memory):
    gaps = []
    reqs = {x["id"]: x for x in memory["requirements"]}
    if not memory.get("revision"):
        gaps.append("Chưa ghi phiên bản dàn ý.")
    for rid, row in reqs.items():
        if not filled(row, ("verb", "subject", "scope", "evidence_needed")):
            gaps.append(rid + ": thiếu động từ, đối tượng, phạm vi hoặc căn cứ.")
    for section in memory["outline"]:
        subjects = section.get("subjects")
        if not filled(section, ("purpose", "check")) or not isinstance(subjects, list):
            gaps.append(section["id"] + ": thiếu mục đích, đối tượng hoặc cách kiểm.")
        elif any(reqs[i].get("subject") not in subjects for i in section["requirement_ids"]):
            gaps.append(section["id"] + ": sai đối tượng liên kết.")
    return gaps


def closure(rows, ids, reverse=False):
    found = set(ids)
    if not found or found - {x["id"] for x in rows}:
        raise ValueError("Mã mục không tồn tại.")
    while True:
        before = len(found)
        for row in rows:
            deps = row.get("depends_on", [])
            if reverse and row["id"] in found:
                found.update(deps)
            if not reverse and found.intersection(deps):
                found.add(row["id"])
        if before == len(found):
            return sorted(found)


def revise(state, event):
    result = copy.deepcopy(state)
    m = result["project_memory"]
    if not isinstance(m, dict) or type(m.get("revision")) is not int:
        raise ValueError("Cần migration dàn ý cũ trước khi thay phiên bản.")
    if not filled(event, ("source", "reason", "kind")) or event.get("revision") != m.get("revision"):
        raise ValueError("Thiếu căn cứ hoặc dùng sai phiên bản.")
    kind = event["kind"]
    if kind not in ("reinforce", "change", "foundation"):
        raise ValueError("Phân loại hướng dẫn trước.")
    for field in ("requirements", "outline"):
        if not isinstance(event.get(field, []), list) or not all(filled(x, ("id",)) for x in event.get(field, [])):
            raise ValueError("Danh sách thay đổi không hợp lệ.")
    affected = []
    if kind == "reinforce" and (event.get("requirements") or event.get("outline")):
        raise ValueError("Không gắn thay đổi dàn ý vào sự kiện chỉ củng cố.")
    if kind != "reinforce":
        if kind == "foundation" and not filled(event, ("approval",)):
            raise ValueError("Cần xác nhận thay đổi nền tảng.")
        old = m["outline"]
        reqs = {x["id"]: x for x in m["requirements"]}
        sections = {x["id"]: x for x in old}
        changed = {x["id"] for x in event.get("requirements", [])}
        touched = {x["id"] for x in event.get("outline", [])}
        if any(reqs[key]["kind"] == "required" and row.get("kind") != "required"
               for row in event.get("requirements", []) for key in [row["id"]] if key in reqs) and kind != "foundation":
            raise ValueError("Không hạ yêu cầu bắt buộc khi chưa xác nhận thay đổi nền tảng.")
        if not changed and not touched:
            raise ValueError("Thiếu thay đổi.")
        for row in event.get("requirements", []):
            reqs[row["id"]] = row
        for row in event.get("outline", []):
            sections[row["id"]] = row
        m.update(requirements=list(reqs.values()), outline=list(sections.values()), revision=m["revision"] + 1)
        touched.update(x["id"] for x in old + m["outline"] if changed.intersection(x["requirement_ids"]))
        from project_gate import validate_memory
        validate_memory(result)
        validate(result)
        affected = closure(m["outline"], touched)
        result.setdefault("recheck", {}).update(dict.fromkeys(affected, m["revision"]))
        # Preserve provenance, never manufacture confirmation of the new revision.
        result["previous_confirmation"] = result.get("user_confirmation")
        result["user_confirmation"] = None
        if len(changed) != len(event.get("requirements", [])) or len({x["id"] for x in event.get("outline", [])}) != len(event.get("outline", [])):
            raise ValueError("Thay đổi trùng mã.")
    result.setdefault("changes", []).append({**event, "affected": affected, "new_revision": m["revision"],
                                            "prior_outline": state["project_memory"] if affected else None})
    return result


def merge(existing, incoming):
    result = copy.deepcopy(existing)
    for row in incoming:
        if (not filled(row, LESSON) or row["scope"] != "shared" or row["status"] != "active"
                or row.get("approved") is not True or row.get("redacted") is not True):
            raise ValueError("Chỉ trao đổi bài học chung đã duyệt và ẩn danh.")
        clean = {k: row[k] for k in (*LESSON, "approved", "redacted")}
        for prior in result:
            if not isinstance(prior, dict):
                continue
            if prior.get("id") == clean["id"]:
                if prior != clean:
                    raise ValueError("Xung đột mã bài học; đối chiếu trước khi nhập.")
                break
            if (prior.get("scope") == "shared" and prior.get("issue", "").strip().casefold()
                    == clean["issue"].strip().casefold()):
                if any(prior.get(k) != clean[k] for k in LESSON if k != "id"):
                    raise ValueError("Bài học tương tự nhưng khác căn cứ; cần hợp nhất thủ công.")
                break
        else:
            result.append(clean)
    return result


def remember(state, event):
    """Upsert one durable decision in a project-bound state snapshot."""
    if not filled(event, ("project_id", "key", "value", "source", "status")):
        raise ValueError("Thiếu dự án, mã, nội dung, nguồn hoặc trạng thái.")
    if state.get("project_id") != event["project_id"]:
        raise ValueError("Sai dự án; đặt project_id trong hồ sơ trước.")
    rows = state["project_memory"]["outline"]
    all_ids = {row["id"] for row in rows}
    scope = event.get("sections", [])
    if not isinstance(scope, list) or any(not isinstance(i, str) or i not in all_ids for i in scope):
        raise ValueError("Mục ngoài dàn ý.")
    status = event["status"]
    if status not in ("active", "pending", "history"):
        raise ValueError("Trạng thái không hợp lệ.")
    result = copy.deepcopy(state)
    key = " ".join(event["key"].casefold().split())
    note = {k: " ".join(event[k].split()) for k in ("value", "source")}
    note.update(sections=sorted(set(scope)), key=key, status=status)
    notes = result.setdefault("decisions", [])
    matching = [n for n in notes if n["key"] == key and n["sections"] == note["sections"]]
    if note in matching:
        return result
    for old in matching:
        if old["status"] == status or (status == "active" and old["status"] == "pending"):
            old["status"] = "superseded"
    notes.append(note)
    if status == "active":
        affected = closure(rows, scope or all_ids)
        result.setdefault("recheck", {}).update(dict.fromkeys(affected, result["project_memory"]["revision"]))
    return result


def recall(state, ids=None):
    if "decisions" not in state:
        return
    notes = state.pop("decisions")
    for status, name in (("active", "active_decisions"), ("pending", "questions_only")):
        state[name] = [n for n in notes if n["status"] == status and
                       (ids is None or not n["sections"] or set(n["sections"]).intersection(ids))]


def main():
    from project_gate import load_state, validate_state
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("operation", choices=["revise", "remember", "export", "import"])
    parser.add_argument("state", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--input", type=Path)
    args = parser.parse_args()
    state = load_state(args.state)
    lessons = state.get("learning_lessons", [])
    root = Path(__file__).resolve().parents[2]
    if args.output.resolve().is_relative_to(root):
        parser.error("Chọn đầu ra riêng ngoài repo.")
    if args.operation == "export":
        result = merge([], [x for x in lessons if isinstance(x, dict) and x.get("scope") == "shared"
                            and x.get("status") == "active" and x.get("approved") is True
                            and x.get("redacted") is True])
    else:
        if not args.input:
            parser.error("Cần --input.")
        data = json.loads(args.input.read_text(encoding="utf-8"))
        if args.operation == "revise":
            result = revise(state, data)
        elif args.operation == "remember":
            result = remember(state, data)
        else:
            state["learning_lessons"] = merge(lessons, data)
            result = state
        validate_state(result)
    with args.output.open("x", encoding="utf-8") as stream:
        json.dump(result, stream, indent=2, ensure_ascii=False)


if __name__ == "__main__":
    main()
