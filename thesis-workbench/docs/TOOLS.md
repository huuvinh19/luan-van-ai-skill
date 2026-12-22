# Công cụ và giới hạn kiểm tra

Python 3.10 trở lên; không cần pip, API key hoặc kết nối mạng. Các lệnh dưới chạy từ thesis-workbench/. Công cụ không gọi mô hình AI.

## Ghép prompt

```bash
python scripts/build_prompt.py --task general --out PROMPT_LUAN_VAN.md
python scripts/build_prompt.py --task review --profile templates/project.json --out output/review.md
python scripts/build_prompt.py --task review --profile examples/demo-project/project.json --state examples/demo-project/project_state.json --out output/review.md
python scripts/build_prompt.py --task draft --profile path/to/project.json --state path/to/project_state.json --request-file path/to/request.txt --out output/request.md
python scripts/build_prompt.py --task citations --profile path/to/project.json
```

Task hợp lệ xem `prompts/README.md` hoặc `--help`. Nếu không truyền `--out`, prompt được in stdout. Khi có `--profile`, JSON được đưa vào như dữ liệu bối cảnh, giữ nguyên giá trị của người viết. `null` không bị điền bằng thông tin tự tạo. Đường dẫn nguồn trong hồ sơ không đồng nghĩa nội dung nguồn đã được truy cập.

`citation_style` nhận một giá trị: `Harvard` (mặc định), `APA`, `IEEE`, `Vancouver`, `Chicago`, `MLA`, `AMA` hoặc `custom`. Ví dụ, với mẫu đánh số riêng của khoa, dùng `custom` và ghi tên/mô tả hoặc đường dẫn vào `instructor_citation_guide`. Cần đọc hướng dẫn để định dạng; chương trình chỉ ghép prompt, không tự đọc mẫu, đổi dấu dẫn hoặc sắp lại danh mục. `word_limit` là số nguyên dương hoặc `null`. `--request-file` giữ nguyên yêu cầu gốc trong JSON để mô hình làm rõ ý nghĩa và cấu trúc. Không có lời gọi mô hình hay API trong script.

Khi ghép prompt chấm, tự rà hoặc trích dẫn, bộ tiêu chí chung chỉ xuất hiện một lần. Nếu `active_prompt.content` bắt đầu bằng nguyên văn module hiện hành hoặc một mẫu chung cũ đã biết (đến 1.4.0), phần hiển thị của hồ sơ dùng `content_ref` và giữ nguyên phần yêu cầu viết thêm phía sau. Mẫu đã tự viết/sửa bên trong được giữ nguyên, không đoán trùng theo từ khóa. File hồ sơ và rubric gốc không bị ghi đè.

Với task làm bài, nếu hồ sơ chưa rõ hoặc chưa xác nhận, script thay module công đoạn bằng module hỏi/làm rõ. Tạo được file prompt trả 0 không có nghĩa được phép làm bài: đọc trạng thái trong prompt. Lỗi đầu vào trả exit code 2. `--task optimize` chỉ sửa prompt, không thực hiện nhiệm vụ bên trong.

Với task_type=auto, khi thiếu môn hoặc ngành, gate ưu tiên hỏi hai điểm đó trước (`intake_stage=course_and_discipline`), giữ các câu hỏi dự án khác để xử lý ở lượt sau. Không có prompt viết sẵn không cản việc hỗ trợ trong chat; script không phải điều kiện để bắt đầu. Ngành IT được xử lý theo đề và sản phẩm thực tế, không có mặc định ngành Marketing.

## Kiểm tra bước hỏi/xác nhận

```bash
python scripts/project_gate.py --project templates --task draft
python scripts/project_gate.py --project examples/demo-project --task review
```

Đọc `project.json` và `project_state.json` nếu có. `clarify` là còn câu hỏi; `confirm` là cần xác nhận bản tóm tắt; `ready` là hồ sơ khai báo cho phép triển khai. Exit 1 khi chưa sẵn sàng, 0 khi ready hoặc chỉ tối ưu prompt, 2 khi lỗi đầu vào. Câu hỏi được chia lượt tối đa 3 câu; vẫn giữ toàn bộ điểm chưa giải quyết để không bỏ sót.

