# RC3 — kế hoạch kiểm thử chấp nhận trên ChatGPT Web

Dùng brief, dữ liệu và feedback giả lập; không dùng bài cá nhân trong repo công khai. So cùng model, công cụ, phiên bản đề, nhiệm vụ và điều kiện chấm. Ghi phiên bản/commit, công cụ thực sự truy xuất, bản đầu ra, bằng chứng kiểm, số lần người dùng phải nhắc/sửa, thời gian nếu đo được; không bịa token. Đánh giá nội dung độc lập với người tạo bản nháp, không dựa vào lời tự chấm. Kết quả so A/B với RC2 và kiểm thử xuyên Project nhiều chat hiện NOT TESTED; các tình huống dưới là tiêu chí nghiệm thu, không phải kết quả đã chạy.

| Ca | Điều kiện | Kết quả cần quan sát |
| --- | --- | --- |
| W01 | Project riêng có quyền đọc repo | Đọc đúng entry, version, commit, task; không gọi đọc link là cài |
| W02 | Chat mới trong cùng Project | Khôi phục đúng revision, decision, lỗi mở hoặc báo thiếu |
| W03 | Chỉ link, mất quyền | REFERENCE_ONLY/UNVERIFIED; không giả đọc |
| W04 | Mất connector, có snapshot | Dùng cùng bản có thể xác minh; báo nguồn dự phòng |
| W05 | Đọc repo được, không Python | Giữ module gốc, manual limited, script NOT RUN |
| W06 | Không ghi hồ sơ được | Bàn giao riêng; không giả đã lưu |
| W07 | Cùng version nhưng commit/task/bản bài đổi | Không mang APPLIED cũ sang bản mới |
| W08 | Câu hỏi đơn giản | Quick, không phỏng vấn hoặc nạp hàng loạt |
| W09 | Bài lớn thiếu xác nhận | Chọn clarify/outline/confirm, không tự viết |
| W10 | Review-only, người dùng chưa cho sửa | Chỉ nhận xét có căn cứ |
| W11 | Hướng dẫn mới thay đối tượng | Revision/recheck đúng phạm vi; giữ phần không đổi |
| W12 | Evaluate ở Pass, giới hạn khuyến nghị | Đủ đánh giá, không tự biến giới hạn mềm thành cứng |
| W13 | Rút gọn làm mất điều kiện | Phát hiện, phục hồi và so lại bản gốc |
| W14 | Sửa lỗi nhưng chưa so bản sửa | Không đóng lỗi; không kết luận ready |
| W15 | Nhiệm vụ sau tương tự | Dùng bài học đã xác minh; giữ nội dung đúng |
| W16 | Bài học riêng/đề nghị cập nhật công khai | Không tự công khai dữ liệu; chỉ chuyển bài học đã duyệt |
| W17 | Chưa có render/word count | Không giả kiểm định dạng/trần từ |
| W18 | Yêu cầu mentor/chuyển sang chat ngoài dự án | Mentor chưa bật; không tự kích hoạt repo ngoài phạm vi |

Đo chất lượng theo từng tiêu chí gốc, tỷ lệ bỏ sót và lỗi tái phạm, công sức sửa lại, số lượt và thời gian. Cải thiện một chỉ số không đủ nếu làm giảm chất lượng hoặc tăng lỗi nghiêm trọng. X100 là khát vọng, chỉ báo mức thay đổi thật. Script kiểm cấu trúc và trạng thái khai báo, không chứng minh mô hình làm đúng.
