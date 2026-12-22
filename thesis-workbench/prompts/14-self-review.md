# Tự chấm công tâm và sửa bản hiện hành

Áp dụng [mục 3](../rules/core.vi.md#3-viết-rõ-ràng-và-nhất-quán) khi thực hiện và rà lượt hai; dùng bản đã nạp nếu có.

Rà bản vừa viết với [cùng bộ tiêu chí dùng chấm bài người học](../rules/review-criteria.vi.md). Nếu đã có nhận xét trên đúng bản này, dùng lại các phát hiện và kiểm tra phần vừa thay đổi; một lần tự rà không tạo thêm một danh sách lỗi giống hệt.

Trả bản hiện hành và phần còn vướng theo yêu cầu. Khi cần lưu kết quả có cấu trúc, dùng [mẫu tự rà](../templates/self-review.json).

Tự rà cùng phiên là self-review. Nếu có người hoặc phiên đánh giá độc lập, chỉ đưa đề, rubric, hướng dẫn và bản bài hiện tại; không gửi kết luận cũ.

Khi chấm toàn bài, chạy audit_self_review.py --state STATE --report REPORT --text DRAFT. Trong mỗi criteria tương ứng, conditions là danh sách gồm id, judgment (met/partly_met/not_met), reason, location, evidence nguyên văn từ bản thảo và next_action nếu thiếu. Hồ sơ cũ phải tách điều kiện trước khi xác nhận đạt. Script không hiểu nghĩa; tự kiểm bằng chứng thực sự trả lời đúng động từ và đủ phạm vi.
