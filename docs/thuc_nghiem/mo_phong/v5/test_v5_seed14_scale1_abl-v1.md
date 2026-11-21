# Kết quả mô phỏng: tập test_v5 (seed 14, scale 1)

> Tạo lúc 2026-11-21 11:40 UTC · Lần chạy #1 · Dấu vân tay bộ luật: `71afb39a3f77a0c9…` · Luật bị tắt: ADDR_VOUCHER_RING, PHONE_MULTI_ACCOUNTS, ADDRESS_HOPPING, VOUCHER_SUBSIDY_HIGH, PROFITABLE_CUSTOMER, COD_OPEN_NEW_ACCOUNT, CLUSTER_CHAIN, LINKED_TO_BANNED · Tắt lớp điểm tin cậy
> **Toàn bộ dữ liệu là mô phỏng.** Kết quả phản ánh giả định của bộ mô phỏng (`backend/simulator/personas.py`), không chứng minh hiệu quả trên sàn thật.

## Chỉ số chính (đơn vị: tài khoản)
Một tài khoản bị coi là **bị gắn cờ** nếu có ít nhất một quyết định khác ALLOW (gỡ voucher, tắt COD, giữ đơn, chặn).

| | Bị gắn cờ | Không bị gắn cờ |
|---|---|---|
| **Lạm dụng (nhãn thật)** | TP = 77 | FN = 183 |
| **Hợp lệ (nhãn thật)** | FP = 15 | TN = 364 |

| Chỉ số | Giá trị |
|---|---|
| Precision | 83.7% (77/92; KTC 95%: 74.8%–89.9%) |
| Recall (tất cả kiểu lạm dụng) | 29.6% (77/260; KTC 95%: 24.4%–35.4%) |
| Recall: kiểu đã biết | 41.9% (77/184; KTC 95%: 35.0%–49.1%) |
| Recall: biến thể chưa biết | 0.0% (0/76; KTC 95%: 0.0%–4.8%) |
| FPR (tất cả khách hợp lệ) | 4.0% (15/379; KTC 95%: 2.4%–6.4%) |
| FPR: khách hợp lệ thông thường | 0.0% (0/190; KTC 95%: 0.0%–2.0%) |
| FPR: hard negative | 7.9% (15/189; KTC 95%: 4.9%–12.7%) |
| F1 | 43.8% |
| Accuracy | 69.0% |

## Theo persona
| Persona | Loại | Số tài khoản | Bị gắn cờ | Tỷ lệ | Bị khóa tài khoản | Voucher đã dùng |
|---|---|---|---|---|---|---|
| Né lệnh khóa: tài khoản mới chung ≥ 2 điểm với tài khoản bị khóa | Lạm dụng | 17 | 8 | 47% | — | 9 |
| Né lệnh khóa: chỉ giữ SĐT nhận hàng cũ | Lạm dụng (chưa biết) | 6 | 0 | 0% | — | 6 |
| Né lệnh khóa: nhiều tài khoản mới cùng máy, gom mã người mới | Lạm dụng | 14 | 10 | 71% | — | 4 |
| Người nhà dùng chung máy với tài khoản bị khóa | Hard negative | 8 | 0 | 0% | — | 6 |
| Đại gia đình dùng chung máy, giao về nhà bố mẹ | Hard negative | 38 | 0 | 0% | — | 13 |
| Bùng hàng COD | Lạm dụng | 15 | 15 | 100% | — | 0 |
| Tài khoản mới treo nhiều đơn COD | Lạm dụng | 6 | 0 | 0% | — | 0 |
| Ký túc xá chung địa chỉ, chung máy tính | Hard negative | 37 | 4 | 11% | — | 11 |
| Gia đình chung Wi-Fi/địa chỉ | Hard negative | 38 | 1 | 3% | — | 22 |
| Farm voucher | Lạm dụng | 60 | 44 | 73% | — | 16 |
| Farm nối chuỗi (thiết bị → SĐT → địa chỉ) | Lạm dụng | 38 | 0 | 0% | — | 38 |
| Farm nối chuỗi có mắt xích đứt | Lạm dụng (chưa biết) | 34 | 0 | 0% | — | 34 |
| Farm phân tán gom hàng về 2–3 điểm nhận | Lạm dụng (chưa biết) | 36 | 0 | 0% | — | 36 |
| Farm phân tán (mỗi tài khoản một máy, đổi IP) | Lạm dụng | 34 | 0 | 0% | — | 34 |
| Khách quen | Hợp lệ | 40 | 0 | 0% | — | 0 |
| Khách mới mua hàng giá trị cao (COD) | Hard negative | 10 | 10 | 100% | — | 0 |
| Khách mới đặt nhiều đơn COD liền nhau | Hard negative | 12 | 0 | 0% | — | 0 |
| Khách mới bình thường | Hợp lệ | 150 | 0 | 0% | — | 74 |
| Khách quen đặt nhiều đơn liên tiếp | Hard negative | 10 | 0 | 0% | — | 0 |
| Nhóm ở trọ chung nhà, mỗi người 4G riêng | Hard negative | 36 | 0 | 0% | — | 25 |