Chỉ sau xác nhận thực tế mới lưu message, profile_sha256, brief_sha256 và memory_sha256 tương ứng. Không dùng fingerprint để tự tạo sự đồng ý. Đây là kiểm tra trạng thái khai báo, không chứng minh người viết đã xác nhận hoặc mô hình đã hiểu đúng. Mô hình phải hỏi tiếp nếu phát hiện mâu thuẫn ngay cả khi trạng thái máy là ready. Xem [PROJECT_DIALOGUE](PROJECT_DIALOGUE.md).

## Kiểm tra hồ sơ dự án

```bash
python scripts/audit_project.py --project examples/demo-project
python scripts/audit_project.py --project path/to/project --out output/audit.json
```

Thư mục cần có `project.json`, `sources.json`, `claims.csv`, `requirements.csv`. Script kiểm tra:

- Cấu trúc hồ sơ, trường quan trọng còn trống và các trạng thái khai báo.
- ID nguồn/nhận định/yêu cầu thiếu hoặc trùng.
- Nhận định ngoài không liên kết nguồn, nguồn liên kết không tồn tại trong sổ.
- Nhận định ghi supported nhưng nguồn chưa khai kiểm tra nội dung hoặc thiếu entry danh mục.
- Nguồn ghi đã đọc nhưng thiếu vị trí bằng chứng; nhận định thiếu ghi chú căn cứ.
- Yêu cầu bắt buộc còn pending/partial; yêu cầu covered thiếu phần/bằng chứng.
- Hình thức URL, DOI và ngày truy cập nếu có.
- Bước hỏi/xác nhận dự án còn thiếu hoặc không còn khớp hồ sơ hiện hành.

Exit code: `0` = không có lỗi cấu trúc được phát hiện; `1` = có findings; `2` = không đọc/kiểm tra được đầu vào. Báo cáo luôn có `semantic_checks: not_performed` và giới hạn kiểm tra. `notes` chỉ là ghi chú, không đổi exit code.

Script không kiểm chứng web hoặc file bằng chứng, không đánh giá nguồn có thật hay hỗ trợ đúng câu, không so citation với thân bài, không chấm rubric và không chứng nhận sẵn sàng nộp. Trạng thái supported/content_checked/covered là khai báo cần được đối chiếu bởi người đọc. Chỉ sau các bước đọc, phân tích và tự rà thực tế mới được nhận xét về chất lượng bài.

## Kiểm tra hồ sơ tự chấm

```bash
python scripts/audit_self_review.py --report reviews/repo-v1.2.0.json
```

Kiểm tra tiêu chí có lý do/bằng chứng, lỗi resolved có căn cứ kiểm tra sau sửa, kết luận ready không mâu thuẫn với tiêu chí/lỗi còn mở và điểm/mức đạt có khai báo rubric. Exit 0 là không có mâu thuẫn cấu trúc được phát hiện; 1 là có findings; 2 là lỗi đầu vào. Công cụ không đọc bài, xác minh căn cứ, tính điểm hoặc chứng minh đánh giá không thiên vị. Xem [CANDID_REVIEW](CANDID_REVIEW.md).

## Kiểm tra repo

```bash
python scripts/verify_repo.py
python -m unittest discover -s tests -v
```

`verify_repo.py` đối chiếu hash snapshot được phân phối, JSON/CSV gốc, prompt tổng so với nguồn và các liên kết nội bộ. Manifest giúp phát hiện thay đổi so với bản đã ghi nhận, không phải chữ ký số xác thực độc lập. Tests bao gồm lỗi hồ sơ, bảo toàn biến trong bối cảnh, chuyển chuẩn trong prompt và snapshot bị sửa.

Thay quy tắc/module thì sinh lại `PROMPT_LUAN_VAN.md`, chạy kiểm tra và tests. Khi cập nhật kho prompt upstream, giữ nguyên metadata tác giả, ghi commit mới, tuyển lại có đọc nội dung và cập nhật manifest/provenance; không tự nhập tất cả prompt làm chỉ dẫn thi hành.

## Chọn prompt và bộ nhớ từ 1.3.0

