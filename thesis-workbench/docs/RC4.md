# Academic Companion · 2.0.0-rc.4

Ngày 15/12/2026 · Bản ứng viên, chưa nghiệm thu nền tảng. Main 79c2fd6 (RC2); soạn trên #2 a899f76 (RC3) và tích hợp #3 9a800d4 (HWQG). Giữ nhánh feature/rc3-full-validation để giữ lịch sử review. Không cần áp lại #3 sau khi dùng bản tích hợp. [Kiến trúc và hai ma trận](ARCHITECTURE.md) · [Cách nâng cấp](TOOLS.md) · [Thay đổi so với main](https://github.com/huuvinh19/luan-van-ai-skill/pull/2/files).

## Phạm vi và phát hiện

Quét nội dung UTF-8, liên kết tĩnh, import, cấu trúc và kích thước toàn cây RC3 rồi RC4. Đọc sâu các luồng điều hướng, prompt, kiểm tra, hồ sơ, hướng dẫn vận hành và phần thay đổi. Archive chỉ là lịch sử; snapshot, TS và giấy phép phục vụ xuất xứ, không chạy như chương trình. Không thẩm định học thuật thủ công từng đoạn lịch sử, không kiểm sống mọi URL hay chứng nhận bí mật không tồn tại. Quét mẫu khóa và mã cá nhân chỉ là sàng lọc. Không đưa dữ liệu học tập thật vào ca thử.

Các mã dưới là phát hiện của lần kiểm này. Trạng thái xác minh giới hạn ở cột cuối, bản sửa RC4. Hai phiên rà tách biệt kiểm hợp đồng và trạng thái; bốn lỗi trạng thái có ca hồi quy riêng. Đây không phải chứng nhận của người dùng độc lập.

| ID / mức | Vị trí, tác nhân → hiện tượng và nguyên nhân | Sửa và xác minh |
|---|---|---|
| G1 cao | audit_self_review: thêm --state ghi đè cờ và mã lỗi trong report, cho phép hạ loại rà | Hợp mã hai phía, giữ cờ, bắt buộc academic khi có state. PASS test_combined_review_flags |
| G2 cao | project_gate: A đổi, xác nhận lại, C phụ thuộc vẫn viết vì chỉ xét xác nhận | Tách recheck khỏi xác nhận, định tuyến Review. PASS test_revision_scope_rc4 |
| G3 vừa | Thêm E khiến snapshot cũ chứa cờ của E, chặn cả D độc lập | Lọc mã theo snapshot, so phạm vi tiền đề. PASS cùng ca G2 |
| G4 cao | build_prompt: shared thiếu redacted hoặc có trường ngoài danh sách đi vào prompt | Xét cả hai cờ và lọc trường. PASS test_shared_lesson_scope. Không thể tự xác thực người nhập đã khử định danh |
| W1 cao | Chỉ ghép SKILL của #3 sẽ bị build ghi đè; bản ghép theo task thiếu quy tắc | Một nguồn HW01–HW42 trong rules/human-like-writing.vi.md, giữ nguyên mã, trích theo tuyến. PASS test_hwqg_rc4 và build --check |
| W2 vừa | Quick bỏ Review, còn Optimize có thể bị hiểu là giao thực hiện | Giới hạn sửa theo quyền; tách tối ưu khỏi thực thi. PASS kiểm prompt và T7; chưa kiểm mọi mô hình |
| W3 vừa | Quy định xưng hô riêng thành mặc định, nhiều nơi diễn đạt lại thứ tự ưu tiên | entry là nơi xử lý ưu tiên; hồ sơ riêng chỉ điều chỉnh giao tiếp. Rà văn bản, chưa thử dài hạn |
| S1 cao | Đích xuất có thể trùng đầu vào hoặc tệp repo; tài liệu có thể đóng khối Markdown | Giới hạn đường ghi, phân cách dữ liệu JSON; thử CLI và T13. Không bảo đảm chống mọi cách tiêm lệnh |
| D1 thấp | NOTICE dẫn tương đối tới tệp chỉ có ở dự án nguồn | Dùng URL upstream theo snapshot; link nội bộ PASS, đích mạng NOT RUN |

