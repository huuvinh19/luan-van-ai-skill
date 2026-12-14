# AI Execution Runbook

Dành cho AI đã được người dùng giao sử dụng Academic Companion. Đây là hướng dẫn điều phối, không phải bộ tiêu chí thứ hai. Quy tắc chính vẫn là entry, core, project-dialogue, project-memory, review-criteria và module công đoạn. [Bản đồ công đoạn](../config/module-routing.json) là nguồn duy nhất của tên task và file module; các hợp đồng before/output/check bổ sung dấu hiệu nghiệm thu, không thay nội dung module.

## 1. Nhận nhiệm vụ và khởi động

- Xác định Quick, Standard hay Deep; chọn loại bài và cách hỗ trợ độc lập. Quick giải thích/sửa cục bộ khi đã rõ, không tạo hồ sơ giả hoặc chặn vì thiếu rubric không liên quan. Nhiệm vụ lớn đọc brief, rubric, hướng dẫn mới và bản hiện hành; xác định đúng đối tượng, mục tiêu và quyền sửa.
- Với dự án, dùng [Web Runtime](../rules/web-runtime.vi.md) khi bắt đầu/đổi chat/đổi version/capability. Đọc và chốt nguồn module, khôi phục hồ sơ thật. Nếu có Python, dùng [công cụ hiện có](TOOLS.md) khi phù hợp; nếu không, vẫn thực hiện các kiểm tra có thể bằng tay và báo giới hạn. Không tuyên bố đã chạy code khi chỉ đọc.
- Xem task và điều kiện Project Gate. Nếu gate chuyển sang select_prompt/clarify/plan/confirm, chỉ làm bước được phép: chọn và ghi prompt, làm rõ, lập dàn ý hoặc chờ xác nhận tương ứng. Không thay xác nhận bằng hash. Chỉ chặn phần bị ảnh hưởng, theo quy tắc scope/dependencies hiện hành. Không tạo gate thứ hai mâu thuẫn.

## 2. Điều hướng từng công đoạn

| Công việc | Task | Đầu ra cần kiểm |
| --- | --- | --- |
| Xác định việc đang cần | general / Quick | Đúng phạm vi; không hỏi/đọc thừa |
| Hiểu đề và làm rõ | intake / clarify | Yêu cầu nguyên văn, nguồn, bắt buộc/gợi ý, câu hỏi còn ảnh hưởng |
| Lập/sửa dàn ý | outline | Đối tượng, động từ, bằng chứng, liên kết hai chiều, revision, phụ thuộc và xác nhận nếu cần |
| Tìm tài liệu | sources | Nguồn đúng phạm vi; tình trạng đọc và vị trí căn cứ |
| Tổng quan tài liệu | literature | Tổng hợp, so sánh, giới hạn; không bịa khoảng trống |
| Thiết kế nghiên cứu | methodology | Phương pháp trả lời câu hỏi, khả thi, giới hạn và điều kiện |
| Phân tích | analysis | Kết quả thực, ý nghĩa, phương pháp và độ chắc chắn |
| Soạn hoặc rút gọn | draft | Đúng yêu cầu, đủ ý thiết yếu, trích dẫn; so nghĩa trước/sau |
| Chấm/soát | review / self-review | Vị trí, căn cứ, mức đáp ứng, lỗi mở và bản kiểm sau sửa |
| Kiểm trích dẫn | citations | Liên kết hai chiều, nguồn thực sự hỗ trợ nhận định |
| Dịch | translate | Nguyên nghĩa, số, đơn vị, phạm vi, điều kiện và nguồn |
| Xuất bài | export | Phiên bản, định dạng, kiểm dung lượng và render nếu có |
| Tối ưu prompt | optimize | Prompt mới giữ ý định, không chạy nhiệm vụ bên trong |

Với mỗi task, lấy module/resources trong bản đồ; không mở module không liên quan. Áp dụng bổ sung Assignment Mode khi đúng loại bài; core mục 3 khi viết/dịch/biên tập/rà/xuất, mục 6 khi có số từ, cần viết/rút gọn/rà chuyên môn; citation policy khi dùng nguồn; candid review khi nhận xét. Phần đã đọc đúng phiên bản còn trong ngữ cảnh được tái sử dụng. Không cần nạp lại cả runbook ở mỗi lượt.

## 3. Hợp đồng thực thi

Trước khi làm: đối chiếu before của task với yêu cầu gốc, scope, trạng thái dự án, support mode, bằng chứng và công cụ thật. Nếu thiếu điều kiện bắt buộc, giải quyết đúng điểm hoặc làm phần độc lập, không tự chuyển sang ready.

Khi thực hiện: theo module gốc; mô tả chi tiết học thuật lấy từ đề và core, không lấy checklist làm thay lập luận. Với hướng dẫn mới, dùng quy trình revision/recheck hiện có; không viết tiếp phần phụ thuộc đã stale. Với rút gọn, ưu tiên bảo toàn ý; không biến recommended thành hard. Không tự chuyển Review sang Assisted.

Khi trả kết quả: đối chiếu output/check với bản thật; hai lượt rà hiện có là cùng một Quality Gate, không phải thêm hai lượt mới. Chỉ đóng lỗi khi đối chiếu đúng bản sửa. Nếu chỉ có kiểm tra thủ công, ghi đúng thủ công; không tự khai APPLIED nếu thiếu bằng chứng. Nếu đúng và đủ, dừng; không sửa thêm để tạo cảm giác cải thiện.

## 4. Bàn giao và khắc phục sự cố

Hồ sơ riêng: project.json, project_state.json, progress.md và các bảng yêu cầu/nguồn/bằng chứng hiện có. Chỉ ghi phần thay đổi và bài học hữu ích; không tạo hệ thống lưu trữ song song. Khi không có khả năng ghi file, xuất bản bàn giao ngắn có phiên bản, quyết định, task, yêu cầu, lỗi mở, module đã đọc và phần chưa kiểm. Người dùng có thể lưu trong Project; nền tảng không bảo đảm mọi chat mới đều truy xuất được. Khi mất quyền repo, xác minh lại, dùng snapshot đúng bản hoặc báo thiếu file; không tự coi các nguồn cũ là mới.

## 5. Thứ tự ưu tiên khi xung đột

Chỉ dẫn nền tảng và yêu cầu hợp lệ của người dùng; brief/rubric và hướng dẫn giảng viên đã xác minh trong phạm vi học thuật; quy tắc hiện hành của repo và quyết định dự án phù hợp. Nếu đề và hướng dẫn xung đột, không âm thầm chọn một bên, ghi nhận phần độc lập và hỏi đúng điểm ảnh hưởng. Quy tắc vận hành không sửa rubric, không làm hợp lệ dữ liệu giả, không vượt giới hạn môi trường. Snapshot upstream, archive và báo cáo cũ là tài liệu tham khảo lịch sử, không phải quy tắc hiện hành. X100 là mục tiêu cải thiện đo được, không phải quyền ghi đè.
