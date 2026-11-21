# Kết quả mô phỏng: tập dev_v5 (seed 3, scale 1)

> Tạo lúc 2026-11-21 10:31 UTC · Lần chạy #1 · Dấu vân tay bộ luật: `b61c2cc8746e80d9…`
> **Toàn bộ dữ liệu là mô phỏng.** Kết quả phản ánh giả định của bộ mô phỏng (`backend/simulator/personas.py`), không chứng minh hiệu quả trên sàn thật.

## Chỉ số chính (đơn vị: tài khoản)
Một tài khoản bị coi là **bị gắn cờ** nếu có ít nhất một quyết định khác ALLOW (gỡ voucher, tắt COD, giữ đơn, chặn).

| | Bị gắn cờ | Không bị gắn cờ |
|---|---|---|
| **Lạm dụng (nhãn thật)** | TP = 63 | FN = 52 |
| **Hợp lệ (nhãn thật)** | FP = 21 | TN = 245 |

| Chỉ số | Giá trị |
|---|---|
| Precision | 75.0% (63/84; KTC 95%: 64.8%–83.0%) |
| Recall (tất cả kiểu lạm dụng) | 54.8% (63/115; KTC 95%: 45.7%–63.6%) |
| Recall: kiểu đã biết | 54.8% (63/115; KTC 95%: 45.7%–63.6%) |
| Recall: biến thể chưa biết | — |
| FPR (tất cả khách hợp lệ) | 7.9% (21/266; KTC 95%: 5.2%–11.8%) |
| FPR: khách hợp lệ thông thường | 0.0% (0/130; KTC 95%: 0.0%–2.9%) |
| FPR: hard negative | 15.4% (21/136; KTC 95%: 10.3%–22.4%) |
| F1 | 63.3% |
| Accuracy | 80.8% |

## Theo persona
| Persona | Loại | Số tài khoản | Bị gắn cờ | Tỷ lệ | Bị khóa tài khoản | Voucher đã dùng |
|---|---|---|---|---|---|---|
| Né lệnh khóa: tài khoản mới chung ≥ 2 điểm với tài khoản bị khóa | Lạm dụng | 8 | 8 | 100% | 8 khóa do liên kết | 0 |
| Né lệnh khóa: nhiều tài khoản mới cùng máy, gom mã người mới | Lạm dụng | 8 | 8 | 100% | 8 khóa do liên kết | 0 |
| Người nhà dùng chung máy với tài khoản bị khóa | Hard negative | 5 | 0 | 0% | — | 3 |
| Đại gia đình dùng chung máy, giao về nhà bố mẹ | Hard negative | 25 | 1 | 4% | — | 9 |
| Bùng hàng COD | Lạm dụng | 12 | 12 | 100% | — | 0 |
| Tài khoản mới treo nhiều đơn COD | Lạm dụng | 5 | 5 | 100% | — | 0 |
| Ký túc xá chung địa chỉ, chung máy tính | Hard negative | 30 | 2 | 7% | — | 7 |
| Gia đình chung Wi-Fi/địa chỉ | Hard negative | 21 | 0 | 0% | — | 16 |
| Farm voucher | Lạm dụng | 31 | 19 | 61% | — | 12 |
| Farm nối chuỗi (thiết bị → SĐT → địa chỉ) | Lạm dụng | 28 | 4 | 14% | — | 24 |
| Farm phân tán (mỗi tài khoản một máy, đổi IP) | Lạm dụng | 23 | 7 | 30% | — | 16 |
| Khách quen | Hợp lệ | 30 | 0 | 0% | — | 0 |
| Khách mới mua hàng giá trị cao (COD) | Hard negative | 8 | 8 | 100% | — | 0 |
| Khách mới đặt nhiều đơn COD liền nhau | Hard negative | 8 | 4 | 50% | — | 0 |
| Khách mới bình thường | Hợp lệ | 100 | 0 | 0% | — | 41 |
| Khách quen đặt nhiều đơn liên tiếp | Hard negative | 8 | 0 | 0% | — | 0 |
| Nhóm ở trọ chung nhà, mỗi người 4G riêng | Hard negative | 31 | 6 | 19% | — | 19 |

## Phát hiện theo nhóm (một farm bị phát hiện nếu ít nhất một tài khoản bị gắn cờ)
| Kiểu lạm dụng | Nhóm bị phát hiện / tổng |
|---|---|
| Bùng hàng COD | 12/12 |
| Farm voucher | 6/6 |
| Farm nối chuỗi (thiết bị → SĐT → địa chỉ) | 4/4 |
| Tài khoản mới treo nhiều đơn COD | 5/5 |
| Farm phân tán (mỗi tài khoản một máy, đổi IP) | 4/4 |
| Né lệnh khóa: tài khoản mới chung ≥ 2 điểm với tài khoản bị khóa | 5/5 |
| Né lệnh khóa: nhiều tài khoản mới cùng máy, gom mã người mới | 3/3 |

