# Tổng quan dự án

> Cập nhật 2026-12-08. Đọc file này đầu tiên. Số liệu đã xác minh và các điểm còn mâu thuẫn: [NGUON_SU_THAT.md](NGUON_SU_THAT.md). Kiến trúc và bản đồ mã nguồn: [KIEN_TRUC.md](KIEN_TRUC.md). Cách gọi thống nhất: [CHUAN_NGON_NGU.md](CHUAN_NGON_NGU.md). Câu chuyện bảo vệ: [MACH_BAO_VE.md](MACH_BAO_VE.md).

## 1. Thông tin chung

- **Đề tài (dự kiến):** Xây dựng hệ thống kiểm soát rủi ro và ngăn ngừa lạm dụng chính sách trên sàn thương mại điện tử.
- Sinh viên: Luca, ngành Hệ thống thông tin quản lý, Trường Đại học Thủy Lợi. Giảng viên hướng dẫn: ThS. Tạ Chí Hiếu.
- Hạn nộp: khoảng cuối tháng 12/2026 (cần GVHD xác nhận). Bảo vệ dự kiến tháng 1/2027.

## 2. Đồ án giải quyết vấn đề gì

Sàn thương mại điện tử hay dùng hai chính sách để kéo khách mới: **mã giảm giá cho người mới** và **thanh toán khi nhận hàng (COD)**. Hai chính sách này cũng bị lợi dụng:

| Mã | Vấn đề | Hậu quả |
|---|---|---|
| P1 | Farm tài khoản gom mã người mới | Tiền khuyến mãi vào tay người lạm dụng, không có khách thật |
| P2 | Bùng hàng COD | Mất phí vận chuyển hai chiều, hàng bị kẹt |
| P3 | Bị khóa thì lập tài khoản mới làm lại | Lệnh khóa theo tài khoản mất tác dụng |
| P4 | Kiểm tra bằng tay: mỗi người một kiểu, không giải thích được vì sao chặn | Không truy vết được |
| P5 | Chặn nhầm khách thật (gia đình chung Wi-Fi, khách mới mua COD giá trị cao) | Mất khách, phát sinh khiếu nại |

Đồ án xây một hệ thống **phát hiện và hạn chế các hành vi này ngay lúc khách thao tác**, giải thích được từng quyết định, và để con người có tiếng nói cuối cùng.

**Đây không phải là:**
- Một sàn thương mại điện tử hoàn chỉnh. Shop chỉ là môi trường giao dịch để tạo tình huống. Giao hàng và thanh toán trả trước là mô phỏng.
- Một hệ thống dùng AI, học máy hay LLM. Bộ máy đánh giá rủi ro chấm điểm bằng quy tắc có giải thích.
- Một hệ thống đã chạy trên sàn thật. Mọi số đo đến từ dữ liệu mô phỏng có nhãn.

## 3. Ai dùng hệ thống

| Vai trò | Dùng ở đâu | Làm gì |
|---|---|---|
| Khách hàng (`customer`) | Shop | Mua hàng. Khi bị hạn chế chỉ thấy thông báo chung (không lộ quy tắc) và có nút gửi khiếu nại |
| Chuyên viên rủi ro (`analyst`) | Risk Console | Nhận hồ sơ, đọc bằng chứng, kết luận, chạy thử quy tắc |
| Quản lý rủi ro (`risk_manager`) | Risk Console | Thêm: sửa quy tắc, kết luận khiếu nại, khóa và gỡ khóa, xem nhật ký hoạt động |
| Quản trị viên (`admin`) | Risk Console | Thêm: mô phỏng tấn công, đặt lại dữ liệu demo |

Phân quyền kiểm tra ở backend: gọi thẳng API khi không đủ quyền vẫn bị từ chối (403).

## 4. Mục tiêu đo được

> Bản đề xuất ngày 2026-11-03, **chờ GVHD duyệt**. Viết sau các lần đo đầu tiên nên O4 giữ nguyên chỉ tiêu FPR ≤ 5% của đề cương và báo cáo trung thực là chưa đạt. Kết luận đạt hay chưa đạt chỉ dùng tập kiểm thử seed mới, chạy một lần sau khi khóa quy tắc. Đơn vị đo: tài khoản. Số liệu mới nhất ở KIEM_THU mục 3q.

| Mã | Mục tiêu | Chỉ số | Ngưỡng | Kết quả mới nhất | Đánh giá |
|---|---|---|---|---|---|
| O1 | Bắt lạm dụng kiểu đã biết | Độ phủ phát hiện kiểu đã biết | ≥ 80% | 57,0% (test_v5 seed 13) | Chưa đạt |
| O2 | Không làm phiền khách thông thường | Tỷ lệ can thiệp nhầm khách thông thường | ≤ 2% | 0/190 ở mọi lần đo | Đạt |
| O3 | Hạn chế chặn nhầm ca khó | Tỷ lệ can thiệp nhầm nhóm khách dễ nhầm | ≤ 20% | 22,7% (test_v5 seed 13) | Chưa đạt |
| O4 | Chỉ tiêu của đề cương | Tỷ lệ can thiệp nhầm toàn bộ khách hợp lệ | ≤ 5% | 11,7% (KTC 95%: 8,9–15,3%); can thiệp nhầm nặng 0,5% | Chưa đạt |
| O5 | Không làm chậm đặt hàng | Thời gian chấm điểm p95 | ≤ 45 ms (đề cương); ≤ 50 ms (đo lại) | 1 người ≤ 11,3 ms; 10 người ≤ 31,5 ms; 50 người 87–117 ms | Đạt một phần |
| O6 | Quyết định giải thích và truy vết được | % quyết định khác "cho phép" có quy tắc khớp, giá trị đặc trưng, nhật ký | 100% | 8/8 mục kiểm tra đạt | Đạt |
| O7 | Lệnh khóa không bị né bằng tài khoản mới | % tài khoản né khóa bị khóa thanh toán | ≥ 90% | 14/14 (KTC 95%: 78,5–100%, mẫu nhỏ) | Đạt trong lần đo này |
| O8 | Khách bị chặn nhầm có đường sửa sai | % quyết định hạn chế khiếu nại được | 100% | Có test tự động | Đạt (theo test) |
| O9 | Chuyên viên xử lý hồ sơ nhanh, nhất quán | Thời gian trung vị một hồ sơ; tỷ lệ hai người cùng kết luận | Đặt ngưỡng **trước** buổi đo (gợi ý ≤ 2 phút, ≥ 80%) | Chưa đo | Chưa đo |

