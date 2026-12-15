"""Mechanical checks only. No evaluation of prose or model behaviour."""
import hashlib


KINDS = {"hard", "recommended", "flexible", "preference", "unspecified"}
FLOW = {"OPEN": {"FIXED_PENDING_VERIFICATION"},
        "FIXED_PENDING_VERIFICATION": {"VERIFIED", "REOPENED"},
        "VERIFIED": {"REOPENED"}, "REOPENED": {"FIXED_PENDING_VERIFICATION"}}


def text(value):
    return isinstance(value, str) and bool(value.strip())


def bounds(policy):
    if not isinstance(policy, dict) or policy.get("kind") not in KINDS:
        raise ValueError("word_policy.kind không hợp lệ")
    low, high = policy.get("min", 0), policy.get("max")
    if type(low) is not int or low < 0 or (high is not None and (type(high) is not int or high < low or high < 1)):
        raise ValueError("Khoảng từ không hợp lệ.")
    if policy["kind"] == "hard" and (not text(policy.get("source")) or (not low and high is None)):
        raise ValueError("Trần/sàn bắt buộc phải có nguồn và giá trị.")
    return low, high


def budget(profile, state):
    policy = profile.get("word_policy")
    if not policy:
        return {"kind": "unspecified", "legacy_target": profile.get("word_limit")}
    low, high = bounds(policy)
    memory = state.get("project_memory") or {}
    plan = state.get("word_budget", {})
    ids = {x["id"] for x in memory.get("outline", [])}
    if not isinstance(plan, dict) or set(plan) - ids:
        raise ValueError("Kế hoạch từ cần đúng mã dàn ý.")
    minimum = maximum = 0
    for item in plan.values():
        if not isinstance(item, dict) or not text(item.get("reason")):
            raise ValueError("Thiếu căn cứ phân bổ.")
        a, b = item.get("min"), item.get("max")
        if type(a) is not int or type(b) is not int or not 0 <= a <= b:
            raise ValueError("Khoảng từ từng mục không hợp lệ.")
        minimum += a
        maximum += b
    hard = policy["kind"] == "hard"
    complete = bool(ids) and set(plan) == ids
    conflict = hard and ((high is not None and minimum > high) or (complete and maximum < low))
    actual = state.get("word_count")
    if actual is not None and type(actual) is not int:
        raise ValueError("word_count phải là số nguyên.")
    if actual is not None and actual < 0:
        raise ValueError("word_count âm.")
    checked = (actual is not None and text(policy.get("scope")) and text(state.get("count_basis"))
               and text(state.get("document_version")) and state.get("count_version") == state["document_version"])
    return {"kind": policy["kind"], "planned": [minimum, maximum], "missing": sorted(ids - set(plan)),
            "conflict": conflict, "count_status": "unchecked" if not checked else
            "outside" if actual < low or (high is not None and actual > high) else "within",
            "blocks_submission": hard and (conflict or not checked or actual < low or
                                           (high is not None and actual > high))}


def closure_issue(row, version):
    history = row.get("history")
    if not isinstance(history, list) or not history or not all(text(row.get(k)) for k in
            ("id", "requirement_id", "location", "issue", "evidence", "action")):
        return "missing_finding_detail"
    previous = fixed_version = None
    for event in history:
        if not isinstance(event, dict) or not text(event.get("version")):
            return "missing_version"
        status = event.get("status")
        if not isinstance(status, str) or status not in (FLOW[previous] if previous else {"OPEN"}):
            return "invalid_transition"
        if status == "VERIFIED" and (not text(event.get("verification")) or
                                     event["version"] != fixed_version):
            return "unverified_fix"
        if status == "FIXED_PENDING_VERIFICATION":
            fixed_version = event["version"]
        previous = status
    if previous != row.get("status"):
        return "stale_status"
    if previous == "VERIFIED" and version != history[-1]["version"]:
        return "stale_verification"
    return None


def digest(data):
    return hashlib.sha256(data).hexdigest()


def execution_status(root, receipt, prompt, revision=None):
    """Verify local assembly inputs only; a receipt is not runtime telemetry."""
    if not isinstance(receipt, dict) or not receipt.get("inputs"):
        return "UNVERIFIED"
    if receipt.get("revision") != revision or receipt.get("prompt_sha256") != digest(prompt):
        return "UNVERIFIED"
    if not text(receipt.get("selected")) or not isinstance(receipt["inputs"], dict):
        return "UNVERIFIED"
    from build_prompt import TASKS
    module = TASKS.get(receipt["selected"])
    required = {"VERSION", "rules/entry.vi.md", "config/module-routing.json", "prompts/" + str(module)}
    from web_runtime import HWQG, load_routes
    if module and HWQG in load_routes(root, check_files=False)[receipt["selected"]]["resources"]:
        required.update({HWQG, "rules/core.vi.md"})
    if not module or not required.issubset(receipt["inputs"]):
        return "UNVERIFIED"
    if not (root / "VERSION").is_file() or receipt.get("version") != (root / "VERSION").read_text(encoding="utf-8").strip():
        return "UNVERIFIED"
    for name, expected in receipt["inputs"].items():
        path = (root / name).resolve()
        if not path.is_relative_to(root.resolve()) or not path.is_file() or digest(path.read_bytes()) != expected:
            return "UNVERIFIED"
    return "LOADED"
