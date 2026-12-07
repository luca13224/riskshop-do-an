# CHUẨN NGÔN NGỮ — Cách gọi, cách viết thống nhất toàn dự án

> Trạng thái: **Đề xuất ngày 2026-12-08, chờ Luca duyệt.** Mục có dấu **[Chờ duyệt]** là điểm cần Luca chọn trước khi áp dụng.
> Đây là nguồn tham chiếu duy nhất về ngôn ngữ. Nếu file khác mâu thuẫn thì file này thắng; nếu yêu cầu mới nhất của Luca mâu thuẫn với file này thì làm theo Luca rồi cập nhật file.
> Kết quả rà soát hiện trạng: [tu_van/2026-12-08_AUDIT_NGON_NGU.md](tu_van/2026-12-08_AUDIT_NGON_NGU.md).

## 1. Phạm vi

**Áp dụng cho:** chữ hiển thị trên Shop và Risk Console, thông báo từ backend trả về giao diện, dữ liệu demo, tài liệu trong `docs/`, báo cáo tiến độ, báo cáo đồ án, slide và lời thuyết trình, hướng dẫn vận hành.

**Không đổi** (đổi sẽ làm hỏng hệ thống hoặc làm mất bằng chứng):
- Tên class, hàm, biến, tên file code, API endpoint, tên bảng và cột, mã sự kiện, tên biến môi trường, tên thư viện.
- Mã quy tắc R01–R18, mã đặc trưng F01–F18, mã ADR, mã case `CS…`, mã khiếu nại `AP…`, mã đơn `RS…`, mã mã giảm giá `NGUOIMOI`, `GIAM10`.
- Giá trị trạng thái trong dữ liệu (`ALLOW`, `REVIEW`, `OPEN`, `analyst`…). Chỉ đổi **nhãn hiển thị** của chúng.
- Kết quả thực nghiệm trong `docs/thuc_nghiem/` (bằng chứng mỗi seed test chạy một lần) và mọi con số đã đo.
- Nội dung quyết định trong `QUYET_DINH.md` (ADR là hồ sơ lịch sử, chỉ sửa lỗi chính tả, không viết lại).
- Báo cáo tiến độ tháng 10 đã gửi GVHD.

## 2. Nguyên tắc chung

1. **Mỗi câu nói được một việc cụ thể:** hệ thống làm gì, vì sao, kết quả ra sao. Câu nào bỏ đi mà ý không mất thì bỏ.
2. **Tiếng Việt là chính.** Chỉ giữ tiếng Anh khi (a) là tên riêng hoặc tên kỹ thuật không đổi được (mục 1), hoặc (b) là thuật ngữ chuyên môn mà hội đồng sẽ nghe quen hơn. Trường hợp (b) ghi tiếng Việt trước, tiếng Anh trong ngoặc ở lần đầu mỗi tài liệu: "độ phủ phát hiện (recall)". Từ lần sau chỉ dùng tiếng Việt.
3. **Một khái niệm, một tên.** Không luân phiên "case", "hồ sơ", "ca" cho cùng một thứ. Tra mục 4.
4. **Không sáo rỗng.** Tránh: "đóng vai trò then chốt", "tối ưu hóa toàn diện", "trải nghiệm liền mạch", "tận dụng sức mạnh", "không chỉ… mà còn…", "góp phần nâng cao". Thay bằng việc cụ thể: nó làm gì, ai dùng, đo được gì.
5. **Nói đúng mức đã đạt.** Phân biệt: đã viết code / đã chạy thử / đã kiểm thử (test nào, kết quả) / đạt / chưa đạt / chưa có số liệu. Không biến việc đang thử nghiệm thành đã hoàn thiện. Hạn chế vẫn giữ trong báo cáo.
6. **Không nhận hệ thống dùng AI hay học máy.** Hệ thống chấm điểm bằng quy tắc và đặc trưng. Học máy chỉ xuất hiện như hướng phát triển.
7. **Giọng:** tự nhiên, rõ ràng, có chuyên môn. Không suồng sã, không cứng nhắc, không phô thuật ngữ.

## 3. Chuẩn theo từng loại nội dung

### 3.1. Giao diện (người dùng: nhân viên kiểm soát rủi ro và khách mua hàng)

