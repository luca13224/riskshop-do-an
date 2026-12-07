# BỐI CẢNH DỰ ÁN — Đọc file này trước khi làm bất cứ việc gì

> Dành cho người mới (kể cả Claude ở phiên sau). Số liệu và trạng thái chi tiết: [`NGUON_SU_THAT.md`](NGUON_SU_THAT.md). Câu chuyện bảo vệ: [`MACH_BAO_VE.md`](MACH_BAO_VE.md). Cập nhật 2026-11-30.

## 1. Đồ án giải quyết vấn đề gì?

Sàn thương mại điện tử hay dùng hai chính sách để kéo khách mới: **mã giảm giá cho người mới** và **thanh toán khi nhận hàng (COD)**. Hai chính sách này cũng bị lợi dụng:

- **Farm tài khoản:** một người tạo nhiều tài khoản để gom mã người mới. Tiền khuyến mãi mất mà không có khách thật.
- **Bùng hàng COD:** đặt COD rồi không nhận. Sàn và người bán mất phí ship hai chiều, hàng bị kẹt.
- **Né lệnh khóa:** bị khóa thì lập tài khoản mới trên chính máy đó và làm lại.

Kiểm tra bằng tay thì không nhất quán, khó giải thích vì sao chặn, và dễ chặn nhầm khách thật (gia đình chung Wi-Fi, khách mới mua COD giá trị cao).

Đồ án xây một hệ thống **phát hiện và hạn chế các hành vi này ngay lúc khách thao tác**, giải thích được từng quyết định, và để con người có tiếng nói cuối cùng.

## 2. Đây KHÔNG phải là gì

- Không phải một sàn TMĐT hoàn chỉnh. **Shop** chỉ là môi trường giao dịch để tạo tình huống: xem hàng, giỏ, áp mã, chọn thanh toán, đặt hàng, khiếu nại. Giao hàng và thanh toán trả trước là mô phỏng.
- Không dùng AI, học máy hay LLM. Risk Engine là **bộ luật có giải thích (rule-based)**.
- Chưa chạy trên sàn thật, chưa có người dùng thật. Mọi số đo đến từ **dữ liệu mô phỏng có nhãn**.

## 3. Ai dùng hệ thống?

| Vai trò | Dùng ở đâu | Làm gì |
|---|---|---|
| Khách hàng (`customer`) | Shop | Mua hàng; khi bị hạn chế thì thấy thông báo chung (không lộ luật) và có nút gửi khiếu nại |
| Analyst (`analyst`) | Risk Console | Nhận case, đọc bằng chứng, kết luận, chạy thử luật |
| Risk Manager (`risk_manager`) | Risk Console | Thêm: sửa luật, kết luận khiếu nại, khóa / gỡ khóa, xem audit |
| Admin (`admin`) | Risk Console | Thêm: Attack Lab, reset dữ liệu demo |

Phân quyền kiểm tra ở backend: gọi thẳng API khi không đủ quyền vẫn bị từ chối (403).

## 4. Một lần khách thao tác được xử lý thế nào?

Ví dụ: khách bấm "Đặt hàng" với mã người mới và COD.

1. **Thu thập đặc trưng.** Backend tính các con số về khách và đơn: tài khoản bao nhiêu giờ tuổi (F01); bao nhiêu tài khoản mới đã xuất hiện trên cùng thiết bị trong 30 ngày (F02); bao nhiêu tài khoản cùng địa chỉ (F03); tỷ lệ COD giao thất bại đã làm mượt (F08); số đơn COD đang treo (F10)… Có 18 mã đặc trưng F01–F18.
2. **Chạy 18 luật.** Mỗi luật có điều kiện, số điểm và độ mạnh (Mạnh / Vừa / Yếu). Ví dụ R02: "≥ 3 tài khoản mới trên cùng thiết bị → +35 điểm, Mạnh". Có 2 luật tích cực trừ điểm (khách uy tín R09, khách mua đều R15).
3. **Tính điểm theo từng chính sách.** Điểm voucher và điểm COD tính riêng, kẹp 0–100. Đồng thời tính **điểm tin cậy** của tài khoản (100 trừ điểm các luật đã khớp).
4. **Ra quyết định bằng ma trận ngưỡng** (hàm thuần `decide()`):
   - Voucher ≥ 50: gỡ mã. ≥ 80: mở case.
   - COD ≥ 40: ẩn COD. ≥ 70 và có ít nhất 1 luật mạnh: giữ đơn chờ duyệt. ≥ 90 và có ít nhất 2 luật mạnh: chặn đơn.
   - Nhiều tín hiệu yếu cộng lại **không bao giờ** đủ để giữ hay chặn đơn.
5. **Lưu vết.** Mỗi quyết định ghi: luật đã khớp, giá trị thật của đặc trưng, phiên bản luật, ảnh chụp đặc trưng.
6. **Việc nền.** Nếu cần mở case, backend ghi một việc vào bảng `jobs`; **worker** (một tiến trình riêng) đọc và mở case. Khách không phải chờ việc này.
7. **Con người xử lý.** Analyst mở case trên Risk Console, xem bằng chứng và mạng liên kết tài khoản, rồi kết luận. Khách bị hạn chế có thể khiếu nại; Risk Manager / Admin kết luận; chấp nhận thì hệ thống tự miễn trừ hoặc gỡ khóa.

