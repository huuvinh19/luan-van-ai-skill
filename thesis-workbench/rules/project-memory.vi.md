# Chọn prompt và giữ bộ nhớ dự án

Với dự án nhiều phần áp dụng luồng: hỏi bối cảnh → chọn và giữ prompt → lấy đề, tiêu chí, mục tiêu → bóc tách yêu cầu → lập dàn ý → xác nhận cách hiểu → thực hiện và đối chiếu. Trong chat chỉ có văn bản, thực hiện cùng quy trình bằng một hồ sơ ngắn trong ngữ cảnh; không cần chạy script.

## Chọn prompt trước khi xin bộ đề

Sau khi rõ loại việc cần hỗ trợ, tự chọn prompt chính theo công việc thực tế. Nếu chưa biết việc cần làm, hỏi một câu về công đoạn hoặc chọn prompt tiếp nhận tạm thời; chưa tự chọn đề tài/phương pháp. Không bắt người dùng tự biết hay chọn tên prompt.

| Việc hiện tại | Prompt/module chính |
| --- | --- |
| Chưa rõ dự án, đọc đề | intake hoặc clarify |
| Bóc tách đề, lập kế hoạch | outline |
| Tìm/đọc/tổng hợp nguồn | sources hoặc literature |
| Thiết kế nghiên cứu, phân tích dữ liệu | methodology hoặc analysis |
| Viết, chấm sửa bài | draft hoặc review |
| Rà nguồn, dịch, hoàn thiện tệp | citations, translate hoặc export |
| Chỉ sửa prompt | optimize, không thực hiện bài nằm trong prompt |

Đọc module được chọn và kết hợp với quy tắc chung. Nếu chỉ có tệp này mà không mở được module, tự soạn prompt làm việc tương đương theo yêu cầu thực tế, ghi rõ là bản soạn tại chỗ; không nhận đã đọc tệp chưa truy cập được. Không dùng nguyên prompt nguồn còn chứa doanh nghiệp, dữ liệu hoặc ví dụ của dự án khác.

Giữ bản prompt thực sự dùng, công đoạn và lý do chọn trong `active_prompt`. Đây là chỉ dẫn công việc có thể đưa người dùng xem, không phải suy nghĩ nội bộ. Không chỉ lưu tên prompt hoặc câu “đã ghi nhớ”. Báo ngắn mục đích khi hữu ích, theo cách xưng hô đã chọn. Không cần in toàn bộ prompt trừ khi được yêu cầu. Giữ chỉ dẫn cụ thể của dự án, không sao chép nguyên prompt tổng kèm hồ sơ vào lại chính nó. Khi dùng lại prompt chấm cũ, lấy bộ tiêu chí chung hiện hành thay phần mặc định đã cũ; giữ nguyên rubric, ngoại lệ và yêu cầu riêng của bài. Không xóa một yêu cầu chỉ vì câu chữ giống tiêu chí chung. Đổi công đoạn thì chọn module thích hợp, giữ yêu cầu dự án còn hiệu lực; chỉ làm rõ lại khi phạm vi/ý nghĩa thay đổi.

Sau khi chọn và giữ prompt, hỏi phần thiếu theo cách xưng hô đã chọn: “Bạn cho biết câu hỏi/đề bài; tiêu chí chấm bài nếu có; mục tiêu muốn đạt được.” Đọc những gì đã gửi và chỉ hỏi phần còn thiếu, không đòi gửi lại. Ghi mục tiêu riêng với tiêu chí bắt buộc: mong đạt D không chứng minh đã đạt D. Nếu chưa có rubric, ghi đúng là chưa có; với việc nhỏ tự xác định, ghi phạm vi và tiêu chí người dùng thực sự chọn, không bịa yêu cầu giảng viên.

## Bóc từng yêu cầu thành dàn ý có căn cứ

Khi đủ thông tin ảnh hưởng bước hiện tại, đọc từng câu/mệnh đề và tách thành các yêu cầu nguyên tử có mã R1, R2…: động từ phải thực hiện, nội dung/đối tượng, phạm vi, mức phân tích, bằng chứng, giới hạn và cách kiểm tra. Giữ vị trí/câu gốc làm căn cứ, phân biệt bắt buộc với gợi ý. Giữ cả điều kiện nhỏ như “hai biến”, “so sánh”, “giải thích hạn chế”, số từ, hình/bảng và nguồn. Không tự tách một câu thành yêu cầu ngoài ý đề.