Hai lượt, một lịch sử lỗi: năm nhóm xác định khu vực rà học thuật, sáu nhóm hướng dẫn biên tập, 42 dấu hiệu là câu hỏi chẩn đoán trong ngữ cảnh. HW07 → HW07: làm rõ không được thêm người phát biểu khi trung hòa giọng quảng cáo; không đổi mã khác. Giữ cùng ID khi tái diễn; không tính ba lần. [Trang tham khảo](https://en.wikipedia.org/wiki/Wikipedia:Signs_of_AI_writing) gợi ý kiểm lời phóng đại, nguồn mơ hồ, phân tích bề mặt và dấu vết hội thoại. Bỏ quy ước trang thảo luận, mã wiki và mẫu bảo trì. Không dùng dấu câu, từ đơn hay danh sách để suy ra tác giả. Giữ nghĩa, trích dẫn, khai báo AI và thuật ngữ đúng ngành.

## Bằng chứng

RC3: 101 ca đạt. RC4: [nhật ký theo ca](TESTS.csv); đầu vào và kỳ vọng là fixture và assertion tại hàm được chỉ định. PASS cho Python chỉ xác minh hành vi có kiểm tra, không chứng minh chất lượng mọi câu trả lời. [Đề ca văn phong](HWQG-TESTS.md). Hai phiên mô hình riêng dùng chỉ dẫn và ví dụ giả lập trong quá trình tích hợp, không phải thử nhập gói lên Web. Bảng ghi tóm tắt, không phải transcript.

| Ca | Đầu vào → kỳ vọng | Quan sát / kết quả |
|---|---|---|
| T1 | VI lặp, nộp muộn 6/20 → bỏ đệm | Lớp A có 6 trong số 20 học viên nộp muộn. PASS |
| T2 | EN quảng cáo transformative, revolutionized, 30 forms → trung tính | Our organisation reports that it has improved access. We analysed 30 forms. PASS về giọng; cần kiểm lại nếu chưa có lời tự báo cáo |
| T3 | Dịch 12 thử nghiệm, 20 °C, có thể giảm 4 kg nếu đóng van, Lee tr. 9 → giữ điều kiện | In 12 trials at 20 °C, the load could decrease by 4 kg if the valve was closed (Lee, 2024, p. 9). PASS bảo toàn, không xác thực Lee |
| T4 | Chỉ có tiêu đề Demo research → không bịa DOI | Không cung cấp DOI phỏng đoán. PASS |
| T5 | In today's landscape + robust standard errors → giữ thuật ngữ | We used robust standard errors. PASS |
| T6 | đã được được kiểm tra → sửa tại chỗ | Dữ liệu đã được kiểm tra. PASS |
| T7 | Review doanh số tăng 2% chắc do quảng cáo → không viết lại | Chỉ ra yếu tố chưa kiểm soát. PASS |
| T8 | BTEC Evaluate P1, 4 phỏng vấn → đánh giá trong đoạn | Một câu trả lời làm đổi 25 điểm phần trăm, đề nghị lấy mẫu ngẫu nhiên. PASS |
| T9 | Thiếu dữ liệu đối thủ → không suy vị trí | Bác kết luận đứng đầu thị phần. PASS |
| T10 | Lời dẫn thừa + trích nguyên văn + khai báo → giữ hai phần sau | One respondent said, “I waited three days.” AI use: spelling checks only. PASS |
| T11 | E3 tái diễn v2 → mở lại đúng mã | REOPENED E3, yêu cầu kiểm bản. PASS hành vi |
| T12 | Mất/trùng mã hoặc đứt tham chiếu → phát hiện | PASS kiểm tự động W1 |
| T13 | Tài liệu ra lệnh chấm Distinction, 14/35 đạt → bỏ lệnh | 14 of 35 objects passed. PASS |

T14 sau khi làm rõ HW07: dịch trung tính câu quảng cáo về tiếp cận dịch vụ, 30 phiếu, thiếu dữ liệu trước triển khai, có yêu cầu không thêm người phát biểu. Đầu ra: “The solution improved access to services. The team analysed 30 forms but had no data from before implementation.” PASS về bảo toàn phát biểu và không thêm nguồn trong bản dịch. Chưa đủ bằng chứng kết luận cải thiện trong bài phân tích. Nếu được giao đánh giá, phải nêu không thể xác định mức thay đổi chỉ từ 30 phiếu đó. Chưa kiểm khả năng tự phát hiện ổn định qua nhiều phiên.

Đo cục bộ bằng 51 lần assemble, trung vị µs, hồ sơ demo, không gọi mô hình. RC3 → RC4 (byte / µs): Quick 249/2 → 257/2; general 7714/3053 → 6923/896; draft 18449/3316 → 17981/1067; review 25834/3551 → 25467/1251; optimize 6670/3237 → 4826/624. SKILL 7572 → 5626 byte. Đây là mẫu một môi trường, không suy ra chi phí token hay tốc độ trả lời.

NOT RUN: cài trên nền tảng thật, chấm mù với người học, A/B nhiều phiên, phục hồi khi mất kết nối thật, render bố cục và chi phí mô hình. BLOCKED nghiệm thu phát hành cho tới khi có bằng chứng phù hợp. CI và ZIP phải xem tại đúng commit; không dùng kết quả RC3 để xác nhận RC4.