- **Ngắn, rõ ngay khi đọc, bắt đầu bằng động từ** với nút và hành động: "Nhận xử lý hồ sơ", "Gỡ khóa", "Chạy thử trên dữ liệu cũ".
- **Tên trang** là danh từ đúng chức năng, không tên nội bộ: "Nhật ký hoạt động", không "Audit Log".
- **Thông báo thành công:** nói việc vừa xảy ra, kết thúc bằng dấu chấm. "Đã lưu phiên bản mới của quy tắc."
- **Thông báo lỗi:** nói chuyện gì xảy ra và người dùng làm gì tiếp. "Chưa lưu được. Kiểm tra kết nối rồi thử lại." Không in mã lỗi hay nội dung kỹ thuật ra màn hình.
- **Xác nhận hành động quan trọng:** nêu hậu quả. "Khóa vô thời hạn tài khoản này? Khách vẫn đăng nhập và gửi khiếu nại được."
- **Khách mua hàng không thấy** điểm, tên quy tắc, hay lý do chi tiết. Thông điệp cho khách chung chung có chủ ý (xem `BO_LUAT_RUI_RO.md`).
- **Số và đơn vị:** dấu phẩy thập phân (`24,6 ms`), dấu chấm ngăn nghìn (`3.650.000 ₫`), ngày giờ `14:07 27/11/26`.
- **Chữ giữ nguyên tiếng Anh trong giao diện:** chỉ `COD`, `IP`, `ID`, `SĐT` (viết tắt quen thuộc) và tên riêng `RiskShop`.

### 3.2. Tài liệu kỹ thuật

Mỗi thành phần trả lời đủ thứ tự: là gì → giải quyết vấn đề nào → chạy ra sao trong hệ thống → liên quan thành phần nào → giới hạn. Không giải thích điều hiển nhiên. Tiêu đề file viết bằng tiếng Việt (tên file giữ quy ước `HOA_GACH_DUOI`).

### 3.3. Báo cáo đồ án và báo cáo tiến độ

Giọng của sinh viên trực tiếp làm: việc đã làm → vì sao → làm thế nào → kết quả có số → đánh giá → hạn chế và bước tiếp. Mọi con số thực nghiệm ghi **tên tập và seed**. Không viết như quảng cáo, không phóng đại.

### 3.4. Slide và lời thuyết trình

Tiêu đề là một kết luận, không phải nhãn chủ đề. Một slide một thông điệp. **Không đưa lên slide:** mã seed, tên tập (`test_v5`), số ADR, tên file nguồn, tên biến. Những thứ đó nằm trong lời thoại và tài liệu. Câu trên slide khác câu trong báo cáo, không sao chép.

### 3.5. Hướng dẫn vận hành

Viết để người đọc làm được việc: "Mở quy tắc cần sửa, đổi tham số rồi bấm Lưu", không "Tiến hành thực hiện thao tác cấu hình tham số".

## 4. Từ điển thuật ngữ

Cột "Hiển thị" là cách gọi trong giao diện, tài liệu, báo cáo, slide. Cột "Giữ nguyên" là tên kỹ thuật không đổi.

### 4.1. Tên khu vực, trang và vai trò

| Thuật ngữ gốc | Hiển thị | Ghi chú |
|---|---|---|
| RiskShop | RiskShop | Tên sản phẩm, giữ nguyên |
| Risk Console | Risk Console **[Chờ duyệt D1]** | Đề xuất giữ làm tên riêng của khu quản trị (như RiskShop); lần đầu ghi "khu quản trị rủi ro (Risk Console)". Phương án khác: "Trung tâm kiểm soát rủi ro" |
| Dashboard / Overview | Tổng quan | Trang đầu của khu quản trị |
| Live Monitor | Giám sát trực tiếp | |
| Case, Case management | Hồ sơ rủi ro (gọi tắt: hồ sơ) | Mã `CS…` giữ. "Nhận xử lý hồ sơ", "kết luận hồ sơ" |
| Appeal | Khiếu nại | Đã dùng, giữ |
| Restriction / ban | Khóa mua hàng; "Tài khoản bị khóa" là tên trang | Đã dùng, giữ. Ba loại: khóa 24 giờ, khóa do liên kết, khóa vô thời hạn |
| Rules (trang) | Quy tắc rủi ro **[Chờ duyệt D2]** | Hiện là "Luật rủi ro" |
| Attack Lab | Mô phỏng tấn công | Chỉ có ở môi trường thử nghiệm, chỉ Admin dùng |
| Audit Log | Nhật ký hoạt động | "Ghi vào nhật ký hoạt động" thay "ghi vào audit log" |
| Reports | Báo cáo | Giữ |
| Analyst | Chuyên viên rủi ro **[Chờ duyệt D4]** | Đề xuất tên ngắn để vừa thẻ người dùng. Phương án: "Chuyên viên kiểm soát rủi ro" |
| Risk Manager | Quản lý rủi ro | Giá trị `risk_manager` trong mã giữ nguyên |
| Admin | Quản trị viên | Giá trị `admin` giữ nguyên |
| Customer | Khách hàng | |

