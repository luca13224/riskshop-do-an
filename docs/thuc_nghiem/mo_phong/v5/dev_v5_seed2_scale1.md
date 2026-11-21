# Kết quả mô phỏng: tập dev_v5 (seed 2, scale 1)

> Tạo lúc 2026-11-21 10:34 UTC · Lần chạy #1 · Dấu vân tay bộ luật: `b61c2cc8746e80d9…`
> **Toàn bộ dữ liệu là mô phỏng.** Kết quả phản ánh giả định của bộ mô phỏng (`backend/simulator/personas.py`), không chứng minh hiệu quả trên sàn thật.

## Chỉ số chính (đơn vị: tài khoản)
Một tài khoản bị coi là **bị gắn cờ** nếu có ít nhất một quyết định khác ALLOW (gỡ voucher, tắt COD, giữ đơn, chặn).

| | Bị gắn cờ | Không bị gắn cờ |
|---|---|---|
| **Lạm dụng (nhãn thật)** | TP = 63 | FN = 50 |
| **Hợp lệ (nhãn thật)** | FP = 22 | TN = 240 |

| Chỉ số | Giá trị |
|---|---|
| Precision | 74.1% (63/85; KTC 95%: 63.9%–82.2%) |
| Recall (tất cả kiểu lạm dụng) | 55.8% (63/113; KTC 95%: 46.6%–64.6%) |
| Recall: kiểu đã biết | 55.8% (63/113; KTC 95%: 46.6%–64.6%) |
| Recall: biến thể chưa biết | — |
| FPR (tất cả khách hợp lệ) | 8.4% (22/262; KTC 95%: 5.6%–12.4%) |
| FPR: khách hợp lệ thông thường | 0.0% (0/130; KTC 95%: 0.0%–2.9%) |
| FPR: hard negative | 16.7% (22/132; KTC 95%: 11.3%–23.9%) |
| F1 | 63.6% |
| Accuracy | 80.8% |

## Theo persona
| Persona | Loại | Số tài khoản | Bị gắn cờ | Tỷ lệ | Bị khóa tài khoản | Voucher đã dùng |
|---|---|---|---|---|---|---|
| Né lệnh khóa: tài khoản mới chung ≥ 2 điểm với tài khoản bị khóa | Lạm dụng | 8 | 8 | 100% | 8 khóa do liên kết | 0 |
| Né lệnh khóa: nhiều tài khoản mới cùng máy, gom mã người mới | Lạm dụng | 8 | 8 | 100% | 8 khóa do liên kết | 0 |
| Người nhà dùng chung máy với tài khoản bị khóa | Hard negative | 5 | 0 | 0% | — | 2 |
| Đại gia đình dùng chung máy, giao về nhà bố mẹ | Hard negative | 23 | 1 | 4% | — | 10 |
| Bùng hàng COD | Lạm dụng | 12 | 12 | 100% | — | 0 |
| Tài khoản mới treo nhiều đơn COD | Lạm dụng | 5 | 5 | 100% | — | 0 |
| Ký túc xá chung địa chỉ, chung máy tính | Hard negative | 27 | 4 | 15% | — | 7 |
| Gia đình chung Wi-Fi/địa chỉ | Hard negative | 28 | 0 | 0% | — | 17 |
| Farm voucher | Lạm dụng | 33 | 21 | 64% | — | 12 |
| Farm nối chuỗi (thiết bị → SĐT → địa chỉ) | Lạm dụng | 26 | 4 | 15% | — | 22 |
| Farm phân tán (mỗi tài khoản một máy, đổi IP) | Lạm dụng | 21 | 5 | 24% | — | 16 |
| Khách quen | Hợp lệ | 30 | 0 | 0% | — | 0 |
| Khách mới mua hàng giá trị cao (COD) | Hard negative | 8 | 8 | 100% | — | 0 |
| Khách mới đặt nhiều đơn COD liền nhau | Hard negative | 8 | 7 | 88% | — | 0 |
| Khách mới bình thường | Hợp lệ | 100 | 0 | 0% | — | 45 |
| Khách quen đặt nhiều đơn liên tiếp | Hard negative | 8 | 0 | 0% | — | 0 |
| Nhóm ở trọ chung nhà, mỗi người 4G riêng | Hard negative | 25 | 2 | 8% | — | 16 |

