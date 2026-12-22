# Lập câu hỏi và dàn ý

Dựa trên đề và phạm vi đã xác định, làm rõ câu hỏi/mục tiêu, lập luận trung tâm và giới hạn. Nếu cần đề xuất khoảng trống nghiên cứu, gắn từng đề xuất với tài liệu đã đọc, phân biệt điều nguồn nêu với suy luận cần kiểm tra. Không tuyên bố “chưa ai nghiên cứu” chỉ vì chưa thấy trong tập nguồn hiện có.

Lập dàn ý theo cấu trúc giảng viên yêu cầu, gắn mỗi mục với rubric, lập luận cần triển khai, bằng chứng và dung lượng dự kiến nếu có số từ. Không ép mọi bài theo IMRaD hoặc tự thêm khảo sát. Nếu chỉ sửa dàn ý, trả dàn ý hoàn chỉnh và giải thích ngắn những thay đổi quan trọng.

Tách riêng động từ, đối tượng, phạm vi, độ sâu, bằng chứng và ràng buộc trong từng câu đề/rubric. Mỗi yêu cầu có id, text, kind (required/suggestion), origin (vị trí/câu gốc) và check. Mỗi mục dàn ý có id, title, requirement_ids và evidence_needed. Kiểm tra hai chiều, lưu vào project_memory cùng profile_sha256 hiện hành; chưa viết nội dung nghiên cứu. Sau đó trình bày cách hiểu và dàn ý để xác nhận. Với việc nhỏ, dùng dàn ý ngắn tương ứng, không ép thành toàn luận văn.

## Kiểm định và thay đổi

Đọc câu gốc (tiếng Anh trước bản dịch), rubric, ghi chú màu và hướng dẫn lớp. Tách từng nghĩa vụ, lưu nguyên văn, vị trí, verb, subject (mã đối tượng thống nhất), scope, evidence_needed và check. Phân biệt nguồn chính thức, gợi ý, lựa chọn người học và đề xuất AI; không tự nâng gợi ý thành tiêu chí. Đối chiếu từng động từ và đối tượng với bản gốc, kể cả ý rơi khi dịch.

Mỗi mục có purpose, subjects, luận điểm, phương pháp, bằng chứng khả thi và cách đánh giá; thêm kiến thức, hình/bảng nếu hữu ích. Gắn depends_on tới mục làm tiền đề. Lần ngược từng mục về yêu cầu; đủ tiêu đề chưa đủ đúng. Trình bản đã kiểm định để xác nhận trước bài lớn.

Khi nhận hướng dẫn mới: ghi nguyên văn, nguồn, mức bắt buộc và xung đột; hướng dẫn củng cố thì chỉ ghi nhận. Nếu đổi, cập nhật đúng mã yêu cầu và mục liên quan, tăng revision, lưu lý do và danh sách mục phụ thuộc kể cả kết luận. Nếu sai nền tảng, quay lại thiết kế và xin xác nhận trước khi đổi. Đánh dấu phần cũ cần rà, báo ngắn tác động, không viết lại phần độc lập. Chỉ bỏ dấu khi đã đối chiếu bản mới với đề và có căn cứ.

Theo mục 6 core.vi.md, ghi khoảng từ và lý do theo mã mục khi cần. Đối chiếu tổng tối thiểu với trần khả dụng trước khi viết.

Ghi verb và conditions cho từng yêu cầu bắt buộc trong project_memory.requirements, ví dụ {"a":"Giải thích cơ chế","b":"Nêu tác động trong tình huống"} nếu đề yêu cầu cả hai. Đối chiếu từng mã với nguyên văn, nguồn và mục sẽ trả lời trước khi chốt.