Ngoài ra có **khóa quyền mua hàng**: tự khóa 24 giờ khi bị từ chối mà vẫn cố đặt lặp (ADR-010), và khóa tài khoản mới dùng chung ≥ 2 điểm (thiết bị, SĐT, địa chỉ) với tài khoản đang bị khóa (ADR-011, 013, 015). Không khóa chỉ vì chung IP.

## 5. Các thành phần phần mềm

```
Trình duyệt ── Shop (React) ─────┐
           └── Risk Console ─────┤ HTTP /api
                                  ▼
            Backend FastAPI (một tiến trình, 13 mô-đun)
            auth · catalog · cart · promotion · order · risk · cases
            appeals · reports · audit · events · lab · simulation
                                  │ SQL
                                  ▼
                              MariaDB  ◄── Worker (đọc bảng jobs: mở case, Attack Lab)
```

- **Modular monolith:** một ứng dụng duy nhất nhưng chia mô-đun rõ ràng, mỗi mô-đun có model / service / router riêng. Chọn vì một người làm, dễ chạy, dễ test, giao dịch ACID trong một CSDL (ADR-003).
- **Bảng `jobs` + worker** thay cho Celery / Redis: đủ cho quy mô đồ án, bớt một hạ tầng phải vận hành.
- Công nghệ: FastAPI, SQLAlchemy, Alembic, MariaDB, React + TypeScript + Vite + Tailwind + TanStack Query.
- **Bộ mô phỏng** (`backend/simulator/`): sinh khách giả lập có nhãn (khách thường, ca dễ nhầm, kẻ lạm dụng đã biết, biến thể chưa biết), gọi API thật, rồi chấm precision / recall / FPR.

## 6. Đã hoàn thành

- Shop đầy đủ luồng mua; 3 điểm kiểm soát chấm điểm thật.
- 18 luật, sửa được trên Console, mỗi lần sửa tạo phiên bản mới; chạy thử luật trên dữ liệu cũ.
- Case, khiếu nại, khóa / gỡ khóa, audit log, báo cáo, Live Monitor, Attack Lab.
- Bộ mô phỏng, quét ngưỡng (đường PR), ablation, so với baseline.
- 227 test tự động; script vận hành `scripts\*.bat`.

## 7. Chưa hoàn thành / giới hạn

- Recall chưa đạt mục tiêu 80% (57% với kiểu đã biết); biến thể chưa biết gần như lọt.
- FPR tổng 11,7% chưa đạt mục tiêu 5%. Phần lớn là hạn chế nhẹ; chặn nặng chỉ 0,5%.
- 50 người đồng thời: p95 87–117 ms, chưa đạt.
- Chưa đo thời gian xử lý case của analyst (O9).
- Dữ liệu hoàn toàn mô phỏng; tham số persona là giả định.
- Điểm tin cậy chưa chứng minh được tăng khả năng phát hiện (ablation).

## 8. Thuật ngữ

| Thuật ngữ | Nghĩa dễ hiểu |
|---|---|
| Rule-based | Ra quyết định bằng các luật "nếu… thì…" do người viết, đọc được và giải thích được |
| Đặc trưng (feature) | Một con số mô tả khách hoặc đơn, ví dụ "số tài khoản mới trên máy này trong 30 ngày" |
| Risk score | Tổng điểm các luật khớp cho một chính sách, từ 0 đến 100 |
| Điểm tin cậy (trust score) | 100 trừ điểm rủi ro đã tích lũy của tài khoản; thấp thì ưu tiên mở case |
| Luật mạnh | Luật đủ tin cậy để giữ hoặc chặn đơn; luật yếu chỉ góp điểm |
| Case | Hồ sơ cần người xem xét, kèm bằng chứng |
| False positive (FP) | Khách hợp lệ bị hệ thống can thiệp nhầm |
| Precision | Trong những tài khoản bị gắn cờ, bao nhiêu % là kẻ gian thật |
| Recall | Trong toàn bộ kẻ gian, hệ thống bắt được bao nhiêu % |
| F1 | Trung bình điều hòa của precision và recall |
| FPR | Tỷ lệ khách hợp lệ bị can thiệp. "FPR nặng" chỉ tính giữ / chặn / khóa |
| KTC 95% (Wilson) | Khoảng mà tỷ lệ thật có thể nằm trong, do mẫu có hạn |
| Dev / test | Tập để chỉnh luật / tập chỉ chạy một lần sau khi khóa luật để đo khách quan |
| Seed | Số khởi tạo của bộ mô phỏng; seed khác thì dân số khách khác |
| Ablation | Bật dần từng phần của bộ luật để xem phần nào thật sự có ích |
| p95 | 95% lượt chấm điểm nhanh hơn con số này |
| Modular monolith | Một ứng dụng duy nhất, bên trong chia mô-đun rõ ràng |
| Worker | Tiến trình chạy nền, làm việc không cần trả lời khách ngay |
| Audit log | Nhật ký ai làm gì, lúc nào, vì sao |