Yêu cầu chi tiết (FR / NFR / BR / UC): [YEU_CAU.md](YEU_CAU.md). Kịch bản đo O9: [tu_van/2026-11-03_7_KHAI_NIEM_REVIEW.md](tu_van/2026-11-03_7_KHAI_NIEM_REVIEW.md) mục 4.

## 5. Phạm vi

| Mức | Nội dung | Trạng thái |
|---|---|---|
| MVP | 2 nhóm chính sách (mã giảm giá người mới, COD); bộ máy đánh giá rủi ro bằng quy tắc có phiên bản; Shop; Risk Console (giám sát, hồ sơ, quy tắc, báo cáo, nhật ký, mô phỏng tấn công); khiếu nại | Xong |
| Recommended | Điểm tin cậy tài khoản (ADR-009); khóa mua hàng tự động (ADR-010); truy vết né khóa (ADR-011); túi mã giảm giá; bộ mô phỏng dev / test | Xong |
| Advanced / Optional | Mạng liên kết tài khoản (xong bản cơ bản); học máy so sánh với quy tắc; tách bộ máy đánh giá thành dịch vụ dùng cho sàn khác | Mạng liên kết xong, còn lại là hướng phát triển |

**Ngoài phạm vi:** thanh toán thật, dữ liệu cá nhân thật, triển khai production.

## 6. Hiện trạng

**Đã hoàn thành:** Shop đủ luồng mua, 3 điểm kiểm soát chấm điểm thật; 18 quy tắc sửa được trên Risk Console (mỗi lần sửa tạo phiên bản mới, có chạy thử trên dữ liệu cũ); hồ sơ rủi ro, khiếu nại, khóa và gỡ khóa, nhật ký hoạt động, báo cáo, giám sát trực tiếp, mô phỏng tấn công; bộ mô phỏng, quét ngưỡng, thử bỏ từng thành phần, so với cách làm đối chứng; 227 test tự động; script vận hành `scripts\*.bat`.

**Chưa đạt hoặc còn giới hạn:**
- Độ phủ phát hiện kiểu đã biết 57% (mục tiêu 80%); kiểu mới gần như lọt (5,1%).
- Tỷ lệ can thiệp nhầm 11,7% (mục tiêu 5%); phần lớn là hạn chế nhẹ, can thiệp nhầm nặng chỉ 0,5%.
- 50 người đồng thời: p95 87–117 ms.
- Chưa đo thời gian xử lý hồ sơ của chuyên viên (O9).
- Dữ liệu hoàn toàn mô phỏng, tham số nhóm người dùng mô phỏng là giả định.
- Điểm tin cậy tài khoản chưa chứng minh được là giúp phát hiện thêm (ablation, KIEM_THU 3r).
- Khiếu nại mới tách vai trò, chưa chặn việc một người vừa kết luận hồ sơ vừa duyệt khiếu nại của hồ sơ đó.

**Việc còn lại:**
- [ ] Chốt O1–O9, mốc độ trễ 45 hay 50 ms và tên đề tài (có cụm "Ứng dụng Trí tuệ nhân tạo" trong khi hệ thống không dùng AI) với GVHD.
- [ ] Đo O9 (thời gian chuyên viên xử lý hồ sơ).
- [ ] Tra nguồn số liệu cho phần bối cảnh của quyển đồ án.
- [ ] Viết quyển đồ án theo [BAO_CAO_DAN_Y.md](BAO_CAO_DAN_Y.md) (mới ở mức dàn ý).
- [ ] Hoàn thiện slide bảo vệ và tập demo theo [KICH_BAN_DEMO.md](KICH_BAN_DEMO.md).

## 7. Rủi ro chính

| Rủi ro | Ảnh hưởng | Hướng xử lý |
|---|---|---|
| Không có dữ liệu gian lận thật | Khó khái quát kết quả | Mô phỏng có nhóm khách dễ nhầm và kiểu mới; ghi rõ giới hạn |
| Đặt mục tiêu sau khi đã đo | Bị coi là dời cột mốc | Giữ chỉ tiêu của đề cương, báo cáo chưa đạt; kiểm quy tắc mới trên seed mới |
| Phạm vi phình to | Không kịp viết báo cáo | Dừng thêm tính năng, chỉ sửa lỗi |
| Lạm dụng học máy | Khó giải thích, khó bảo vệ | Quy tắc làm lõi, học máy là hướng phát triển |