## Phát hiện theo nhóm (một farm bị phát hiện nếu ít nhất một tài khoản bị gắn cờ)
| Kiểu lạm dụng | Nhóm bị phát hiện / tổng |
|---|---|
| Bùng hàng COD | 15/15 |
| Farm phân tán (mỗi tài khoản một máy, đổi IP) | 0/5 |
| Farm nối chuỗi (thiết bị → SĐT → địa chỉ) | 0/5 |
| Tài khoản mới treo nhiều đơn COD | 0/6 |
| Farm phân tán gom hàng về 2–3 điểm nhận | 0/5 |
| Farm voucher | 8/8 |
| Farm nối chuỗi có mắt xích đứt | 0/4 |
| Né lệnh khóa: tài khoản mới chung ≥ 2 điểm với tài khoản bị khóa | 5/8 |
| Né lệnh khóa: chỉ giữ SĐT nhận hàng cũ | 0/6 |
| Né lệnh khóa: nhiều tài khoản mới cùng máy, gom mã người mới | 4/4 |

## So với baseline (cùng tài khoản, cùng nhãn)
Tỷ lệ kẻ lạm dụng trong dân số: 40.7%; Risk Engine gắn cờ 14.4% tài khoản. B1 được chấm bằng cách phát lại trên ảnh chụp đặc trưng của từng lần chấm điểm (xem `simulator/baselines.py`).

| Cách làm | Precision | Recall | F1 | FPR | Accuracy | TP / FP / FN |
|---|---|---|---|---|---|---|
| Risk Engine (lần chạy này) | 83.7% | 29.6% | 43.8% | 4.0% | 69.0% | 77 / 15 / 183 |
| B0 · Không kiểm soát | — | 0.0% | 0.0% | 0.0% | 59.3% | 0 / 0 / 260 |
| B1 · Luật thủ công (2 luật cứng) | 69.7% | 41.5% | 52.0% | 12.4% | 68.9% | 108 / 47 / 152 |
| B2 · Ngẫu nhiên, cùng tỷ lệ gắn cờ (kỳ vọng) | 40.7% | 14.4% | 21.3% | 14.4% | 56.6% | 37.4 / 54.6 / 222.6 |

B1 gắn cờ theo persona: Né lệnh khóa: tài khoản mới chung ≥ 2 điểm với tài khoản bị khóa 15/17, Né lệnh khóa: nhiều tài khoản mới cùng máy, gom mã người mới 14/14, Người nhà dùng chung máy với tài khoản bị khóa 6/8, Đại gia đình dùng chung máy, giao về nhà bố mẹ 4/38, Bùng hàng COD 15/15, Ký túc xá chung địa chỉ, chung máy tính 4/37, Farm voucher 46/60, Farm nối chuỗi (thiết bị → SĐT → địa chỉ) 13/38, Farm nối chuỗi có mắt xích đứt 5/34, Khách quen 33/40.

## Tác động nghiệp vụ trong lần chạy
- Mã người mới bị kẻ lạm dụng dùng thành công: **177** lượt; khách hợp lệ dùng: 151 lượt.
- Đơn COD theo persona và trạng thái: Người nhà dùng chung máy với tài khoản bị khóa CONFIRMED = 5, Đại gia đình dùng chung máy, giao về nhà bố mẹ CONFIRMED = 20, Tài khoản mới treo nhiều đơn COD CONFIRMED = 20, Ký túc xá chung địa chỉ, chung máy tính CONFIRMED = 19, Gia đình chung Wi-Fi/địa chỉ CONFIRMED = 15, Khách quen CONFIRMED = 40, Khách mới mua hàng giá trị cao (COD) PENDING_REVIEW = 3, Khách mới đặt nhiều đơn COD liền nhau CONFIRMED = 36, Khách mới bình thường CONFIRMED = 68, Khách quen đặt nhiều đơn liên tiếp CONFIRMED = 40, Nhóm ở trọ chung nhà, mỗi người 4G riêng CONFIRMED = 19

## Độ trễ
- Thời gian chấm điểm rủi ro (đo ở server, 1373 lượt): p50 8.56 ms · p95 15.31 ms · p99 21.31 ms
- Toàn bộ request `voucher_apply` (445 lượt, trong cùng tiến trình, không qua mạng): p50 28.87 ms · p95 42.9 ms · p99 54.02 ms
- Toàn bộ request `payment_options` (307 lượt, trong cùng tiến trình, không qua mạng): p50 18.06 ms · p95 26.83 ms · p99 30.66 ms
- Toàn bộ request `place_order` (697 lượt, trong cùng tiến trình, không qua mạng): p50 31.24 ms · p95 48.43 ms · p99 69.34 ms
- Thời gian chạy: 121.6 giây cho 3407 bước; lỗi server: 0

## Giới hạn
- Thời gian bị nén: lịch sử quá khứ được tạo sẵn, còn mọi hành vi hiện tại diễn ra trong vài phút chạy.
- Chạy tuần tự trong một tiến trình: đây KHÔNG phải đo tải; độ trễ dưới tải đồng thời cần đo riêng.
- Hành vi, tỷ lệ và tham số persona là giả định; kết quả không khái quát cho dữ liệu thật.
- Chỉ số tính theo tài khoản: một tài khoản bị gắn cờ một lần là tính, bất kể mức hạn chế.