## So với baseline (cùng tài khoản, cùng nhãn)
Tỷ lệ kẻ lạm dụng trong dân số: 30.2%; Risk Engine gắn cờ 22.1% tài khoản. B1 được chấm bằng cách phát lại trên ảnh chụp đặc trưng của từng lần chấm điểm (xem `simulator/baselines.py`).

| Cách làm | Precision | Recall | F1 | FPR | Accuracy | TP / FP / FN |
|---|---|---|---|---|---|---|
| Risk Engine (lần chạy này) | 75.0% | 54.8% | 63.3% | 7.9% | 80.8% | 63 / 21 / 52 |
| B0 · Không kiểm soát | — | 0.0% | 0.0% | 0.0% | 69.8% | 0 / 0 / 115 |
| B1 · Luật thủ công (2 luật cứng) | 63.6% | 48.7% | 55.2% | 12.0% | 76.1% | 56 / 32 / 59 |
| B2 · Ngẫu nhiên, cùng tỷ lệ gắn cờ (kỳ vọng) | 30.2% | 22.1% | 25.5% | 22.1% | 61.1% | 25.4 / 58.6 / 89.6 |

B1 gắn cờ theo persona: Né lệnh khóa: tài khoản mới chung ≥ 2 điểm với tài khoản bị khóa 8/8, Né lệnh khóa: nhiều tài khoản mới cùng máy, gom mã người mới 8/8, Người nhà dùng chung máy với tài khoản bị khóa 3/5, Đại gia đình dùng chung máy, giao về nhà bố mẹ 3/25, Bùng hàng COD 12/12, Ký túc xá chung địa chỉ, chung máy tính 3/30, Farm voucher 19/31, Farm nối chuỗi (thiết bị → SĐT → địa chỉ) 9/28, Khách quen 23/30.

## Tác động nghiệp vụ trong lần chạy
- Mã người mới bị kẻ lạm dụng dùng thành công: **52** lượt; khách hợp lệ dùng: 95 lượt.
- Đơn COD theo persona và trạng thái: Người nhà dùng chung máy với tài khoản bị khóa CONFIRMED = 3, Đại gia đình dùng chung máy, giao về nhà bố mẹ CONFIRMED = 11, Tài khoản mới treo nhiều đơn COD CONFIRMED = 10, Ký túc xá chung địa chỉ, chung máy tính CONFIRMED = 18, Gia đình chung Wi-Fi/địa chỉ CONFIRMED = 8, Khách quen CONFIRMED = 30, Khách mới mua hàng giá trị cao (COD) PENDING_REVIEW = 1, Khách mới đặt nhiều đơn COD liền nhau CONFIRMED = 16, Khách mới bình thường CONFIRMED = 46, Khách quen đặt nhiều đơn liên tiếp CONFIRMED = 24, Nhóm ở trọ chung nhà, mỗi người 4G riêng CONFIRMED = 16

## Độ trễ
- Thời gian chấm điểm rủi ro (đo ở server, 800 lượt): p50 10.31 ms · p95 15.01 ms · p99 18.86 ms
- Toàn bộ request `voucher_apply` (234 lượt, trong cùng tiến trình, không qua mạng): p50 36.34 ms · p95 45.73 ms · p99 54.1 ms
- Toàn bộ request `payment_options` (212 lượt, trong cùng tiến trình, không qua mạng): p50 23.62 ms · p95 28.13 ms · p99 34.6 ms
- Toàn bộ request `place_order` (399 lượt, trong cùng tiến trình, không qua mạng): p50 39.88 ms · p95 51.5 ms · p99 57.0 ms
- Thời gian chạy: 85.0 giây cho 2001 bước; lỗi server: 0

## Giới hạn
- Thời gian bị nén: lịch sử quá khứ được tạo sẵn, còn mọi hành vi hiện tại diễn ra trong vài phút chạy.
- Chạy tuần tự trong một tiến trình: đây KHÔNG phải đo tải; độ trễ dưới tải đồng thời cần đo riêng.
- Hành vi, tỷ lệ và tham số persona là giả định; kết quả không khái quát cho dữ liệu thật.
- Chỉ số tính theo tài khoản: một tài khoản bị gắn cờ một lần là tính, bất kể mức hạn chế.