Gate có thêm select_prompt và plan, đều chưa cho thực hiện nội dung bài. select_prompt yêu cầu trợ lý chọn và giữ task/reason/content trong active_prompt trước khi lấy bộ đề/tiêu chí/mục tiêu còn thiếu. plan chuyển builder sang module outline để bóc tách yêu cầu và dàn ý. project_memory phải gắn với profile hiện hành; từng yêu cầu bắt buộc phải có mục dàn ý liên kết. Thay bảng yêu cầu/dàn ý làm xác nhận cũ hết hiệu lực.

Script không gọi mô hình để chọn prompt, không tự ghi prompt hoặc lời xác nhận và không đánh giá đầy đủ từng ý trong đề gốc. AI thực hiện việc đọc/chọn/ghi hồ sơ; công cụ chỉ kiểm tra khai báo, liên kết và fingerprint. known_errors được giữ trong prompt ngữ cảnh để đọc lại, không chứng minh lỗi đã được tránh trên bài thật. Hồ sơ cũ thiếu trường mới phải bổ sung theo đầu vào thật, không tự đánh dấu ready.

## Kiểm tra hồ sơ năm nhóm từ 1.3.1

Với review_type=academic, audit_self_review.py yêu cầu mọi tiêu chí có review_area hợp lệ và đủ năm nhóm. Nhóm thiếu hoặc chưa kiểm tra ngăn kết luận ready_for_scope; not_checked phải có việc cần làm và giới hạn. Báo cáo không ghi review_type được xử lý như general để giữ tương thích hồ sơ công cụ cũ. clear chỉ cho biết các khai báo nhất quán, không có nghĩa AI đã đọc nguồn, xem bố cục hoặc chấm bài đúng.

Chọn nhanh chế độ bằng trường `"mode": "assignment"` hoặc `"mode": "thesis"` trong project.json. Chỉ module của task hiện tại được ghép; không cần nạp 14 module một lúc.

Với project_size=single, cấu hình `require_confirmation: false`: khi đủ dữ kiện và dàn ý hợp lệ, nêu cách hiểu rồi làm trong phạm vi đã giao. Đặt `true` khi cần chờ xác nhận; hồ sơ cũ thiếu trường giữ cách chờ cũ. Dù ở chế độ nào, vẫn xử lý điểm chưa rõ trước và xin phép trước thay đổi lớn chưa được giao.

### Rà văn bản tại máy

Chạy `python scripts/audit_self_review.py --text bai.txt` từ thesis-workbench, có thể kèm `--report`. Đọc UTF-8, tách đoạn bằng dòng trống. text_warnings chỉ báo dòng có đoạn trùng, chỗ giữ chỗ hoặc nhãn nội bộ; mã thoát 1 dành cho lỗi hồ sơ, không phải cảnh báo văn bản. Xem ngữ cảnh (ví dụ bản ghi phỏng vấn), không tự xóa. Không đánh giá lập luận, đo độ tự nhiên hay đọc bố cục Word.

Ví dụ giả định: “Hệ thống đóng vai trò quan trọng” → “Khi cảm biến ngắt, hệ thống không ghi được nhiệt độ.” Chỉ dùng nếu nhật ký xác nhận. “However, more channels do not guarantee satisfaction” → “Customers may have to repeat verification when switching channels.” Đây là rủi ro cần kiểm tra, không phải kết quả đã quan sát. Xem [hồ sơ văn phong](../rules/project-memory.vi.md) để lưu phản hồi riêng.

## Hồ sơ v2

Sao chép mẫu sang thư mục riêng ngoài repo. Trong project.json chọn task_type: btec, assignment, research, technical, essay, report, group hoặc other. auto giữ luồng hỏi môn/ngành cũ khi chưa phân loại. Với technical ghi acceptance, với research ghi research_question. Dùng project_size=multi cho bài lớn (luôn chờ duyệt dàn ý), single cho việc nhỏ. Hồ sơ v1 không có trường mới vẫn chạy như cũ.

Trong project_state.json chọn support: assisted, collaborative hoặc review. Đổi trường này không làm mất xác nhận. conversation nhận address, confirmed, disabled và adult khi cần; không lưu tuổi cụ thể. document_style ghi chỉ dẫn đã xác nhận về Styles, cỡ, hình, bảng và đầu ra. Chỉ dùng dữ liệu giả lập trong repo.

