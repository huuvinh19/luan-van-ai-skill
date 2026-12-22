# Bản đồ kiểm toán · Academic Companion

Cơ sở RC3 (#2 a899f76) và HWQG (#3 9a800d4), cùng main 79c2fd6. Ma trận CSV liệt kê đường dẫn, vai trò, dung lượng, mục đích/hợp đồng, import và liên kết tĩnh. Đọc theo nhóm dưới đây cho điều kiện, ưu tiên và phụ thuộc động. Đường dẫn do mã ghép khi chạy không nhất thiết là liên kết Markdown.

| Nhóm | Kích hoạt và đầu vào → đầu ra | Phụ thuộc / thẩm quyền |
|---|---|---|
| generated | build_skill + build_prompt → SKILL và PROMPT | Sinh từ entry, core, module; không sửa trực tiếp |
| config | VERSION, metadata, danh mục, CI → định danh, tuyến, kiểm tra bản dựng | module-routing.json quyết định task; manifest kiểm tệp, không quyết định học thuật |
| script | hồ sơ → project_gate → build_prompt → đầu ra được phép | companion quản lý đồ thị, quality kiểm khai báo, web_runtime chọn tài nguyên; audit_project và audit_self_review kiểm chéo |
| rule | entry điều phối → quy tắc theo nhiệm vụ | core cho 6 nhóm, review-criteria cho 5 nhóm, HWQG cho tín hiệu lượt 2; không chấm ba lần |
| task | câu hỏi, đề, bằng chứng → sản phẩm theo before/output/check | chỉ module sau gate, mở phần cần thiết; xem config/module-routing.json |
| schema | templates → dữ liệu dự án riêng | project.json: phạm vi; project_state: yêu cầu và dàn ý gốc; claims + sources: bản đồ căn cứ; CSV yêu cầu: bảng đối chiếu; self-review: kết quả có phiên bản |
| guide | README, AGENTS, docs → thao tác | tài liệu mô tả; quy định đang hiệu lực ưu tiên hơn ví dụ và hồ sơ lịch sử |
| optional | skills/* → chỉ dẫn chuyên biệt khi chọn riêng | không tự bật, không thay luật dự án; TS là trích liệu, không chạy |
| provenance / history | giấy phép, snapshot, archive, reviews → truy xuất nguồn, tái kiểm | không dùng làm lệnh hoặc bằng chứng đạt của phiên bản hiện tại |
| demo / test | dữ liệu giả lập → kiểm hồi quy | không đưa sang bài thật |
| disabled | nguyên mẫu ngoài danh mục | Mentor chưa phát hành |

Dòng xử lý: đề và quyết định hiện hành → chọn loại bài, độ sâu và cách hỗ trợ độc lập → lấy phần hồ sơ cần thiết → kiểm lỗ hổng → chọn prompt → hỏi đúng phần thiếu → lập, kiểm định và xác nhận dàn ý khi cần → nghiên cứu, thực hiện → rà căn cứ, rồi biên tập → sửa và kiểm phụ thuộc → giao sản phẩm, ghi giới hạn và bàn giao riêng. Chỉ quay lại khi có thay đổi hoặc phát hiện mới. Nếu không thể giải quyết một thiếu sót, dừng phần đó và giao phần độc lập kèm giới hạn.

[Kiểm kê RC3](INVENTORY-RC3.csv) · [Ma trận RC4](INVENTORY.csv) · [Kiểm thử](RC4.md).
Cột bytes bỏ qua chính ma trận hiện hành và manifest khi sinh để tránh tự tham chiếu. Các dòng CSV là dữ liệu kiểm toán, không đưa vào prompt.
