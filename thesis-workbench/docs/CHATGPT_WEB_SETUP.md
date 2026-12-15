# Sử dụng Academic Companion trong một Project trên ChatGPT Web

Không cần chuyển sang Work nếu Chat có công cụ đủ cho việc đang làm. Cấu hình Project Instructions nếu giao diện hỗ trợ; không đưa chỉ dẫn vào cài đặt tùy chỉnh toàn tài khoản khi chỉ muốn áp dụng cho một Project. Có thể chọn GitHub Connector nếu tài khoản hỗ trợ và cấp quyền đọc repository. Đọc link công khai cũng có thể đủ cho quy tắc bằng văn bản, nhưng không tương đương cài Skill. Nếu cài Skill chính thức vào thư viện tài khoản, kiểm tra phạm vi kích hoạt; không giả định chỉ giới hạn một Project.

## Một lần thiết lập

1. Tạo hoặc mở Project riêng cho bài; thêm brief, rubric, hướng dẫn và hồ sơ dự án hiện có vào phần nguồn riêng.
2. Gắn chỉ dẫn sau vào Project Instructions (hoặc gửi trong chat thuộc Project nếu không có mục này). Chỉ chọn repo và phạm vi này, không cấp quyền ghi công khai để làm bài.
3. Gửi yêu cầu thực tế. Khi muốn xác minh kết nối, gửi "Kiểm tra Skill đang áp dụng".

~~~text
Chỉ trong Project này, sử dụng Academic Companion tại https://github.com/huuvinh19/luan-van-ai-skill, nhánh feature/rc3-full-validation cho RC4 (khi đã phát hành dùng main).
Đọc SKILL.md, xác định phiên bản/commit và module cần dùng. Dùng Web Runtime và Execution Runbook theo điểm vào khi cần; ưu tiên truy xuất trực tiếp, không tải toàn bộ repo mỗi lượt. Giữ cùng phiên bản trong một công đoạn.
Áp dụng đúng gate, đề gốc, hồ sơ và các lỗi còn mở. Không nhận đã cài, nạp, chạy, lưu hay đạt khi thiếu bằng chứng. Khi không truy cập được, dùng snapshot có phiên bản hoặc báo phần thiếu; không tự hạ tiêu chuẩn.
Giữ bài học và tiến độ trong hồ sơ Project riêng; không đăng dữ liệu riêng lên repo. Quick trả lời trực tiếp. Khi tôi yêu cầu kiểm tra Skill, nêu module, phiên bản, căn cứ áp dụng và giới hạn.
~~~

## Xử lý khi công cụ hạn chế

| Dấu hiệu | Cách xử lý |
| --- | --- |
| AI chỉ nói đã cài | Yêu cầu phiên bản, file thực sự đọc và phép kiểm cụ thể |
| GitHub không truy cập | Kiểm tra quyền; dùng snapshot đã tải/giải nén, cung cấp file thiếu; không trộn phiên bản |
| Không chạy Python | Dùng kiểm tra bằng tay theo module; script vẫn NOT RUN |
| Đổi chat hoặc mất hồ sơ | Thêm bản bàn giao gần nhất vào Project, đối chiếu revision và lỗi mở |
| Nghi ngờ AI bỏ module | Gửi lệnh kiểm tra Skill và đối chiếu đúng đầu ra |
| Lần sửa làm mất ý | Giữ bản trước, kiểm yêu cầu và bản đồ ý theo core mục 6 |
| Mất quyền xem bố cục | Cung cấp đúng file hoặc ảnh render; không xác nhận hình thức chưa kiểm |

[Runbook cho AI](AI_EXECUTION_RUNBOOK.md) · [Quy tắc Web Runtime](../rules/web-runtime.vi.md) · [Công cụ Python](TOOLS.md). Các giao diện và quyền có thể khác theo tài khoản. Đây không phải cam kết kết nối vĩnh viễn, tự đồng bộ hay tuân thủ tuyệt đối; cần kiểm thử trên Project của người dùng.