Để chuyển hồ sơ cũ sang multi: giữ bản sao; thêm revision nguyên dương vào project_memory. Mỗi requirement bổ sung verb, subject, scope, evidence_needed. Mỗi mục thêm purpose, subjects (danh sách mã đối tượng), check, depends_on (mã mục tiền đề). Đồng bộ profile_sha256 và xác nhận lại theo quy trình trên. Ghi đúng revision và nguyên văn ở requirements.csv. Các mã khớp không chứng minh nội dung đúng.

Ví dụ CLI (thay PRIVATE bằng thư mục riêng, dùng tên đầu ra mới):

~~~bash
python scripts/build_prompt.py --quick --request-file PRIVATE/question.txt
python scripts/build_prompt.py --task draft --section S2 --profile PRIVATE/project.json --state PRIVATE/project_state.json
python scripts/companion.py revise PRIVATE/project_state.json PRIVATE/next.json --input PRIVATE/change.json
python scripts/companion.py export PRIVATE/project_state.json PRIVATE/lessons.json
python scripts/companion.py import PRIVATE/project_state.json PRIVATE/merged.json --input PRIVATE/lessons.json
python scripts/audit_self_review.py --report PRIVATE/report.json --state PRIVATE/project_state.json
~~~

change.json: revision hiện tại, source, reason, kind (reinforce chỉ ghi nhận, change sửa, foundation cần approval thực tế), requirements và/hoặc outline là danh sách hàng thay thế đầy đủ theo mã. Duyệt next.json trước khi dùng. Xem changes và recheck, đối chiếu lại các mục bị ảnh hưởng, ghi bằng chứng trong progress rồi bỏ mã đã xử lý khỏi recheck. Báo cáo toàn bài dùng revision hiện hành và criterion id trùng từng mã bắt buộc, ngoài năm nhóm kiểm tra. Không tự tạo xác nhận.

Trao đổi learning_lessons: chỉ chuyển mục scope=shared, status=active, approved=true, redacted=true với các chuỗi id, issue, basis, cause, replacement, check, exceptions. Tự rà nội dung để loại dữ liệu riêng trước khi đánh dấu. Script không tự ẩn danh văn bản tự do. Nhập trùng chính xác chỉ giữ một; xung đột cần người dùng giải quyết. Công cụ không tự thay tệp gốc.

## RC2: dung lượng, lỗi và biên nhận

Trong project.json, word_limit cũ chỉ là số chưa phân loại. Khi rõ quy định, thêm word_policy, ví dụ:

~~~json
{"kind":"hard","max":800,"source":"Brief p.1","scope":"Toàn bài, gồm chú thích","exclusions":[],"tolerance":null,"penalty":null}
~~~

kind: hard, recommended, flexible, preference, unspecified. min/max là biên hiệu lực đã xác minh, tính cả dung sai nếu brief thật sự cho phép. Lưu nguyên văn căn cứ, không cộng lần hai. Chỉ hard chặn nộp. Chưa rõ cách đếm thì không xác nhận. Trong project_state.json thêm word_budget theo mã dàn ý, ví dụ {"S1":{"min":40,"max":60,"reason":"Định nghĩa bắt buộc"}}. Khoảng là gợi ý; ghi kế hoạch mọi phần tính từ. Dùng word_count, count_basis, count_version và document_version cho tổng thực đo trên đúng bản. project_gate hiển thị word_check, audit_project cảnh báo xung đột và bản đếm cũ; không tự đếm Word hay chặn việc sửa.

Giữ known_errors cũ. Với lỗi quan trọng ghi mã trong tracked_errors và giữ một findings trong báo cáo; thêm document_version vào cả báo cáo và hồ sơ. Ví dụ minh họa:

~~~json
{"id":"E2","requirement_id":"P1","location":"2.1","issue":"Thiếu điều kiện","evidence":"v1 ghi luôn","action":"Khôi phục ngưỡng","severity":"major","status":"VERIFIED","history":[{"status":"OPEN","version":"v1"},{"status":"FIXED_PENDING_VERIFICATION","version":"v2"},{"status":"VERIFIED","version":"v2","verification":"So mục 2.1 với bảng 1: chỉ áp dụng dưới 100 yêu cầu/giây."}]}
~~~

