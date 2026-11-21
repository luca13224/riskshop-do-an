# Kết quả mô phỏng: tập test_v5 (seed 13, scale 1)

> Tạo lúc 2026-11-21 11:04 UTC · Lần chạy #1 · Dấu vân tay bộ luật: `634cea121dc9909a…`
> **Toàn bộ dữ liệu là mô phỏng.** Kết quả phản ánh giả định của bộ mô phỏng (`backend/simulator/personas.py`), không chứng minh hiệu quả trên sàn thật.

## Chỉ số chính (đơn vị: tài khoản)
Một tài khoản bị coi là **bị gắn cờ** nếu có ít nhất một quyết định khác ALLOW (gỡ voucher, tắt COD, giữ đơn, chặn).

| | Bị gắn cờ | Không bị gắn cờ |
|---|---|---|
| **Lạm dụng (nhãn thật)** | TP = 75 | FN = 169 |
| **Hợp lệ (nhãn thật)** | FP = 25 | TN = 368 |

| Chỉ số | Giá trị |
|---|---|
| Precision | 75.0% (75/100; KTC 95%: 65.7%–82.5%) |
| Recall (tất cả kiểu lạm dụng) | 30.7% (75/244; KTC 95%: 25.3%–36.8%) |
| Recall: kiểu đã biết | 44.9% (74/165; KTC 95%: 37.5%–52.5%) |
| Recall: biến thể chưa biết | 1.3% (1/79; KTC 95%: 0.2%–6.8%) |
| FPR (tất cả khách hợp lệ) | 6.4% (25/393; KTC 95%: 4.3%–9.2%) |
| FPR: khách hợp lệ thông thường | 0.0% (0/190; KTC 95%: 0.0%–2.0%) |
| FPR: hard negative | 12.3% (25/203; KTC 95%: 8.5%–17.5%) |
| F1 | 43.6% |
| Accuracy | 69.5% |

## Theo persona
| Persona | Loại | Số tài khoản | Bị gắn cờ | Tỷ lệ | Bị khóa tài khoản | Voucher đã dùng |
|---|---|---|---|---|---|---|
| Né lệnh khóa: tài khoản mới chung ≥ 2 điểm với tài khoản bị khóa | Lạm dụng | 15 | 15 | 100% | 15 khóa do liên kết | 0 |
| Né lệnh khóa: chỉ giữ SĐT nhận hàng cũ | Lạm dụng (chưa biết) | 6 | 0 | 0% | — | 6 |
| Né lệnh khóa: nhiều tài khoản mới cùng máy, gom mã người mới | Lạm dụng | 10 | 10 | 100% | 10 khóa do liên kết | 0 |
| Người nhà dùng chung máy với tài khoản bị khóa | Hard negative | 8 | 0 | 0% | — | 6 |
| Đại gia đình dùng chung máy, giao về nhà bố mẹ | Hard negative | 40 | 6 | 15% | — | 9 |
| Bùng hàng COD | Lạm dụng | 15 | 9 | 60% | — | 0 |
| Tài khoản mới treo nhiều đơn COD | Lạm dụng | 6 | 4 | 67% | — | 0 |
| Ký túc xá chung địa chỉ, chung máy tính | Hard negative | 33 | 7 | 21% | — | 8 |
| Gia đình chung Wi-Fi/địa chỉ | Hard negative | 47 | 0 | 0% | — | 33 |
| Farm voucher | Lạm dụng | 49 | 24 | 49% | — | 25 |
| Farm nối chuỗi (thiết bị → SĐT → địa chỉ) | Lạm dụng | 38 | 0 | 0% | — | 38 |
| Farm nối chuỗi có mắt xích đứt | Lạm dụng (chưa biết) | 36 | 0 | 0% | — | 36 |
| Farm phân tán gom hàng về 2–3 điểm nhận | Lạm dụng (chưa biết) | 37 | 1 | 3% | — | 36 |
| Farm phân tán (mỗi tài khoản một máy, đổi IP) | Lạm dụng | 32 | 12 | 38% | — | 20 |
| Khách quen | Hợp lệ | 40 | 0 | 0% | — | 0 |
| Khách mới mua hàng giá trị cao (COD) | Hard negative | 10 | 2 | 20% | — | 0 |
| Khách mới đặt nhiều đơn COD liền nhau | Hard negative | 12 | 4 | 33% | — | 0 |
| Khách mới bình thường | Hợp lệ | 150 | 0 | 0% | — | 76 |
| Khách quen đặt nhiều đơn liên tiếp | Hard negative | 10 | 0 | 0% | — | 0 |
| Nhóm ở trọ chung nhà, mỗi người 4G riêng | Hard negative | 43 | 6 | 14% | — | 24 |

