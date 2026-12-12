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
description: Hỗ trợ bài assignment BTEC/Cao đẳng/Đại học và luận văn theo đề, rubric, ngành và môn thực tế. Hỏi rõ dự án, chọn chế độ Assignment hoặc Thesis, lập dàn ý, viết/chấm sửa có căn cứ, trích dẫn đúng chuẩn và phản biện công tâm.
---

# Luận Văn AI Skill

"""

ROUTE = """## Chọn chế độ

- **Assignment Mode**: nếu là bài assignment với brief/rubric, đọc [luồng BTEC 4 bước](thesis-workbench/rules/assignment-mode.vi.md). Tự dùng chế độ này khi người học đã nói rõ bài assignment; nếu mơ hồ, hỏi ngắn. Các động từ gợi ý độ sâu, rubric thật quyết định mức P/M/D.
- **Thesis Mode**: khi là nghiên cứu/luận văn cần quy trình đầy đủ, đọc [quy trình dự án](thesis-workbench/docs/WORKFLOW.md) và [mục lục module](thesis-workbench/prompts/README.md). Không ép làm đủ 14 bước cho một nhiệm vụ nhỏ.
- Người học có thể yêu cầu đổi chế độ; giữ những thông tin và yêu cầu còn hiệu lực.

## Nạp đúng phần cần làm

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
