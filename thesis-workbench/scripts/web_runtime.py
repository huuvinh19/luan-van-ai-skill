"""Task contracts and declared capability plans; never calls a model or network."""
import json
from pathlib import Path, PurePosixPath

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = "config/module-routing.json"
FIELDS = {"module", "resources", "before", "output", "check"}


def nonempty(value):
    return isinstance(value, str) and bool(value.strip())


def load_routes(root=ROOT, read=None, *, check_files=True):
    root = Path(root)
    path = root / MANIFEST
    routes = json.loads(read(path) if read else path.read_text(encoding="utf-8"))
    if not isinstance(routes, dict) or not routes or "quick" in routes:
        raise ValueError("Invalid route catalog; Quick is not a project task.")
    modules = set()
    for task, row in routes.items():
        if task in {"mentor", "academic-mentor"} or not nonempty(task) or not isinstance(row, dict) or set(row) != FIELDS:
            raise ValueError("Invalid route: " + str(task))
        if any(not nonempty(row[k]) for k in ("module", "before", "output", "check")):
            raise ValueError("Incomplete contract: " + task)
        module = row["module"]
        if PurePosixPath(module).name != module or not module.endswith(".md") or module in modules:
            raise ValueError("Invalid or duplicate task module: " + task)
        modules.add(module)
        resources = row["resources"]
        if not isinstance(resources, list) or any(not nonempty(p) for p in resources):
            raise ValueError("Invalid resources: " + task)
        paths = ["prompts/" + module, *resources]
        if len(set(paths)) != len(paths):
            raise ValueError("Duplicate route resource: " + task)
        for name in paths:
            rel = PurePosixPath(name)
            target = root / name
            if (rel.is_absolute() or ".." in rel.parts or "\\" in name or
                    (check_files and not target.resolve().is_relative_to(root.resolve())) or
                    (not rel.parts or rel.parts[0] not in {"prompts", "rules", "docs"}) or
                    (check_files and not target.is_file())):
                raise ValueError("Unavailable or unsafe route resource: " + name)
    return routes


def task_map(routes):
    return {task: row["module"] for task, row in routes.items()}


HWQG = "rules/human-like-writing.vi.md"
TASKS = task_map(load_routes(check_files=False))


def writing_gate(read, root=ROOT):
    source = read(root / HWQG)
    lines = [line[2:] for line in source.splitlines() if line.startswith("- HW")]
    if [line.split(":")[0] for line in lines] != [f"HW{i:02}" for i in range(1, 43)]:
        raise ValueError("HWQG: thiếu, trùng hoặc đổi thứ tự mã.")
    return "HWQG · tín hiệu theo ngữ cảnh, không cấm từ hay suy tác giả. Ghi mỗi lỗi một lần.\n" + "\n".join(lines)


def contract_text(routes, task):
    row = routes[task]
    return ("# Execution contract (selected task)\n\n"
            "Before: " + row["before"] + "\nOutput: " + row["output"] +
            "\nCheck: " + row["check"] +
            "\nUse the original requirements and existing project gate; this contract cannot override either.")


def plan(routes, task, *, source, python=False, persist=False, render=False):
    """Return a plan from declared capabilities, not a connection or execution receipt."""
    if source not in {"repo", "snapshot", "unverified"}:
        raise ValueError("Source must be repo, snapshot or unverified.")
    if task == "quick":
        return {"task": task, "paths": [], "access": "NOT_REQUIRED",
                "application": "UNVERIFIED", "semantic_checks": "not_performed"}
    if task not in routes:
        raise ValueError("Unknown selected task: " + str(task))
    row = routes[task]
    available = source != "unverified"
    return {"task": task, "paths": ["prompts/" + row["module"], *row["resources"]],
            "access": {"repo": "DIRECT", "snapshot": "FALLBACK", "unverified": "BLOCKED"}[source],
            "mechanical_check": "AVAILABLE_NOT_RUN" if python and available else "MANUAL_LIMITED" if available else "NOT_RUN",
            "persistence": "AVAILABLE_NOT_SAVED" if persist else "HANDOFF_REQUIRED",
            "render": "AVAILABLE_NOT_RUN" if render else "NOT_CHECKED",
            "application": "UNVERIFIED", "semantic_checks": "not_performed"}


def record_issues(record, *, version, revision, task, document_version, commit=None):
    """Detect stale claims only; matching metadata is not proof of compliance."""
    if not isinstance(record, dict):
        return ["invalid_record"]
    expected = dict(version=version, revision=revision, task=task, document_version=document_version)
    if commit is not None:
        expected["commit"] = commit
    issues = ["stale_or_missing_" + key for key, value in expected.items()
              if key not in record or record[key] != value]
    status = record.get("status")
    if not isinstance(status, str) or status not in {"REFERENCE_ONLY", "LOADED", "APPLIED", "UNVERIFIED"}:
        issues.append("invalid_status")
    if isinstance(status, str) and status in {"LOADED", "APPLIED"}:
        paths = record.get("loaded_paths")
        module = TASKS.get(task)
        if not isinstance(paths, list) or not module or "prompts/" + module not in paths:
            issues.append("missing_module_record")
    if status == "APPLIED" and not nonempty(record.get("evidence")):
        issues.append("missing_application_evidence")
    return issues
