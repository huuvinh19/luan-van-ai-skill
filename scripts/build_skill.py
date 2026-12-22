#!/usr/bin/env python3
"""Build the online skill entry point from the workbench rules; no network calls."""
from __future__ import annotations

import argparse
import hashlib
import json
import zipfile
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
WORKBENCH = ROOT / "thesis-workbench"
sys.path.insert(0, str(WORKBENCH / "scripts"))
from build_prompt import assemble

PREFIX = """---
name: luan-van-ai-skill
description: Academic Companion hỗ trợ học tập đa ngành, bài tập, BTEC, báo cáo, dự án kỹ thuật, nghiên cứu và luận văn. Giải thích, đồng viết, soạn thảo hoặc phản biện theo đề và bằng chứng.
---

"""

ROUTE = """## Điều hướng

- Với dự án đã chọn repo, xem [Web Runtime](thesis-workbench/rules/web-runtime.vi.md), [runbook](thesis-workbench/docs/AI_EXECUTION_RUNBOOK.md) và [bản đồ task](thesis-workbench/config/module-routing.json) khi khởi động/đổi công đoạn; không nạp tất cả mỗi lượt.
- Với câu hỏi đơn lẻ, dùng quy tắc trên. Khi cần cá nhân hóa, đọc [giọng trao đổi](thesis-workbench/rules/candid-review.vi.md).
- Assignment Mode: [bài tập và BTEC](thesis-workbench/rules/assignment-mode.vi.md). Thesis Mode: [nghiên cứu](thesis-workbench/docs/WORKFLOW.md). Dự án kỹ thuật chọn module theo đầu ra, không bắt buộc quy trình luận văn.
- Khi lập hoặc đổi dàn ý, đọc [kiểm định và phiên bản](thesis-workbench/prompts/02-outline.md); rà lại các mục bị ảnh hưởng trước khi dùng tiếp.

Theo việc đang làm, chỉ mở hướng dẫn bổ trợ tương ứng: [nghiên cứu](skills/academic-research-vietnamese/guide.md), [tối ưu prompt](skills/prompt-optimizer/guide.md), [phản biện](skills/candid-academic-mentor/guide.md). Ưu tiên đề và quy tắc dự án khi có khác biệt.

## Nạp đúng phần cần làm

Khi soạn, sửa, dịch, chấm hoặc xuất, dùng [mục 3 bắt buộc](thesis-workbench/rules/core.vi.md#3-viết-rõ-ràng-và-nhất-quán) và [HWQG](thesis-workbench/rules/human-like-writing.vi.md) trong cùng lượt biên tập. Quick chỉ xét câu được giao theo ngữ cảnh, không in bảng kiểm. Dùng [mục 6](thesis-workbench/rules/core.vi.md#6-dung-lượng-và-độ-sâu) cho dung lượng và độ sâu.

Đọc [quy tắc hỏi dự án](thesis-workbench/rules/project-dialogue.vi.md) và [bộ nhớ/prompt](thesis-workbench/rules/project-memory.vi.md) khi bắt đầu hoặc đổi phạm vi. Chỉ mở module tương ứng trong [danh mục](thesis-workbench/prompts/README.md): 01–02 khi tiếp nhận/lập dàn ý, 03–06 khi thật sự nghiên cứu hoặc phân tích, 07 khi viết, 08/14 khi chấm/tự rà, 09 khi xử lý nguồn; 10–13 khi dịch/xuất/tối ưu/làm rõ. Khi rà bài, đọc [năm nhóm kiểm tra](thesis-workbench/rules/review-criteria.vi.md); khi dùng nguồn, đọc [chính sách trích dẫn](thesis-workbench/docs/CITATION_POLICY.md). Đọc [phản biện](thesis-workbench/rules/candid-review.vi.md) khi nhận xét; chi tiết khác xem tài liệu liên kết từ module được chọn.

Không tự nhận đã đọc file hoặc xác minh nguồn nếu chưa làm. Chỉ áp dụng phần đã đọc được; giữ dữ liệu cá nhân ngoài repo công khai.
"""


def skill_text() -> str:
    return PREFIX + (WORKBENCH / "rules/entry.vi.md").read_text(encoding="utf-8").strip() + "\n\n" + ROUTE


def package(target: Path) -> None:
    if target.resolve().is_relative_to(ROOT):
        raise ValueError("Ghi ZIP ngoài repo.")
    manifest = (ROOT / "SOURCE_MANIFEST.json").read_bytes()
    items = {"SOURCE_MANIFEST.json": manifest}
    for name, digest in json.loads(manifest)["files_sha256"].items():
        path = ROOT / name
        if (not path.resolve().is_relative_to(ROOT) or path.resolve().relative_to(ROOT).as_posix() != name
                or "\\" in name or ":" in name or name in items):
            raise ValueError("Đường dẫn không hợp lệ: " + name)
        data = path.read_bytes()
        if hashlib.sha256(data).hexdigest() != digest:
            raise ValueError("Sai SHA-256: " + name)
        items[name] = data
    if not {"SKILL.md", "thesis-workbench/VERSION", "scripts/build_skill.py"} <= items.keys():
        raise ValueError("Thiếu thành phần chính.")
    with zipfile.ZipFile(target, "x") as archive:
        for name, data in sorted(items.items()):
            info = zipfile.ZipInfo("luan-van-ai-skill/" + name)
            info.external_attr = 0o100644 << 16
            archive.writestr(info, data, compress_type=zipfile.ZIP_DEFLATED)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--package", type=Path, help="Kiểm tra rồi đóng gói theo manifest vào ZIP mới.")
    args = parser.parse_args()
    outputs = {ROOT / "SKILL.md": skill_text(), WORKBENCH / "PROMPT_LUAN_VAN.md": assemble("general")}
    stale = [str(path.relative_to(ROOT)) for path, content in outputs.items()
             if not path.exists() or path.read_text(encoding="utf-8") != content]
    if args.check or args.package:
        if stale:
            print("Cần sinh lại: " + ", ".join(stale), file=sys.stderr)
            return 1
        if args.package:
            try:
                package(args.package)
            except (OSError, ValueError, KeyError) as exc:
                print(str(exc), file=sys.stderr)
                return 1
        print("OK: SKILL.md và prompt tổng khớp quy tắc nguồn.")
        return 0
    for path, content in outputs.items():
        path.write_text(content, encoding="utf-8")
    print("Đã tạo SKILL.md và thesis-workbench/PROMPT_LUAN_VAN.md.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
