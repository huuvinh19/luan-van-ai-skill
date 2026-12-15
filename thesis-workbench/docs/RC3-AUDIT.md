# RC3 — đối chiếu tích hợp và giới hạn

Cơ sở: main 79c2fd697ba0d3cee8041928413e7212e53568b8 (2.0.0-rc.2). Không thay bộ tiêu chí học thuật, phương pháp, cách hỗ trợ hay trạng thái Mentor Mode.

| Điểm kiểm | Phát hiện / thay đổi |
| --- | --- |
| Điều hướng | Trước đây build_prompt.TASKS và project_gate.TASK_NAMES khai báo riêng. RC3 lấy cùng bản đồ, contract theo task sau gate, không theo yêu cầu chưa được phép thực hiện. |
| Kích hoạt | Entry đã có REFERENCE_ONLY/LOADED/APPLIED/UNVERIFIED. Mở rộng theo từng khả năng, không tạo hệ thống trạng thái cạnh tranh. |
| Thực thi | Trước đây record cũ chỉ bị hạ nếu version/revision lệch. Bổ sung task/document_version và đối chiếu commit khi có, không coi metadata là bằng chứng của lượt mới. |
| Dự phòng | Chỉ thay thao tác không khả dụng; giữ tiêu chí core/review và quy trình lỗi cũ. Không coi plan/biên nhận là kết quả chạy. |
| Xác nhận | Tài liệu intake từng yêu cầu chờ lần đầu nói chung; đồng bộ với Quick, dự án nhiều phần và phần việc đã rõ trong entry. |
| Học hỏi | Mở rộng learning_lessons hiện có; không tạo bộ nhớ thứ hai, không tự sửa kho công khai. |
| Dung lượng | Giữ hard/recommended và kiểm bảo toàn ý RC2. Không cho contract tự tạo mức điểm. |
| Mentor | Chưa kích hoạt; không có task điều hướng tới chế độ thử nghiệm. |

Kiểm thử riêng: sáu unit test mới của web_runtime.py đã chạy trong fixture cô lập với đúng nội dung router/catalog/test, nhưng các file module không sửa trong fixture chỉ là placeholder để kiểm đường dẫn. Không coi đây là kiểm thử toàn repo. Clone GitHub từ môi trường kiểm thử ban đầu thất bại do DNS. Bổ sung kiểm thử tích hợp để chạy cùng bộ test gốc; xem kết quả chạy thực tế trên GitHub hoặc môi trường đầy đủ, không tự đánh dấu PASS. [Kế hoạch nghiệm thu Web](WEB_ACCEPTANCE.md) chưa được thực hiện trên nhiều phiên người dùng; chưa có phép đo X100, token hay chất lượng mô hình độc lập.

Phạm vi audit: các điểm vào, gate, builder, runtime, kiểm hồ sơ, docs chính và các giao diện module liên quan. Không phải kiểm toán toàn bộ snapshot upstream/lịch sử hoặc xác nhận mọi kết quả học thuật đúng.
