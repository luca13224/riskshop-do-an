# Kết quả mô phỏng: tập test_v5 (seed 13, scale 1)

> Tạo lúc 2026-11-21 11:01 UTC · Lần chạy #1 · Dấu vân tay bộ luật: `b61c2cc8746e80d9…`
> **Toàn bộ dữ liệu là mô phỏng.** Kết quả phản ánh giả định của bộ mô phỏng (`backend/simulator/personas.py`), không chứng minh hiệu quả trên sàn thật.

## Chỉ số chính (đơn vị: tài khoản)
Một tài khoản bị coi là **bị gắn cờ** nếu có ít nhất một quyết định khác ALLOW (gỡ voucher, tắt COD, giữ đơn, chặn).

| | Bị gắn cờ | Không bị gắn cờ |
|---|---|---|
| **Lạm dụng (nhãn thật)** | TP = 98 | FN = 146 |
| **Hợp lệ (nhãn thật)** | FP = 46 | TN = 347 |

| Chỉ số | Giá trị |
|---|---|
| Precision | 68.1% (98/144; KTC 95%: 60.1%–75.1%) |
| Recall (tất cả kiểu lạm dụng) | 40.2% (98/244; KTC 95%: 34.2%–46.4%) |
| Recall: kiểu đã biết | 57.0% (94/165; KTC 95%: 49.3%–64.3%) |
| Recall: biến thể chưa biết | 5.1% (4/79; KTC 95%: 2.0%–12.3%) |
| FPR (tất cả khách hợp lệ) | 11.7% (46/393; KTC 95%: 8.9%–15.3%) |
| FPR: khách hợp lệ thông thường | 0.0% (0/190; KTC 95%: 0.0%–2.0%) |
| FPR: hard negative | 22.7% (46/203; KTC 95%: 17.4%–28.9%) |
| F1 | 50.5% |
| Accuracy | 69.9% |

## Theo persona
| Persona | Loại | Số tài khoản | Bị gắn cờ | Tỷ lệ | Bị khóa tài khoản | Voucher đã dùng |
|---|---|---|---|---|---|---|
| Né lệnh khóa: tài khoản mới chung ≥ 2 điểm với tài khoản bị khóa | Lạm dụng | 15 | 15 | 100% | 15 khóa do liên kết | 0 |
| Né lệnh khóa: chỉ giữ SĐT nhận hàng cũ | Lạm dụng (chưa biết) | 6 | 0 | 0% | — | 6 |
| Né lệnh khóa: nhiều tài khoản mới cùng máy, gom mã người mới | Lạm dụng | 10 | 10 | 100% | 10 khóa do liên kết | 0 |
| Người nhà dùng chung máy với tài khoản bị khóa | Hard negative | 8 | 0 | 0% | — | 6 |
| Đại gia đình dùng chung máy, giao về nhà bố mẹ | Hard negative | 40 | 6 | 15% | — | 9 |
| Bùng hàng COD | Lạm dụng | 15 | 13 | 87% | — | 0 |
| Tài khoản mới treo nhiều đơn COD | Lạm dụng | 6 | 6 | 100% | — | 0 |
| Ký túc xá chung địa chỉ, chung máy tính | Hard negative | 33 | 7 | 21% | — | 8 |
| Gia đình chung Wi-Fi/địa chỉ | Hard negative | 47 | 8 | 17% | — | 25 |
| Farm voucher | Lạm dụng | 49 | 33 | 67% | — | 16 |
| Farm nối chuỗi (thiết bị → SĐT → địa chỉ) | Lạm dụng | 38 | 5 | 13% | — | 33 |
| Farm nối chuỗi có mắt xích đứt | Lạm dụng (chưa biết) | 36 | 3 | 8% | — | 33 |
| Farm phân tán gom hàng về 2–3 điểm nhận | Lạm dụng (chưa biết) | 37 | 1 | 3% | — | 36 |
| Farm phân tán (mỗi tài khoản một máy, đổi IP) | Lạm dụng | 32 | 12 | 38% | — | 20 |
| Khách quen | Hợp lệ | 40 | 0 | 0% | — | 0 |
| Khách mới mua hàng giá trị cao (COD) | Hard negative | 10 | 10 | 100% | — | 0 |
| Khách mới đặt nhiều đơn COD liền nhau | Hard negative | 12 | 9 | 75% | — | 0 |
| Khách mới bình thường | Hợp lệ | 150 | 0 | 0% | — | 76 |
| Khách quen đặt nhiều đơn liên tiếp | Hard negative | 10 | 0 | 0% | — | 0 |
| Nhóm ở trọ chung nhà, mỗi người 4G riêng | Hard negative | 43 | 6 | 14% | — | 24 |