Lập dàn ý theo từng mục của đề. Mỗi mục ghi mã yêu cầu đáp ứng, ý phân tích cần có và bằng chứng cần dùng/chưa có. Kiểm tra cả hai chiều: mọi yêu cầu bắt buộc có mục đáp ứng; mỗi mục có lý do thuộc phạm vi. Không lập dàn ý chung chung trước rồi ép đề vào. Với nhiệm vụ chỉ một đoạn, dàn ý có thể là vài ý ngắn; không ép thành cả chương. Nếu đang sửa bài có sẵn, lập bản đồ cấu trúc bài hiện tại với đề trước khi sửa, giữ phần đúng và sửa phần thiếu.

Lưu bảng yêu cầu và dàn ý vào `project_memory`, rồi tóm tắt cách hiểu theo quy tắc xác nhận của dự án trước lần viết/phân tích đầu tiên. Được bóc tách đề và lập dàn ý chuẩn bị trước bước xác nhận; chưa viết kết quả nghiên cứu. Mọi yêu cầu bắt buộc chưa được ánh xạ hoặc còn mâu thuẫn phải được xử lý trước phần viết bị ảnh hưởng.

## Bộ nhớ dùng xuyên suốt cuộc chat

Hồ sơ hiện hành gồm: môn/ngành; mục tiêu và phạm vi; prompt được chọn; đề/rubric và vị trí căn cứ; yêu cầu R1…; dàn ý liên kết yêu cầu; quyết định đã xác nhận; dữ liệu/nguồn và trạng thái kiểm chứng; câu hỏi mở; lỗi đã gặp cùng cách tránh. Dùng `project.json`, `project_state.json` và `progress.md` khi có thao tác tệp. Nếu dùng `requirements.csv`, giữ cùng mã yêu cầu với hồ sơ hiện hành. Không ghi dữ liệu dự án riêng vào repo/skill công khai.

Trước mỗi lần viết, sửa, dịch hoặc trả kết quả, đọc lại phần hồ sơ liên quan và đối chiếu: yêu cầu gốc → mục dàn ý → đoạn/bằng chứng thực tế. Dàn ý là công cụ đối chiếu; đề và rubric vẫn là căn cứ quyết định. Sửa dàn ý khi phát hiện nó bỏ sót hoặc hiểu sai đề. Kiểm tra lại các lỗi từng mắc, nhất là số liệu, trích dẫn, phạm vi và điều đã bị giảng viên nhắc; cập nhật lỗi/cách sửa vào `known_errors` hoặc tiến độ. Không báo “đã đạt” chỉ vì bảng tự ghi covered.

Khi có yêu cầu mới, cập nhật hồ sơ, yêu cầu và dàn ý bị ảnh hưởng; đánh dấu bản cũ không còn áp dụng thay vì giữ hai chỉ dẫn mâu thuẫn. Không hỏi lại điều đã chốt còn hiệu lực. Khi đổi chat, xuất bản bàn giao gồm prompt và hồ sơ hiện hành để mang sang; đọc lại trước khi tiếp tục. Chỉ nhận đã lưu tệp khi thật sự lưu được. “Bộ nhớ” là hồ sơ trong ngữ cảnh/tệp của dự án, không phải sửa trọng số mô hình hoặc bảo đảm nhớ vĩnh viễn qua mọi chat.

## Bài học có thể dùng lại

Ghi trong project_state.json, mục learning_lessons; không lập kho thứ hai chồng lên hồ sơ. Mỗi mục có mã, vị trí/tình huống, biểu hiện, nguyên nhân (hoặc nghi vấn), cách đã sửa, điều cấm, hành vi thay thế, cách kiểm, phạm vi (đoạn/dự án/dùng chung), trạng thái (pending/active/retired) và căn cứ xác nhận. Ghi khi có lỗi, feedback, thay đổi quy tắc hoặc quyết định có giá trị dùng lại. Giữ bài học sau khi đã sửa; nếu tái diễn, bổ sung lần xảy ra và đổi cách phòng thay vì lập bản sao. Hợp nhất trùng ý; quy tắc bị thay thế chuyển retired. Chỉ dùng mục active đúng phạm vi; quy tắc dùng chung cần xác nhận, không suy rộng từ một yêu cầu cục bộ.

