# NGUỒN SỰ THẬT — Thông tin đã xác minh và điểm còn mâu thuẫn

> Cập nhật 2026-11-30, đối chiếu trực tiếp với mã nguồn trên nhánh `main`. Khi tài liệu khác (đề cương, slide cũ, poster) mâu thuẫn với file này thì **file này và mã nguồn thắng**; nếu mã nguồn đổi, sửa file này trước.
> Thứ tự tin cậy: mã nguồn và cấu hình → kết quả test → dữ liệu thực nghiệm → tài liệu kỹ thuật → đề cương → slide cũ.

## 1. Bảng đối chiếu

| Nội dung | Thông tin hiện tại | Nguồn xác nhận | Trạng thái |
|---|---|---|---|
| Công nghệ backend | Python 3.11, FastAPI 0.162, SQLAlchemy 2.1, Alembic, PyMySQL, argon2 (băm mật khẩu) | `backend/requirements.txt` | Đã xác minh |
| Công nghệ frontend | React 19, TypeScript 6, Vite 8, Tailwind 4, TanStack Query 5 | `frontend/package.json` | Đã xác minh |
| CSDL | MariaDB của XAMPP; CSDL mô phỏng riêng `riskshop_sim` | `backend/.env.example`, `docs/SO_TAY_VAN_HANH.md` | Đã xác minh |
| MongoDB, Redis, Celery, LLM, học máy | **Không dùng.** Đề cương từng nêu; ADR-003 thay bằng bảng `jobs` + tiến trình xử lý nền riêng | `backend/app/core/jobs.py` (dòng 1), tìm toàn mã nguồn không thấy | Đã xác minh |
| Kiến trúc | Modular monolith: 1 backend, 13 mô-đun trong `backend/app/modules/` (appeals, audit, auth, cart, cases, catalog, events, lab, order, promotion, reports, risk, simulation); 1 worker riêng đọc bảng `jobs` (việc: mở hồ sơ, chạy Mô phỏng tấn công); 1 frontend gồm Shop và Risk Console | `backend/app/modules/`, `backend/worker/main.py` | Đã xác minh |
| Phạm vi nghiệp vụ | Mã giảm giá người mới, thanh toán khi nhận hàng (COD), né lệnh khóa bằng tài khoản mới | `docs/TONG_QUAN.md` mục 2, 4 | Đã xác minh |
| Điểm kiểm soát | 3 thời điểm: áp mã (`voucher_apply`), xem lựa chọn thanh toán (`payment_options`), đặt hàng (`place_order`) | `seed.py` (contexts), `docs/BO_LUAT_RUI_RO.md` mục 1 | Đã xác minh |
| Số quy tắc | **18 quy tắc (R01–R18)**. R09, R15 là quy tắc tích cực (trừ điểm rủi ro). R16 không cộng điểm chính sách, chỉ trừ điểm tin cậy và dùng cho khóa liên kết. Con số "16" là bộ quy tắc trước ADR-014 (R17) và ADR-016 (R18) | `backend/app/modules/risk/seed.py` (`len(RULES) == 18`) | Đã xác minh |
| Số đặc trưng | 18 mã đặc trưng F01–F18 (vài mã gồm 2 trường, ví dụ F06, F07) | `backend/app/modules/risk/features.py`, `BO_LUAT_RUI_RO.md` mục 2 | Đã xác minh |
| Cách chấm điểm | Điểm từng chính sách (mã giảm giá, COD) = tổng điểm quy tắc khớp, kẹp 0–100. Quy tắc có độ mạnh: Mạnh / Vừa / Yếu | `service.py` dòng 544, `BO_LUAT_RUI_RO.md` mục 3 | Đã xác minh |
| Ngưỡng quyết định | Mã giảm giá: ≥ 50 gỡ mã, ≥ 80 mở case. COD: ≥ 40 ẩn COD, ≥ 70 **và** ≥ 1 quy tắc mạnh thì giữ đơn, ≥ 90 **và** ≥ 2 quy tắc mạnh thì chặn | `seed.py` (POLICIES), `service.py` hàm `decide` | Đã xác minh |
| Các mức quyết định | `ALLOW`, `ALLOW_WITH_RESTRICTION` (gỡ mã / ẩn COD), `REVIEW` (giữ đơn chờ duyệt), `BLOCK` (chặn đơn). Ngoài ra **khóa quyền mua hàng**: tự động 24 giờ khi cố đặt lặp (ADR-010), khóa kẻ né lệnh khóa (ADR-011, 013, 015), nhân viên khóa / gỡ trên Console | `service.py`, `account_restrictions` | Đã xác minh |
| Điểm tin cậy (Điểm tin cậy tài khoản) | `trust = min(100, 100 − tổng điểm mọi luật khớp)`, bỏ R08, R17. Tác dụng: < 30 thì mở hồ sơ; ≤ 0 thì ẩn COD; dưới mức tối thiểu của mã thì gỡ mã. Chỉ thêm hạn chế, không tự giữ hay chặn đơn | `service.py` dòng 218–231, 307–320 | Đã xác minh |
| Vai trò thật của điểm tin cậy | Ablation: thêm lớp tin cậy (v3, v3.1) **không đổi tài khoản nào bị gắn cờ** trên dev seed 1 và test seed 14. Hiện chỉ chứng minh được vai trò giải thích và ưu tiên mở hồ sơ, **không** chứng minh tăng khả năng phát hiện | `docs/KIEM_THU.md` mục 3r | Đã xác minh |
| Khiếu nại | Khách gửi khiếu nại cho quyết định hạn chế trong 30 ngày; chỉ quản lý rủi ro / quản trị viên kết luận; chấp nhận thì tự miễn trừ hoặc gỡ khóa; có audit | `backend/app/modules/appeals/` | Đã xác minh |
| "Xét 4 mắt" | Mới là **tách vai trò** (chuyên viên rủi ro không kết luận được khiếu nại). Mã nguồn **chưa chặn** việc cùng một người vừa kết luận hồ sơ vừa duyệt khiếu nại của hồ sơ đó | `appeals/router.py` dòng 25, `appeals/service.py` hàm `resolve` | Cần đối chiếu (nói "tách vai trò", không nói "4 mắt") |
| Phân quyền | 4 vai trò: customer, chuyên viên rủi ro, risk_manager, admin; kiểm tra ở backend (gọi thẳng API vẫn bị 403) | `auth/deps.py`, `require_roles` | Đã xác minh |
| Dữ liệu kiểm thử | Hoàn toàn mô phỏng: bộ mô phỏng sinh nhóm người dùng mô phỏng có nhãn, gọi API thật qua TestClient, nhãn ở bảng `sim_labels`. Dev: `dev_v5` seed 1–3 (1.122 tài khoản). Test: mỗi seed chạy một lần; đã dùng seed 2–14 | `backend/simulator/`, `docs/thuc_nghiem/` | Đã xác minh |
| Chỉ số đánh giá | Precision, recall, F1, FPR (2 định nghĩa: mọi can thiệp / nặng), KTC 95% Wilson. Đơn vị: tài khoản | `simulator/runner.py`, `sweep.py`, `KIEM_THU.md` 3q | Đã xác minh |
| Kết quả chính | test_v5 seed 13, ngưỡng A: precision 68,1%, recall 40,2% (đã biết 57,0%, chưa biết 5,1%), F1 50,5%, FPR 11,7% (8,9–15,3%), FPR nặng 0,5% (2/393), khách thường 0/190 | `KIEM_THU.md` 3q | Đã xác minh |
| So với cách làm đối chứng | test_v3 seed 8: Bộ máy đánh giá rủi ro F1 59,8% / quy tắc thủ công 51,9% / ngẫu nhiên 27,8%; khách quen bị bắt nhầm 0/40 so với 30/40 | `KIEM_THU.md` 3j | Đã xác minh (bộ quy tắc cũ hơn, dân số v3) |
| Hiệu năng | p95 chấm điểm: 1 người 10,2–11,3 ms; 10 người 16,7–31,5 ms; 50 người 87–117 ms (máy phát triển, 4 worker) | `KIEM_THU.md` 3p | Đã xác minh |
| Mục tiêu hiệu năng | Đề cương: **p95 ≤ 45 ms** (độ trễ thêm vào checkout). TONG_QUAN O5: **≤ 50 ms** (chấm điểm). Cả hai đều đạt ở 1 và 10 người, chưa đạt ở 50 người | Đề cương; `TONG_QUAN.md` mục 3 | Cần đối chiếu: chốt một con số với GVHD. Slide dùng 45 ms (chặt hơn, kết quả không đổi) |
| Test tự động | 227 test qua (chạy lại 2026-11-30, 4 phút) | `pytest` trong `backend/` | Đã xác minh |
| Explainability / audit | 8/8 mục kiểm tra đạt 100% trên dữ liệu demo (2026-11-03) | `backend/scripts/audit_check.py`, `KIEM_THU.md` 3g | Đã xác minh (dữ liệu demo cũ, nên chạy lại sau buổi tập) |
| Chức năng thật / mô phỏng | Thật: Shop đặt hàng, chấm điểm, quyết định, hồ sơ, khiếu nại, khóa / gỡ khóa, sửa quy tắc có phiên bản, audit, báo cáo, Mô phỏng tấn công. Mô phỏng: giao hàng (nhân viên bấm "giao thành công / thất bại"), thanh toán trả trước (không có cổng thanh toán), dữ liệu khách | Mã nguồn các mô-đun | Đã xác minh |
| Triển khai thực tế | Chỉ chạy trên máy local. Chưa triển khai trên sàn thật, chưa có người dùng thật | `SO_TAY_VAN_HANH.md` | Đã xác minh |