## Phát hiện theo nhóm (một farm bị phát hiện nếu ít nhất một tài khoản bị gắn cờ)
| Kiểu lạm dụng | Nhóm bị phát hiện / tổng |
|---|---|
| Bùng hàng COD | 13/15 |
| Tài khoản mới treo nhiều đơn COD | 6/6 |
| Farm nối chuỗi có mắt xích đứt | 3/4 |
| Farm nối chuỗi (thiết bị → SĐT → địa chỉ) | 5/5 |
| Farm voucher | 8/8 |
| Farm phân tán gom hàng về 2–3 điểm nhận | 1/5 |
| Farm phân tán (mỗi tài khoản một máy, đổi IP) | 5/5 |
| Né lệnh khóa: nhiều tài khoản mới cùng máy, gom mã người mới | 4/4 |
| Né lệnh khóa: chỉ giữ SĐT nhận hàng cũ | 0/6 |
| Né lệnh khóa: tài khoản mới chung ≥ 2 điểm với tài khoản bị khóa | 8/8 |

## So với baseline (cùng tài khoản, cùng nhãn)
Tỷ lệ kẻ lạm dụng trong dân số: 38.3%; Risk Engine gắn cờ 22.6% tài khoản. B1 được chấm bằng cách phát lại trên ảnh chụp đặc trưng của từng lần chấm điểm (xem `simulator/baselines.py`).

| Cách làm | Precision | Recall | F1 | FPR | Accuracy | TP / FP / FN |
|---|---|---|---|---|---|---|
| Risk Engine (lần chạy này) | 68.1% | 40.2% | 50.5% | 11.7% | 69.9% | 98 / 46 / 146 |
| B0 · Không kiểm soát | — | 0.0% | 0.0% | 0.0% | 61.7% | 0 / 0 / 244 |
| B1 · Luật thủ công (2 luật cứng) | 58.6% | 34.8% | 43.7% | 15.3% | 65.6% | 85 / 60 / 159 |
| B2 · Ngẫu nhiên, cùng tỷ lệ gắn cờ (kỳ vọng) | 38.3% | 22.6% | 28.4% | 22.6% | 56.4% | 55.2 / 88.8 / 188.8 |

B1 gắn cờ theo persona: Né lệnh khóa: tài khoản mới chung ≥ 2 điểm với tài khoản bị khóa 8/15, Né lệnh khóa: nhiều tài khoản mới cùng máy, gom mã người mới 10/10, Người nhà dùng chung máy với tài khoản bị khóa 6/8, Đại gia đình dùng chung máy, giao về nhà bố mẹ 10/40, Bùng hàng COD 15/15, Ký túc xá chung địa chỉ, chung máy tính 9/33, Farm voucher 30/49, Farm nối chuỗi (thiết bị → SĐT → địa chỉ) 11/38, Farm nối chuỗi có mắt xích đứt 11/36, Khách quen 35/40.

## Tác động nghiệp vụ trong lần chạy
- Mã người mới bị kẻ lạm dụng dùng thành công: **144** lượt; khách hợp lệ dùng: 148 lượt.
- Đơn COD theo persona và trạng thái: Người nhà dùng chung máy với tài khoản bị khóa CONFIRMED = 4, Đại gia đình dùng chung máy, giao về nhà bố mẹ CONFIRMED = 18, Bùng hàng COD CONFIRMED = 2, Tài khoản mới treo nhiều đơn COD CONFIRMED = 12, Ký túc xá chung địa chỉ, chung máy tính CONFIRMED = 14, Gia đình chung Wi-Fi/địa chỉ CONFIRMED = 16, Khách quen CONFIRMED = 40, Khách mới mua hàng giá trị cao (COD) PENDING_REVIEW = 2, Khách mới đặt nhiều đơn COD liền nhau CONFIRMED = 24, Khách mới bình thường CONFIRMED = 76, Khách quen đặt nhiều đơn liên tiếp CONFIRMED = 40, Nhóm ở trọ chung nhà, mỗi người 4G riêng CONFIRMED = 22

## Độ trễ
- Thời gian chấm điểm rủi ro (đo ở server, 1381 lượt): p50 10.57 ms · p95 16.63 ms · p99 21.92 ms
- Toàn bộ request `voucher_apply` (453 lượt, trong cùng tiến trình, không qua mạng): p50 36.72 ms · p95 48.0 ms · p99 111.47 ms
- Toàn bộ request `payment_options` (314 lượt, trong cùng tiến trình, không qua mạng): p50 23.74 ms · p95 29.24 ms · p99 33.47 ms
- Toàn bộ request `place_order` (695 lượt, trong cùng tiến trình, không qua mạng): p50 40.86 ms · p95 55.75 ms · p99 192.4 ms
- Thời gian chạy: 152.6 giây cho 3409 bước; lỗi server: 0

## Giới hạn
- Thời gian bị nén: lịch sử quá khứ được tạo sẵn, còn mọi hành vi hiện tại diễn ra trong vài phút chạy.
- Chạy tuần tự trong một tiến trình: đây KHÔNG phải đo tải; độ trễ dưới tải đồng thời cần đo riêng.
- Hành vi, tỷ lệ và tham số persona là giả định; kết quả không khái quát cho dữ liệu thật.
- Chỉ số tính theo tài khoản: một tài khoản bị gắn cờ một lần là tính, bất kể mức hạn chế.