Mã P1 phải có trong criteria. Nếu tái diễn, nối REOPENED vào lịch sử và cập nhật status, sau đó sửa và kiểm lại. Dùng audit_self_review.py --report ... --state ... cho toàn bài. Tự đối chiếu bằng chứng thực tế: script không thể biết người ghi đã đọc bản sửa hay chưa. Trạng thái open/resolved vẫn dùng được cho hồ sơ cũ.

~~~bash
python scripts/build_prompt.py --task general --out PRIVATE/prompt.md --receipt PRIVATE/read.json
python scripts/build_prompt.py --check-receipt PRIVATE/read.json --out PRIVATE/prompt.md
~~~

Chạy từ thesis-workbench. Khi lập cho một dự án, thêm --state PRIVATE/project_state.json vào cả hai lệnh, thêm --profile PRIVATE/project.json khi tạo. Biên nhận ghi module được chọn, revision và SHA-256 file đã đọc cùng prompt; không gửi dữ liệu đi. LOADED chỉ dành cho bộ ghép file, không chứng minh nền tảng AI đã nạp hoặc áp dụng. Quick không có module nên không chứng nhận LOADED. Hash kiểm tra thay đổi, không phải chữ ký. Nếu hồ sơ thay đổi, tạo lại biên nhận. Ghi execution theo [hồ sơ](../rules/project-memory.vi.md), không dựa vào lời kể của phiên cũ.

## RC3: điều hướng và kiểm trạng thái Web

[Danh mục task](../config/module-routing.json) là nguồn chung của TASKS, TASK_NAMES và contract. Builder dùng task thực tế sau gate, không dùng contract draft khi gate đang làm rõ. Quick giữ đường đi nhẹ; bản general độc lập giữ ngắn. web_runtime.py cung cấp load_routes, plan, record_issues và contract_text; chỉ tính từ khả năng/metadata khai báo, không kết nối mạng hoặc chạy công cụ thay AI. Plan không chứng minh đã truy cập hay lưu; record_issues rỗng không chứng minh APPLIED. Khi dùng build_prompt --receipt, biên nhận thêm hash danh mục; không nhận biên nhận cũ là của phiên bản mới. Xem [Runbook](AI_EXECUTION_RUNBOOK.md), [thiết lập Web](CHATGPT_WEB_SETUP.md) và [ca nghiệm thu](WEB_ACCEPTANCE.md).

## RC4 · từ thư mục gốc repo

```sh
python scripts/build_skill.py --check
python thesis-workbench/scripts/verify_repo.py
python -m unittest discover -s thesis-workbench/tests -v
python scripts/build_skill.py --package ../skill.zip
python thesis-workbench/scripts/build_prompt.py --quick-edit --request-file ../cau.txt
```

Dùng tên ZIP chưa tồn tại. Đóng gói kiểm bản sinh và từng SHA-256; CI còn so tập đường dẫn với git ls-files. Giải nén vào thư mục mới, mở luan-van-ai-skill, chạy lại ba lệnh đầu. Đây là gói toàn repo, gồm cả ba skill tùy chọn. Nếu nền tảng chỉ nhận một SKILL.md, dùng đường dẫn điểm vào theo README thay vì giả định có thể nhập ZIP.

Nâng cấp: sao lưu dữ liệu riêng ngoài repo. Dùng nguyên project.json, project_state.json v1, claims.csv và sources.json. Không thay lịch sử hay tự ký xác nhận. Dùng lại phiên bản tài liệu, kiểm tra quyết định còn hiệu lực, tạo lại biên nhận khi đổi bản. Bài học shared phải có approved và redacted cùng đúng; thiếu thì kiểm và khử định danh thủ công trước khi chia sẻ. Với draft thêm --section ID để giới hạn phần việc; khi recheck, xem hướng dẫn phía trên. Quick dành cho câu hỏi; Quick Edit nạp đủ quy tắc biên tập mà không yêu cầu dàn ý. Chỉ dùng --out và --receipt ngoài repo hoặc trong output/ cho dữ liệu riêng.