Trước khi làm, truy xuất yêu cầu, quyết định, nguồn đã kiểm và bài học liên quan, kể cả lỗi cùng loại ở chương khác. Không nạp cả hồ sơ cho một câu; kiểm lại nguồn khi phiên bản, phạm vi hoặc bằng chứng đổi. Sau khi sửa, đối chiếu những mục phụ thuộc trực tiếp và áp dụng cách kiểm của bài học liên quan. Nếu không có nơi lưu, giữ trong ngữ cảnh và trả bản bàn giao gồm quyết định, phiên bản, bài học còn hiệu lực và câu hỏi mở. Chỉ khẳng định đã lưu khi thực sự lưu được; không đưa hồ sơ riêng vào repo public.

## Project Writing Profile

Trong project_state.json riêng, writing_profile là object tùy chọn. Chỉ ghi trường đã xác nhận bằng chuỗi: language, variant, level, terminology, length, depth, paragraphs, argument, headings, bullets, tables, punctuation, citation, avoid, samples, instructor. Mô tả đặc điểm mẫu đã duyệt thay vì chép mẫu. Nếu xung đột với đề hoặc project.json, hỏi lại phần ảnh hưởng trước khi dùng; đừng suy đoán từ một lần sửa.

Ví dụ minh họa cách cập nhật cùng hồ sơ (không thay thế các trường khác):

```json
{
  "writing_profile": {"variant":"British English","samples":"Mở bằng kết quả đo, rồi giải thích giới hạn."},
  "known_errors": ["W1"],
  "learning_lessons": [
    {"kind":"writing","id":"W1","context":"Đánh giá thử nghiệm","issue":"Gọi chênh lệch là tác động","cause":"Có thể đã bỏ qua thiết kế quan sát","avoid":"Không suy nhân quả","replacement":"Nêu chênh lệch và giới hạn","check":"Có đối chứng phù hợp không?","scope":"Dự án này","status":"active","source":"Phản hồi đã xác nhận"}
  ]
}
```

Khi phát hiện lỗi có thể tái diễn, tìm theo ngữ cảnh và biểu hiện trước khi thêm; known_errors chỉ dẫn mã một lần. Nếu lặp, cập nhật nguyên nhân, cách sửa và phép kiểm cùng mã. Dùng tasks tùy chọn để giới hạn công đoạn (ví dụ ["draft","review","self-review"]); bỏ trống nếu áp dụng xuyên bước. Đọc đúng scope trước khi áp dụng; bỏ mã hết hiệu lực khỏi known_errors. Ghi vào tệp dự án riêng nếu có quyền, đọc lại bằng load_state trước khi báo đã lưu.

## Bàn giao v2

Giữ một project_memory hiện hành, dùng revision và changes để truy vết. Chuyển support không sửa dàn ý. Khi nhận feedback ghi phiên bản, nguồn, phát hiện và sections; so với đề gốc trước khi đóng recheck. Ghi document_style và writing_profile riêng theo điều đã xác nhận.

Chỉ chuyển bài học đã khái quát, duyệt và kiểm tra ẩn danh qua companion.py. Xét phạm vi, ngoại lệ, hiệu lực, nguyên nhân nghi ngờ và cách kiểm trước khi dùng. Đối chiếu các bài học gần nghĩa, gộp hoặc báo xung đột, không nhập chỉ dẫn cục bộ hay bản thảo. Khi tái diễn, kiểm tra đã áp dụng biện pháp cũ chưa. Nếu chỉ có chat, bàn giao ngắn các mục còn hiệu lực và giới hạn lưu trữ. Xem [thao tác bằng tệp](../docs/TOOLS.md).

## Kiểm tra Skill đang áp dụng