### 4.2. Nghiệp vụ và Bộ máy đánh giá rủi ro

| Thuật ngữ gốc | Hiển thị | Ghi chú |
|---|---|---|
| Risk Engine | Bộ máy đánh giá rủi ro | Gọi tắt "bộ máy" khi ngữ cảnh rõ. Lỗi: "Lỗi chấm điểm" |
| Rule / luật | Quy tắc **[Chờ duyệt D2]** | R01–R18 giữ. "Bộ quy tắc", "quy tắc mạnh / vừa / yếu", "quy tắc tích cực" (R09, R15) |
| Rule hit | Quy tắc đã khớp | |
| Feature | Đặc trưng | F01–F18 giữ. "Kho đặc trưng" thay "feature store" |
| Risk score | Điểm rủi ro | "Điểm theo chính sách" (mã giảm giá, COD) giữ |
| Trust Score | Điểm tin cậy tài khoản | Bậc: Rất thấp / Xem xét… giữ như giao diện hiện tại |
| Decision ALLOW | Cho phép | |
| ALLOW_WITH_RESTRICTION | Hạn chế | Gỡ mã giảm giá hoặc ẩn COD |
| REVIEW | Chờ duyệt | Giữ đơn chờ nhân viên xác minh |
| BLOCK | Chặn | |
| Fail-open / fail-closed | Khi lỗi vẫn cho qua / khi lỗi thì giữ lại | Ghi tiếng Anh trong ngoặc lần đầu trong tài liệu kỹ thuật |
| Backtest | Chạy thử trên dữ liệu cũ | |
| Voucher | Mã giảm giá | "Mã người mới" cho `NGUOIMOI`. Chính sách: "chính sách mã giảm giá" và "chính sách COD". Tên API và trường giữ `voucher` |
| COD | COD (thanh toán khi nhận hàng) | Lần đầu mỗi tài liệu ghi đủ; sau đó chỉ "COD" |
| Prepaid | Trả trước | |
| Device / device ID | Thiết bị / mã thiết bị | |
| Cluster, link graph | Cụm tài khoản, mạng liên kết tài khoản | Đã dùng, giữ |
| Worker, job | Tiến trình xử lý nền, việc nền | Trên giao diện: "Xử lý nền" |
| Audit trail, truy vết | Truy vết | Giữ |
| Idempotency | Chống đặt trùng | |
| Human-in-the-loop | Con người quyết định cuối cùng | |
| Testbed | Sàn mô phỏng | |
| Modular monolith | Ứng dụng một khối chia mô-đun (modular monolith) | |
| ADR | Quyết định kiến trúc (ADR) | Mã ADR-xxx giữ |
| p95 / p50 | Thời gian chấm điểm (p95) | Giải thích: "95% lượt chấm điểm xong trong khoảng thời gian này" |

### 4.3. Thực nghiệm và đánh giá

| Thuật ngữ gốc | Hiển thị | Ghi chú |
|---|---|---|
| Simulator | Bộ mô phỏng | |
| Persona | Nhóm người dùng mô phỏng | |
| Dev set / test set | Tập phát triển / tập kiểm thử | Tài liệu kỹ thuật được viết tắt "dev / test" kèm tên tập |
| Seed | seed | Giữ vì là tham số tái lập. Lần đầu: "seed (hạt giống ngẫu nhiên của lần chạy)". Không đưa lên slide |
| Baseline | Cách làm đối chứng (baseline) | Slide: "cách làm đơn giản" |
| Ablation | Thử bỏ từng thành phần (ablation) | |
| Hard negative | Nhóm khách hợp lệ dễ nhầm | Gia đình đông người, ký túc xá, ở trọ chung, khách mới mua COD giá trị cao |
| Known / unknown variant | Kiểu đã biết / kiểu mới | |
| Precision | Độ chính xác cảnh báo (precision) | Tỷ lệ tài khoản bị cảnh báo thật sự lạm dụng |
| Recall | Độ phủ phát hiện (recall) | Tỷ lệ tài khoản lạm dụng bị phát hiện |
| Accuracy | Tỷ lệ đoán đúng (accuracy) | Không dùng làm chỉ số chính (xem `KIEM_THU.md` 3j) |
| F1 | F1 | Giữ |
| False positive | Can thiệp nhầm | Dùng "chặn nhầm" **chỉ khi** quyết định thật sự là chặn |
| FPR | Tỷ lệ can thiệp nhầm (FPR) **[Chờ duyệt D3]** | Đo trên khách hợp lệ bị gỡ mã, ẩn COD, giữ hoặc chặn. "FPR nặng" là "tỷ lệ can thiệp nhầm nặng" (giữ, chặn, khóa) |
| KTC 95% | Khoảng tin cậy 95% | Lần sau viết "KTC 95%" |
| Throughput, latency | Thời gian xử lý | |

