#!/usr/bin/env python3
"""Build the online skill entry point from the workbench rules; no network calls."""
from __future__ import annotations

import argparse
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

## Nạp đúng phần cần làm

Mở [mục 6](thesis-workbench/rules/core.vi.md#6-dung-lượng-và-độ-sâu) khi lập ngân sách từ, viết, rút gọn hay rà; dùng [hồ sơ](thesis-workbench/rules/project-memory.vi.md) khi kiểm tra trạng thái và [quy tắc đóng lỗi](thesis-workbench/rules/review-criteria.vi.md) khi sửa lỗi.

Trước khi xử lý văn bản học thuật ở cả hai chế độ, đọc [mục 3 bắt buộc](thesis-workbench/rules/core.vi.md#3-viết-rõ-ràng-và-nhất-quán) nếu chưa nạp; dùng lại trong lượt biên tập.

Đọc [quy tắc hỏi dự án](thesis-workbench/rules/project-dialogue.vi.md) và [bộ nhớ/prompt](thesis-workbench/rules/project-memory.vi.md) khi bắt đầu hoặc đổi phạm vi. Chỉ mở module tương ứng trong [danh mục](thesis-workbench/prompts/README.md): 01–02 khi tiếp nhận/lập dàn ý, 03–06 khi thật sự nghiên cứu hoặc phân tích, 07 khi viết, 08/14 khi chấm/tự rà, 09 khi xử lý nguồn; 10–13 khi dịch/xuất/tối ưu/làm rõ. Khi rà bài, đọc [năm nhóm kiểm tra](thesis-workbench/rules/review-criteria.vi.md); khi dùng nguồn, đọc [chính sách trích dẫn](thesis-workbench/docs/CITATION_POLICY.md). Đọc [phản biện](thesis-workbench/rules/candid-review.vi.md) khi nhận xét; chi tiết khác xem tài liệu liên kết từ module được chọn.

Không tự nhận đã đọc file hoặc xác minh nguồn nếu chưa làm. Đọc được link GitHub là đủ để áp dụng bằng văn bản, không cần giải nén; giữ dữ liệu cá nhân ngoài repo công khai.
"""


def skill_text() -> str:
    return PREFIX + (WORKBENCH / "rules/entry.vi.md").read_text(encoding="utf-8").strip() + "\n\n" + ROUTE


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    outputs = {ROOT / "SKILL.md": skill_text(), WORKBENCH / "PROMPT_LUAN_VAN.md": assemble("general")}
    stale = [str(path.relative_to(ROOT)) for path, content in outputs.items()
             if not path.exists() or path.read_text(encoding="utf-8") != content]
    if args.check:
        if stale:
            print("Cần sinh lại: " + ", ".join(stale), file=sys.stderr)
            return 1
        print("OK: SKILL.md và prompt tổng khớp quy tắc nguồn.")
        return 0
    for path, content in outputs.items():
        path.write_text(content, encoding="utf-8")
    print("Đã tạo SKILL.md và thesis-workbench/PROMPT_LUAN_VAN.md.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