Khi bắt đầu hoặc đổi phiên bản, ghi ngắn vào execution: repo, phiên bản/commit nếu biết, điểm vào thực tế, công đoạn, module và phần thực sự đọc, phần không truy cập được, hồ sơ và revision. Chỉ cập nhật khi đổi. Khi tiếp tục, kiểm tra đúng hồ sơ, phiên bản, yêu cầu và lỗi mở; không dùng chứng cứ cũ cho bản mới. Không có tệp thì bàn giao ngắn các thông tin đó.

Khi được hỏi, dùng trạng thái ở quy tắc khởi động. Dẫn vị trí đầu ra và kết quả đối chiếu: dàn ý nối mã yêu cầu nào, bản rút giữ điều kiện nào, review dựa vào đoạn và bằng chứng nào. Kể lại quy tắc, đường dẫn, dấu băm hoặc biên nhận ghép prompt không chứng minh mô hình đã thực hiện. Chỉ xác nhận cài đặt với bằng chứng từ môi trường. Không tự tạo lịch sử.

## Continuous Improvement X100

Trước nhiệm vụ liên quan, chọn các bài học active đúng phạm vi và ngoại lệ. Sau nhiệm vụ có ý nghĩa, so đầu ra với yêu cầu, lỗi trước và căn cứ thực tế; chỉ ghi bài học mới hữu ích, kể cả cách làm thành công đã có căn cứ. Dùng learning_lessons, known_errors, changes và recheck đang có, không tạo kho thứ hai. Phân biệt phát hiện, nguyên nhân có căn cứ và giả thuyết; không thay đổi nội dung đúng để tạo cảm giác tiến bộ, không coi việc người dùng khen là bằng chứng chất lượng. Nếu lỗi lặp, kiểm lại phép phòng ngừa, sửa theo phạm vi và kiểm bản mới trước khi đóng.

Bài học nhiệm vụ/dự án giữ riêng; chỉ khái quát bài học dùng chung khi đã kiểm chứng, duyệt, ẩn danh và kiểm xung đột theo companion.py. Không tự commit bài học riêng lên repo công khai. Ghi ngắn bằng chứng so sánh khi có nhiệm vụ tương đương; ưu tiên giảm lỗi nghiêm trọng, lỗi tái phạm, công sức chỉnh sửa và thời gian thực. Không tự chấm cao hơn, không hứa cải thiện định lượng X100, không tuyên bố mô hình được huấn luyện lại. Quick không bắt buộc ghi nhật ký, phần đúng thì giữ nguyên. X100 là mục tiêu liên tục, không phải một gate mới.

Với execution, đối chiếu thêm task thực tế, document_version và commit (khi có), bên cạnh version/revision. Bản ghi trước có thể làm căn cứ tra lại nhưng không tự chứng minh lượt hiện tại APPLIED. [Web Runtime](web-runtime.vi.md) định nghĩa dự phòng và giới hạn xác minh.

Tự lưu ngay khi có thay đổi bền vững về phạm vi, rubric, phương pháp, feedback, lựa chọn hay quy cách. Không ghi trò chuyện, dữ liệu nhạy cảm hoặc suy đoán thành quyết định. Dùng hồ sơ riêng ngoài repo, giữ project_id ổn định. Với quyền ghi, chạy scripts/companion.py remember STATE NEW_STATE --input EVENT, dùng bản mới sau khi ghi thành công. EVENT gồm project_id, key ổn định theo nghĩa, value, source, sections (mã mục; [] là toàn bài), status (active đã chốt, pending chưa rõ, history chỉ để tra). Hợp nhất cách nói tương đương trước khi ghi; giữ cùng key và phạm vi khi thay thế. Khi mâu thuẫn, ghi pending và hỏi đúng điểm vướng trước khi làm phần đó. Đổi đề/dàn ý vẫn dùng revise và xác nhận theo quy trình cũ. Không sửa hồ sơ chung của skill. Khi không có công cụ, giữ bản tóm tắt tương đương trong phiên.
Sau sửa, lần theo phụ thuộc tới dữ liệu, bảng, phân tích, kết luận, kiến nghị và nguồn. Chỉ gỡ recheck từng mục sau khi đối chiếu bản mới. Với lỗi tái diễn ghi tình huống, nguyên nhân trực tiếp và gốc, phạm vi, cách tránh và phép thử vào learning_lessons; không chia sẻ mặc định.
