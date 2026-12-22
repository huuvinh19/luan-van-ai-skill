# Academic Companion

Dùng AI để hiểu đề, viết và kiểm tra bài tập, báo cáo nhóm, dự án kỹ thuật hoặc nghiên cứu. Dành cho sinh viên nhiều ngành. Bản 2.0.0-rc.5 là bản thử nghiệm đang chờ nghiệm thu.

[Kiến trúc và ma trận](thesis-workbench/docs/ARCHITECTURE.md) · [Kiểm toán và thử RC4](thesis-workbench/docs/RC4.md)

**Bắt đầu:** gửi đường dẫn [SKILL.md](SKILL.md) cho trợ lý đọc được GitHub, kèm việc cần làm. Với một Project trên ChatGPT Web, xem [thiết lập một lần](thesis-workbench/docs/CHATGPT_WEB_SETUP.md). Nếu không đọc được liên kết, dùng snapshot đúng phiên bản hoặc [prompt độc lập](thesis-workbench/PROMPT_LUAN_VAN.md) và báo phần module chưa truy xuất. Web Runtime là lớp dự phòng từng khả năng, không tự cài Skill hay ép AI tuân thủ tuyệt đối. [Runbook](thesis-workbench/docs/AI_EXECUTION_RUNBOOK.md) · [Nghiệm thu RC3](thesis-workbench/docs/RC3-AUDIT.md).

> Đề yêu cầu Evaluate ở P1. Giúp tôi lập dàn ý từ brief, chưa viết bài.
>
> Dự án cần chạy offline. Chỉ rà xem các phép thử đã đủ nghiệm thu chưa.

Chọn **Assisted Drafting** để nhờ soạn trong phạm vi được phép, **Collaborative** để cùng viết hoặc **Review** để nhận xét và chỉ sửa phần bạn cho phép. Đổi cách hỗ trợ vẫn giữ hồ sơ. Assignment Mode bám đề và rubric, Thesis Mode dùng các bước nghiên cứu cần thiết. Dự án kỹ thuật bám tiêu chí nghiệm thu. Câu hỏi ngắn được trả lời trực tiếp.

Với bài lớn, kiểm tra và xác nhận dàn ý trước khi viết. Lưu đề, nguồn, phiên bản và phản hồi ngoài kho công khai. Trong chat, yêu cầu bản bàn giao khi chuyển cuộc trò chuyện. Không bịa kết quả, giấu việc dùng AI hoặc hứa điểm. Tự đọc lại căn cứ và tuân thủ quy định của trường. Script chỉ kiểm tra khai báo, không chấm thay giảng viên.

**Kiểm tra Skill đang áp dụng**: hỏi câu này để xem phiên bản, module thực sự đọc, sản phẩm và căn cứ kiểm tra. Đọc GitHub không đồng nghĩa đã cài. Khi rút bài, gửi cả quy định số từ và bản cần sửa để kiểm tra ý được giữ lại. [Bằng chứng thử RC2](thesis-workbench/docs/RC2.md).

**Academic Mentor Mode: COMING SOON — UNDER DEVELOPMENT AND TESTING.** Chưa bật. Vẫn có thể hỏi kiến thức bình thường.

[Cách chạy với Python](thesis-workbench/docs/TOOLS.md) · [Thay đổi](CHANGELOG.md) · [Lộ trình](ROADMAP.md)

Báo lỗi qua [Issues](https://github.com/huuvinh19/luan-van-ai-skill/issues) với ví dụ giả lập, kết quả mong đợi và thực tế. Để đóng góp, mở PR kèm kiểm thử theo [AGENTS.md](AGENTS.md).

Một điểm vào; tự lưu quyết định theo dự án qua companion.py remember. Khi tự chấm toàn bài, dùng --state và --text; hồ sơ cũ bổ sung verb và conditions theo [dàn ý](thesis-workbench/prompts/02-outline.md). Kiểm tra cấu trúc không thay thế đánh giá học thuật.