## 2. Mâu thuẫn đã gặp và cách xử lý

| Mâu thuẫn | Nguyên nhân | Cách dùng trong báo cáo, slide |
|---|---|---|
| 16 hay 18 quy tắc | Bộ quy tắc lớn dần qua ADR-008 → ADR-016 | Luôn nói **18 quy tắc**; nhắc R16 không cộng điểm chính sách |
| 12 hay 13 mô-đun | Poster đếm mô-đun nghiệp vụ, bỏ `simulation` | Nói "13 mô-đun trong mã nguồn, trong đó `simulation`, `lab` phục vụ thực nghiệm" |
| 45 ms hay 50 ms | Đề cương 45 ms; mục tiêu đo lại 50 ms (03/11) | Ghi cả hai, kết quả đạt cả hai ở ≤ 10 người |
| Đề cương có MongoDB, Redis, Celery, LLM | Phạm vi thu hẹp, ADR-003 | Đưa vào bảng đối chiếu đề cương (đạt / điều chỉnh / chưa) |
| Tên đề tài có "Ứng dụng Trí tuệ nhân tạo" | Đề tài đăng ký có chữ AI, hệ thống không dùng AI / học máy | Chờ GVHD chốt tên. Không mô tả quy tắc là AI |
| Điểm tin cậy tài khoản là "thành phần đánh giá" | Ablation cho thấy không đổi danh sách gắn cờ | Trình bày là lớp giải thích và ưu tiên mở hồ sơ |
| Số liệu ở nhiều seed khác nhau | Mỗi thực nghiệm dùng seed test mới để tránh tối ưu theo test | Luôn ghi tên tập và seed cạnh con số |

## 3. Chưa có bằng chứng

- O9: thời gian chuyên viên rủi ro xử lý một hồ sơ, độ nhất quán giữa hai người. Chưa đo.
- Hiệu quả trên dữ liệu sàn thật, chi phí tiết kiệm thật bằng tiền.
- Kiểm định thống kê cặp (ví dụ McNemar) giữa bộ máy đánh giá rủi ro và quy tắc thủ công.
- Kiểm tra bảo mật độc lập (mới tự rà theo checklist, `docs/KIEM_TRA_BAO_MAT.md`).