## Phát hiện theo nhóm (một farm bị phát hiện nếu ít nhất một tài khoản bị gắn cờ)
| Kiểu lạm dụng | Nhóm bị phát hiện / tổng |
|---|---|
| Bùng hàng COD | 12/12 |
| Farm phân tán (mỗi tài khoản một máy, đổi IP) | 4/4 |
| Tài khoản mới treo nhiều đơn COD | 5/5 |
| Farm voucher | 6/6 |
| Farm nối chuỗi (thiết bị → SĐT → địa chỉ) | 4/4 |
| Né lệnh khóa: tài khoản mới chung ≥ 2 điểm với tài khoản bị khóa | 5/5 |
| Né lệnh khóa: nhiều tài khoản mới cùng máy, gom mã người mới | 3/3 |

## So với baseline (cùng tài khoản, cùng nhãn)
Tỷ lệ kẻ lạm dụng trong dân số: 30.1%; Risk Engine gắn cờ 22.7% tài khoản. B1 được chấm bằng cách phát lại trên ảnh chụp đặc trưng của từng lần chấm điểm (xem `simulator/baselines.py`).

| Cách làm | Precision | Recall | F1 | FPR | Accuracy | TP / FP / FN |
|---|---|---|---|---|---|---|
| Risk Engine (lần chạy này) | 74.1% | 55.8% | 63.6% | 8.4% | 80.8% | 63 / 22 / 50 |
| B0 · Không kiểm soát | — | 0.0% | 0.0% | 0.0% | 69.9% | 0 / 0 / 113 |
| B1 · Luật thủ công (2 luật cứng) | 68.2% | 51.3% | 58.6% | 10.3% | 78.1% | 58 / 27 / 55 |
| B2 · Ngẫu nhiên, cùng tỷ lệ gắn cờ (kỳ vọng) | 30.1% | 22.7% | 25.9% | 22.7% | 60.9% | 25.6 / 59.4 / 87.4 |

B1 gắn cờ theo persona: Né lệnh khóa: tài khoản mới chung ≥ 2 điểm với tài khoản bị khóa 8/8, Né lệnh khóa: nhiều tài khoản mới cùng máy, gom mã người mới 8/8, Người nhà dùng chung máy với tài khoản bị khóa 2/5, Đại gia đình dùng chung máy, giao về nhà bố mẹ 3/23, Bùng hàng COD 12/12, Ký túc xá chung địa chỉ, chung máy tính 5/27, Farm voucher 23/33, Farm nối chuỗi (thiết bị → SĐT → địa chỉ) 7/26, Khách quen 17/30.

## Tác động nghiệp vụ trong lần chạy
- Mã người mới bị kẻ lạm dụng dùng thành công: **50** lượt; khách hợp lệ dùng: 97 lượt.
- Đơn COD theo persona và trạng thái: Người nhà dùng chung máy với tài khoản bị khóa CONFIRMED = 3, Đại gia đình dùng chung máy, giao về nhà bố mẹ CONFIRMED = 9, Tài khoản mới treo nhiều đơn COD CONFIRMED = 10, Ký túc xá chung địa chỉ, chung máy tính CONFIRMED = 17, Gia đình chung Wi-Fi/địa chỉ CONFIRMED = 13, Khách quen CONFIRMED = 30, Khách mới mua hàng giá trị cao (COD) PENDING_REVIEW = 3, Khách mới đặt nhiều đơn COD liền nhau CONFIRMED = 16, Khách mới bình thường CONFIRMED = 48, Khách quen đặt nhiều đơn liên tiếp CONFIRMED = 24, Nhóm ở trọ chung nhà, mỗi người 4G riêng CONFIRMED = 13

## Độ trễ
- Thời gian chấm điểm rủi ro (đo ở server, 790 lượt): p50 9.74 ms · p95 14.7 ms · p99 18.13 ms
- Toàn bộ request `payment_options` (215 lượt, trong cùng tiến trình, không qua mạng): p50 22.73 ms · p95 28.1 ms · p99 33.61 ms
- Toàn bộ request `place_order` (388 lượt, trong cùng tiến trình, không qua mạng): p50 38.86 ms · p95 49.69 ms · p99 55.93 ms
- Toàn bộ request `voucher_apply` (242 lượt, trong cùng tiến trình, không qua mạng): p50 34.47 ms · p95 42.47 ms · p99 48.27 ms
- Thời gian chạy: 83.5 giây cho 1997 bước; lỗi server: 0

## Giới hạn
- Thời gian bị nén: lịch sử quá khứ được tạo sẵn, còn mọi hành vi hiện tại diễn ra trong vài phút chạy.
- Chạy tuần tự trong một tiến trình: đây KHÔNG phải đo tải; độ trễ dưới tải đồng thời cần đo riêng.
- Hành vi, tỷ lệ và tham số persona là giả định; kết quả không khái quát cho dữ liệu thật.
- Chỉ số tính theo tài khoản: một tài khoản bị gắn cờ một lần là tính, bất kể mức hạn chế.
