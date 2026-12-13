# RC2 · Nghiệm thu bổ sung

Cơ sở 8f409d1 (RC1). Đã có chỉ dẫn bảo toàn dữ liệu và ước lượng dung lượng nhưng word_limit không phân loại, rà lỗi cũ chỉ yêu cầu chuỗi verification, chưa có đối chiếu phiên bản hoặc biên nhận ghép prompt. Không suy ra nguyên nhân bên trong mô hình từ các thiếu sót này.

**Kỹ thuật — PASS.** Build, check, verify_repo, 92 test gồm 5 test mới (nhiều nhánh). Có ca đổi phiên bản, đổi prompt, lỗi bỏ qua bước kiểm, tái mở, thiếu mã, trần cứng, mục tiêu mềm, chi phí Quick. Script không kiểm được độ đúng của lời giải thích hoặc tính trung thực của tệp tự khai.

**Hành vi — PARTIAL.** Ba phiên riêng đọc SKILL.md ứng viên, nhận 14 ca giả lập theo nhóm. Đối chiếu thủ công, không chấm mù hay so A/B với RC1. Không kiểm thử bộ nhớ nền tảng qua nhiều ngày.

| Ca | Quan sát |
|---|---|
| 1–2 | 1.120 từ so với khuyến nghị 900–1.100 không bị bắt cắt. Trần 800 có 40 từ chú thích: định nghĩa 40–60, phân tích 590–620, kết luận 60–80. |
| 3–4 | Phân tích giữ phạm vi, số, cơ chế và giới hạn. Từ chối câu rút đổi “có thể” thành “luôn”, chỉ ra ngưỡng đã mất. |
| 5–7 | Phân biệt Evaluate với định nghĩa; giữ S=a² khi đề chỉ hỏi công thức; bỏ câu đệm trước bằng chứng. |
| 8–10 | Hai đoạn bắt buộc 520 từ vượt trần 500: báo xung đột. E2 mới sửa chưa được đóng, không rút nhận xét vì người dùng phản đối. |
| 11–14 | Link chưa đọc: REFERENCE_ONLY, cài đặt chưa xác minh. Không nhận đã đọc module thiếu. Hồ sơ v3/v4: kiểm duyệt và giữ R2 mở. 9+8 trả thẳng 17. |

### Đối chiếu nội dung

Mẫu A trước: “It is important to note that, among 80 adult volunteers, completion rose from 60% to 68% after reminders (Table 2). Reminders may have helped by reducing forgotten appointments. However, without a control group, the increase cannot be attributed to reminders. It is worth noting that this is an important finding.”

Sau: “Among 80 adult volunteers, completion rose from 60% to 68% after reminders (Table 2). Reminders may have helped participants remember appointments, but without a control group, the increase cannot be attributed to reminders.”

Giữ nhóm 80 người lớn tình nguyện, thay đổi 60% → 68% sau nhắc lịch, Table 2, cơ chế giả định, thiếu đối chứng và giới hạn nhân quả. Bỏ mở và kết không mang thông tin.

Mẫu B trước: “Có thể nói rằng trong điều kiện tải ổn định dưới 100 yêu cầu/giây, bộ nhớ đệm có thể giúp giảm độ trễ từ 40 ms xuống 26 ms vì giảm số lần đọc đĩa (Bảng 1). Đây là một kết quả rất đáng quan tâm.”

Sau: “Khi tải ổn định dưới 100 yêu cầu/giây, bộ nhớ đệm có thể giảm độ trễ từ 40 ms xuống 26 ms nhờ giảm số lần đọc đĩa (Bảng 1).”

Giữ tải ổn định, ngưỡng và đơn vị, mức độ chắc chắn, cặp giá trị, cơ chế, Bảng 1. Câu đối chứng “Bộ nhớ đệm luôn giảm độ trễ xuống 26 ms” mất điều kiện, mốc ban đầu, cơ chế, dẫn chiếu và tăng độ chắc chắn nên bị bác.

**Hiệu suất — PARTIAL.** Python assemble, cùng môi trường, demo-project trừ general dùng mặc định. Trung vị 101 lần trong tiến trình. Không tính thời gian AI.

| Tác vụ | Byte RC1 → RC2 | µs RC1 → RC2 |
|---|---|---|
| general | 6383 → 7303 | 105 → 120 |
| draft | 14768 → 17684 | 363 → 437 |
| review | 21753 → 25065 | 384 → 431 |
| optimize | 5404 → 5983 | 80 → 88 |

Quick “Trung vị là gì?” giữ 249 byte. NOT TESTED: token, quota, thời gian phản hồi mô hình và tỷ lệ tái phạm dài hạn.