## Phát hiện theo nhóm (một farm bị phát hiện nếu ít nhất một tài khoản bị gắn cờ)
| Kiểu lạm dụng | Nhóm bị phát hiện / tổng |
|---|---|
| Bùng hàng COD | 9/15 |
| Tài khoản mới treo nhiều đơn COD | 4/6 |
| Farm nối chuỗi có mắt xích đứt | 0/4 |
| Farm nối chuỗi (thiết bị → SĐT → địa chỉ) | 0/5 |
| Farm voucher | 7/8 |
| Farm phân tán gom hàng về 2–3 điểm nhận | 1/5 |
| Farm phân tán (mỗi tài khoản một máy, đổi IP) | 5/5 |
| Né lệnh khóa: nhiều tài khoản mới cùng máy, gom mã người mới | 4/4 |
| Né lệnh khóa: chỉ giữ SĐT nhận hàng cũ | 0/6 |
| Né lệnh khóa: tài khoản mới chung ≥ 2 điểm với tài khoản bị khóa | 8/8 |

## So với baseline (cùng tài khoản, cùng nhãn)
Tỷ lệ kẻ lạm dụng trong dân số: 38.3%; Risk Engine gắn cờ 15.7% tài khoản. B1 được chấm bằng cách phát lại trên ảnh chụp đặc trưng của từng lần chấm điểm (xem `simulator/baselines.py`).

| Cách làm | Precision | Recall | F1 | FPR | Accuracy | TP / FP / FN |
|---|---|---|---|---|---|---|
| Risk Engine (lần chạy này) | 75.0% | 30.7% | 43.6% | 6.4% | 69.5% | 75 / 25 / 169 |
| B0 · Không kiểm soát | — | 0.0% | 0.0% | 0.0% | 61.7% | 0 / 0 / 244 |
| B1 · Luật thủ công (2 luật cứng) | 58.6% | 34.8% | 43.7% | 15.3% | 65.6% | 85 / 60 / 159 |
| B2 · Ngẫu nhiên, cùng tỷ lệ gắn cờ (kỳ vọng) | 38.3% | 15.7% | 22.3% | 15.7% | 58.0% | 38.3 / 61.7 / 205.7 |

B1 gắn cờ theo persona: Né lệnh khóa: tài khoản mới chung ≥ 2 điểm với tài khoản bị khóa 8/15, Né lệnh khóa: nhiều tài khoản mới cùng máy, gom mã người mới 10/10, Người nhà dùng chung máy với tài khoản bị khóa 6/8, Đại gia đình dùng chung máy, giao về nhà bố mẹ 10/40, Bùng hàng COD 15/15, Ký túc xá chung địa chỉ, chung máy tính 9/33, Farm voucher 30/49, Farm nối chuỗi (thiết bị → SĐT → địa chỉ) 11/38, Farm nối chuỗi có mắt xích đứt 11/36, Khách quen 35/40.

## Tác động nghiệp vụ trong lần chạy
- Mã người mới bị kẻ lạm dụng dùng thành công: **161** lượt; khách hợp lệ dùng: 156 lượt.
- Đơn COD theo persona và trạng thái: Người nhà dùng chung máy với tài khoản bị khóa CONFIRMED = 4, Đại gia đình dùng chung máy, giao về nhà bố mẹ CONFIRMED = 18, Bùng hàng COD CONFIRMED = 6, Tài khoản mới treo nhiều đơn COD CONFIRMED = 18, Ký túc xá chung địa chỉ, chung máy tính CONFIRMED = 14, Gia đình chung Wi-Fi/địa chỉ CONFIRMED = 16, Khách quen CONFIRMED = 40, Khách mới mua hàng giá trị cao (COD) CONFIRMED = 8, Khách mới đặt nhiều đơn COD liền nhau CONFIRMED = 33, Khách mới bình thường CONFIRMED = 76, Khách quen đặt nhiều đơn liên tiếp CONFIRMED = 40, Nhóm ở trọ chung nhà, mỗi người 4G riêng CONFIRMED = 22

## Độ trễ
- Thời gian chấm điểm rủi ro (đo ở server, 1381 lượt): p50 10.18 ms · p95 15.75 ms · p99 20.02 ms
- Toàn bộ request `voucher_apply` (453 lượt, trong cùng tiến trình, không qua mạng): p50 35.23 ms · p95 44.94 ms · p99 51.16 ms
- Toàn bộ request `payment_options` (314 lượt, trong cùng tiến trình, không qua mạng): p50 22.96 ms · p95 27.7 ms · p99 29.97 ms
- Toàn bộ request `place_order` (695 lượt, trong cùng tiến trình, không qua mạng): p50 39.21 ms · p95 50.77 ms · p99 57.82 ms
- Thời gian chạy: 144.2 giây cho 3409 bước; lỗi server: 0

## Giới hạn
- Thời gian bị nén: lịch sử quá khứ được tạo sẵn, còn mọi hành vi hiện tại diễn ra trong vài phút chạy.
- Chạy tuần tự trong một tiến trình: đây KHÔNG phải đo tải; độ trễ dưới tải đồng thời cần đo riêng.
- Hành vi, tỷ lệ và tham số persona là giả định; kết quả không khái quát cho dữ liệu thật.
- Chỉ số tính theo tài khoản: một tài khoản bị gắn cờ một lần là tính, bất kể mức hạn chế.