### 4.4. Cách gọi trạng thái công việc trong báo cáo

| Mức | Cách viết |
|---|---|
| Đã viết code | "đã viết", chưa nói là chạy được |
| Đã chạy thử | "đã chạy thử trên máy phát triển" |
| Đã kiểm thử | Nêu test nào, kết quả (ví dụ "227 test qua") |
| Đạt / chưa đạt | So với mục tiêu O1–O9, kèm số và tập đo |
| Chưa đo | "chưa có số liệu", không đoán |
| Luca đã nghiệm thu | Chỉ ghi khi Luca đã xác nhận |

### 4.5. Giải nghĩa ngắn (để người mới đọc hiểu nhanh)

| Thuật ngữ | Nghĩa dễ hiểu |
|---|---|
| Hệ thống dựa trên quy tắc (rule-based) | Ra quyết định bằng các quy tắc "nếu… thì…" do người viết, đọc được và giải thích được |
| Đặc trưng | Một con số mô tả khách hoặc đơn, ví dụ "số tài khoản mới trên máy này trong 30 ngày" |
| Điểm rủi ro | Tổng điểm các quy tắc khớp cho một chính sách, từ 0 đến 100 |
| Điểm tin cậy tài khoản | 100 trừ điểm các quy tắc đã khớp của tài khoản; thấp thì ưu tiên mở hồ sơ |
| Quy tắc mạnh | Đủ tin cậy để giữ hoặc chặn đơn; quy tắc yếu chỉ góp điểm |
| Hồ sơ rủi ro | Trường hợp cần người xem xét, kèm bằng chứng |
| Can thiệp nhầm | Khách hợp lệ bị hệ thống gỡ mã, ẩn COD, giữ đơn hoặc chặn |
| Độ chính xác cảnh báo (precision) | Trong số tài khoản bị cảnh báo, bao nhiêu phần trăm là lạm dụng thật |
| Độ phủ phát hiện (recall) | Trong toàn bộ tài khoản lạm dụng, hệ thống phát hiện được bao nhiêu phần trăm |
| F1 | Trung bình điều hòa của độ chính xác cảnh báo và độ phủ phát hiện |
| Khoảng tin cậy 95% (Wilson) | Khoảng mà tỷ lệ thật có thể nằm trong, do mẫu có hạn |
| Tập phát triển / tập kiểm thử | Tập để chỉnh quy tắc / tập chỉ chạy một lần sau khi khóa quy tắc, để đo khách quan |
| seed | Số khởi tạo của bộ mô phỏng; seed khác thì nhóm khách mô phỏng khác |
| Thử bỏ từng thành phần (ablation) | Bật dần từng phần của bộ quy tắc để xem phần nào thật sự có ích |
| p95 | 95% lượt chấm điểm xong nhanh hơn con số này |

## 5. Mẫu thông báo hệ thống

| Tình huống | Không viết | Viết |
|---|---|---|
| Lưu thành công | "Operation executed successfully." | "Đã lưu quy tắc." |
| Lỗi chung | "An error has occurred." | "Chưa xử lý được yêu cầu. Thử lại sau ít phút." |
| Thiếu quyền | "Forbidden" | "Bạn không có quyền thực hiện thao tác này." |
| Không có dữ liệu | "No data" | "Chưa có dữ liệu trong khoảng thời gian này." |
| Đang tải | "Loading…" | "Đang tải…" |
| Cần lý do | "Reason required" | "Nhập lý do (sẽ ghi vào nhật ký hoạt động)." |
| Khóa tài khoản | "Ban user?" | "Khóa vô thời hạn tài khoản này? Khách vẫn đăng nhập, xem đơn và gửi khiếu nại được." |

## 6. Kiểm tra trước khi hoàn tất một thay đổi chữ

- [ ] Tên và thuật ngữ đúng mục 4; không có cách gọi thứ hai cho cùng khái niệm.
- [ ] Không đụng vào danh sách "không đổi" (mục 1).
- [ ] Số liệu, tập, seed giữ nguyên; không thêm chức năng; không bỏ hạn chế.
- [ ] Không còn cụm sáo rỗng, không còn tiếng Anh dư.
- [ ] Giao diện: đã mở trang thật kiểm tra, không vỡ bố cục, không cắt chữ; `tsc`, `eslint`, `pytest`, `ruff` sạch.
- [ ] Tài liệu: chạy `backend/scripts/check_links.py`, không có link hỏng.
