# Kiểm thử và thực nghiệm

> Trạng thái: **Đang dùng**. Kết quả dưới đây là số thật từ các lần chạy đã ghi lại trong `docs/thuc_nghiem/`.

## 1. Kiểm thử tự động (pytest, `backend/tests`)
Chạy trên CSDL riêng `riskshop_test` (xóa sạch trước mỗi test), qua đúng các migration thật.
- Unit test từng quy tắc và ma trận quyết định (`test_risk_rules.py`).
- Kịch bản end-to-end qua API: mỗi loại lạm dụng có kịch bản "lạm dụng" và "hợp lệ dễ nhầm" (`test_risk_scenarios.py`).
- Checkout: idempotency, khóa tồn kho, lượt dùng mã giảm giá (`test_order.py`, `test_cart.py`).
- Hồ sơ, phân quyền, nhật ký hoạt động, Mô phỏng tấn công, trang quy tắc, báo cáo, demo reset.
- Giới hạn đăng nhập sai, che email trên Console, xem liên hệ có lý do + audit (`test_privacy.py`).
- Bộ mô phỏng: khoảng tin cậy Wilson, tái lập theo seed, chạy quy mô nhỏ, F1, accuracy và cách làm đối chứng (`test_simulator.py`).
- Danh sách sản phẩm: sắp xếp theo giá, lọc khoảng giá, từ chối tham số sai (`test_catalog.py`); Console Đơn hàng: lọc trạng thái, tìm mã đơn, phân trang, đếm theo trạng thái (`test_order.py`); robots.txt, sitemap (`test_seo.py`).
- Điểm tin cậy và túi mã giảm giá (`test_trust.py`); khóa quyền mua hàng tự động, gỡ khóa, khiếu nại gỡ khóa (`test_restrictions.py`).
- Né lệnh khóa bằng tài khoản mới, gia đình chung máy, chung IP, khóa thủ công (`test_linked_ban.py`, `test_restrictions.py`).
- Cụm tài khoản mới nối chuỗi (R18); gia đình và cụm chỉ một loại điểm chung không bị bắt; chuẩn hóa địa chỉ ngõ / ngách / tỉnh, không gộp "12/5" (`test_cluster_chain.py`, `test_order.py`).
- Danh sách tài khoản bị khóa: trạng thái đang hiệu lực / hết hạn / đã gỡ, lọc, che email, gỡ khóa hiện người gỡ, khách bị chặn (`test_restriction_list.py`).
- Bộ nhớ đệm quy tắc và ngưỡng: dùng bản cũ trong thời hạn, làm mới khi hết hạn hoặc khi bị xóa (`test_rule_cache.py`).
- Chạy thử quy tắc trên quyết định cũ: không đổi tham số thì không đổi gì và phát lại khớp 100%; giảm điểm thì đúng lượt bị nới; chỉ đọc; khách bị chặn (`test_backtest.py`).
- Ablation: tắt khóa né khóa / cố đặt lặp có hiệu lực và trả lại hàm gốc sau khi chạy; đủ 8 cấu hình (`test_simulator.py`).
- Quét ngưỡng: dời ngưỡng đúng, không đụng phần điểm tin cậy, kẹp trong 0–101, Δ = 0 cho đúng quyết định của engine (`test_sweep.py`).
- Lần chạy gần nhất: **227 test qua** (2026-11-21).

## 2. Thực nghiệm mô phỏng (`backend/simulator`)
```
.venv/Scripts/python -m simulator --dataset dev --seed 1
.venv/Scripts/python -m simulator --dataset test --seed 2 --confirm-test
```
- Chạy trên CSDL riêng `riskshop_sim` (bị xóa mỗi lần chạy). Mỗi tài khoản giả gọi **đúng API** của shop qua `TestClient`.
- Nhãn thật lưu ở `sim_labels`; bộ máy đánh giá rủi ro không bao giờ đọc bảng này.
- Nhóm người dùng mô phỏng hợp lệ: khách mới, khách quen. nhóm khách hợp lệ dễ nhầm (hợp lệ nhưng dễ nhầm): gia đình chung Wi-Fi/địa chỉ, khách mới mua COD giá trị cao, khách quen đặt nhiều đơn.
  Lạm dụng: farm mã giảm giá, bùng hàng COD. Tập test thêm 2 **biến thể chưa biết**: farm phân tán (mỗi tài khoản một máy, đổi IP), tài khoản mới treo nhiều đơn COD.
- Đơn vị đo: tài khoản. Bị gắn cờ = có ít nhất một quyết định khác ALLOW.
- **Quy tắc chống học thuộc:** chỉ tinh chỉnh quy tắc trên tập phát triển; tập kiểm thử chạy một lần sau khi khóa quy tắc. Báo cáo ghi dấu vân tay bộ quy tắc để kiểm chứng.

## 3. Kết quả (bộ quy tắc v1, dấu vân tay `3df073b71c7a9362…`)
| Chỉ số | Dev (seed 1, 212 tài khoản) | Test (seed 2, 356 tài khoản) |
|---|---|---|
| Precision | 81,4% (35/43) | 74,7% (59/79) |
| Recall tất cả | 85,4% (35/41) | 57,8% (59/102) |
| Recall kiểu đã biết | 85,4% | 85,5% (59/69) |
| Recall biến thể chưa biết | — | **0% (0/33)** |
| FPR khách thông thường | 0% (0/130) | 0% (0/190) |
| FPR nhóm khách hợp lệ dễ nhầm | 19,5% (8/41) | 31,2% (20/64) |
| Độ trễ chấm điểm p95 | 7,78 ms | 11,5 ms |

Chi tiết và KTC 95%: [dev](thuc_nghiem/mo_phong/v1/dev_seed1_scale1.md), [test](thuc_nghiem/mo_phong/v1/test_seed2_scale1.md).

### Đọc kết quả (trung thực)
- Kiểu lạm dụng đã biết được bắt ổn định giữa dev và test (~85%), khách bình thường không bị ảnh hưởng.
- **Biến thể chưa biết lọt hoàn toàn.** Quy tắc dựa vào thiết bị/IP/địa chỉ dùng chung, nên farm tách thiết bị + đổi IP không để lại dấu vết chung. Đây là giới hạn cố hữu của rule-based, là lý do đề xuất hướng phát triển (đồ thị liên kết, ML).
- nhóm khách hợp lệ dễ nhầm bị ảnh hưởng: khách mới mua COD giá trị cao 100% bị giữ chờ duyệt (đúng thiết kế fail-closed, chấp nhận đánh đổi); gia đình đông người (5–6 người, chỉ có ở tập kiểm thử) bị gỡ mã giảm giá vì vượt ngưỡng "≥5 tài khoản/địa chỉ".
- Bùng hàng COD chỉ bắt được ~50–67%: kẻ có lịch sử ngắn (dưới 3 đơn) chưa đủ dữ liệu cho quy tắc tỉ lệ thất bại.
- Quyết định 2026-10-30: giữ bộ quy tắc v1, các điểm yếu trên trình bày là giới hạn và hướng phát triển (đồ thị liên kết tài khoản, ML).
- Sau lần chạy test, không chỉnh quy tắc dựa trên kết quả này. Nếu sửa quy tắc, phải sinh tập kiểm thử mới (seed khác) để đánh giá lại.

## 3r. Ablation bộ quy tắc cùng seed, cùng dân số (2026-11-21, theo yêu cầu GVHD)
GVHD nhận xét (mốc 06/12): các bảng v2 / v3 / v3.1 trước đây chạy khác seed nên không so được. Lần này `backend/simulator/ablation.py` chạy **8 cấu hình cộng dồn trên cùng một tập dữ liệu, cùng seed**. Mỗi dòng bằng dòng trên cộng một mốc ADR, nên chênh lệch giữa hai dòng liền nhau là đóng góp của mốc đó.

Cách làm:
- Hai cơ chế khóa không phải quy tắc chấm điểm (cố đặt lặp: ADR-010; né lệnh khóa: ADR-011/013/015) được bật / tắt riêng.
- Tham số quy tắc là **bản hiện tại**. Ví dụ bậc R07 đã đổi ở ADR-014 thì mọi cấu hình đều dùng bậc mới. Bảng đo đóng góp của từng thành phần, không phục dựng nguyên trạng bộ quy tắc cũ.
- Đã chạy trên dev_v5 seed 1 và test_v5 seed 14 (seed mới). Trên test, mỗi cấu hình chạy đúng một lần; script từ chối chạy lại seed test đã dùng.
- Cấu hình v5 trên dev ra đúng số của lần chạy thường (cùng dấu vân tay `b61c2cc8`), nên cách tắt / bật không làm sai lệch kết quả.

| test_v5 seed 14 (260 lạm dụng, 379 hợp lệ) | Precision | Recall (đã biết / chưa biết) | F1 | FPR (KTC 95%) | FPR dễ nhầm | FPR nặng | Mã người mới bị gom |
|---|---|---|---|---|---|---|---|
| B0: không kiểm soát | – | 0% | 0% | 0% | 0% | 0% | 239 |
| v1: R01–R10 | 83,7% | 29,6% (41,9% / 0%) | 43,8% | 4,0% (2,4–6,4%) | 7,9% | 0,8% | 177 |
| v2: + R11 (ADR-008) | 82,7% | 35,0% (49,5% / 0%) | 49,2% | 5,0% (3,2–7,7%) | 10,1% | 0,8% | 163 |
| v3: + R12–R15, điểm tin cậy, khóa cố đặt lặp (ADR-009, 010) | 82,7% | 35,0% | 49,2% | 5,0% | 10,1% | 0,8% | 163 |
| v3.1: quy tắc về đơn không trừ điểm tài khoản (ADR-012) | 82,7% | 35,0% | 49,2% | 5,0% | 10,1% | 0,8% | 163 |
| v3.2: + R16, khóa kẻ né lệnh khóa (ADR-011, 013, 015) | 84,5% | 40,0% (56,5% / 0%) | 54,3% | 5,0% | 10,1% | 0,8% | 150 |
| v4: + R17 treo đơn COD (ADR-014) | 79,7% | 42,3% (59,8% / 0%) | 55,3% | 7,4% (5,2–10,5%) | 14,8% | 0,8% | 150 |
| **v5: + R18 cụm nối chuỗi (ADR-016), hiện tại** | **80,7%** | **45,0% (62,5% / 2,6%)** | **57,8%** | **7,4%** | 14,8% | **0,8%** | **143** |

Bảng đầy đủ kèm số bắt được / bắt nhầm theo từng nhóm: [test seed 14](thuc_nghiem/ablation/ablation_test_v5_seed14.md) ([log lần chạy](thuc_nghiem/ablation/ablation_test_v5_seed14_log.txt)), [dev seed 1](thuc_nghiem/ablation/ablation_dev_v5_seed1.md).

### Đọc kết quả (trung thực)
- **v3 và v3.1 trùng hệt v2, trên cả dev lẫn test.** Thêm R12–R15, lớp điểm tin cậy và khóa vì cố đặt lặp **không đổi một tài khoản nào** bị gắn cờ trong bộ mô phỏng này. Lớp tin cậy chỉ chạm tới những tài khoản mà quy tắc điểm đã gắn cờ sẵn. Theo đúng góp ý của GVHD: **báo cáo không dùng v3 / v3.1 làm lập luận cho hiệu quả phát hiện.** Lớp tin cậy vẫn giữ trong hệ thống, nhưng vai trò được trình bày là giải thích cho chuyên viên rủi ro (bậc tin cậy, phần trừ điểm từng quy tắc) và khóa mã theo mức tin cậy, chưa có số đo chứng minh nó bắt thêm được ai.
- **Các mốc thật sự có đóng góp** (test seed 14):
  - R11: farm phân tán từ 0/34 lên 14/34.
  - R16 và khóa né khóa: kẻ né khóa (kiểu đã biết) từ 18/31 lên 31/31. Biến thể chưa biết "chỉ chung một điểm" vẫn 0/6.
  - R17: kẻ treo đơn COD từ 0/6 lên 6/6.
  - R18: farm nối chuỗi từ 0 lên 7/72.
  - Từ v1 đến v5, F1 tăng từ 43,8% lên 57,8%, số mã người mới bị gom giảm từ 177 xuống 143 (B0: 239).
- **Đánh đổi lớn nhất là R17:** bắt thêm 6 kẻ treo đơn nhưng 9/12 khách mới đặt nhiều đơn COD phải trả trước, FPR từ 5,0% lên 7,4%. Đây là đánh đổi đã chọn ở ADR-014 (khách vẫn mua được, chỉ không dùng COD), và 3q cho thấy bỏ nó cũng không đưa FPR về ≤ 5% một cách bền vững.
- **FPR nặng đứng yên ở 0,8% từ v1** (3/379): đều là khách mới mua COD giá trị cao bị giữ đơn chờ duyệt (R08, thiết kế fail-closed). Không mốc nào sau v1 làm tăng chặn nhầm nặng.
- **Biến thể chưa biết gần như lọt hết ở mọi cấu hình** (v5: 2,6%). Thêm quy tắc cho kiểu đã biết không giúp gì cho kiểu chưa biết. Đây là giới hạn cố hữu của rule-based.
- FPR của v5 dao động theo seed: 7,4% ở seed 14 so với 11,7% ở seed 13 (3q). Nguyên nhân: số khách dễ nhầm bị gắn cờ khác nhau giữa hai dân số, ví dụ đại gia đình 0/38 ở seed 14 so với 6/40 ở seed 13. Vì vậy báo cáo nêu khoảng, không nêu một con số duy nhất.

## 3q. Chọn ngưỡng bằng đường precision–recall, báo FPR tại điểm hoạt động (2026-11-21, theo yêu cầu GVHD, mục tiêu O4)
Yêu cầu của GVHD (mốc 29/11): chốt ngưỡng bằng đường PR trên dev, báo FPR tại điểm hoạt động; FPR > 5% thì báo số thật kèm phân tích.

**Cách làm.**
- `backend/simulator/sweep.py` phát lại mọi quyết định của một lần chạy dev qua đúng hàm `decide()`, với 2 núm:
  - Δ: dời mọi ngưỡng điểm của ma trận, từ −20 đến +60 điểm.
  - s: hạ mức tin cậy tối thiểu để dùng mã, gồm 0, −10, −20, −30 và tắt hẳn lớp tin cậy.
- Ở cấu hình gốc, phát lại khớp **100%** quyết định thật ở cả 3 seed.
- Gộp 3 seed dev_v5 (1.122 tài khoản) bằng cách cộng số đếm.
- Ba điểm ứng viên được chọn theo tiêu chí viết trước khi chạy test:
  - **A:** ngưỡng hiện tại.
  - **B:** recall giảm tối đa 10 điểm %, chọn FPR nhóm dễ nhầm thấp nhất. Kết quả B trùng A.
  - **C:** trong các điểm có FPR ≤ 5%, chọn điểm có recall cao nhất. Kết quả là Δ = +5.
- Luca chọn **A làm điểm chính, C làm điểm phụ**, khai báo trước. Mỗi cấu hình chạy test_v5 seed 13 **đúng một lần**.
- Báo cáo quét: [quet_nguong_dev_v5.md](thuc_nghiem/nguong/quet_nguong_dev_v5.md), kèm đường PR và biểu đồ FPR theo Δ.

**Hai định nghĩa FPR (báo cả hai, không đổi định nghĩa cho đẹp):**
- **FPR (mọi can thiệp):** khách hợp lệ bị gỡ mã, ẩn COD, giữ hoặc chặn ít nhất một lần. Đây là định nghĩa dùng từ đầu.
- **FPR nặng:** khách hợp lệ bị giữ đơn, chặn đơn hoặc khóa, tức không mua được ngay.

| test_v5 seed 13 (637 tài khoản, 244 lạm dụng) | **A: ngưỡng hiện tại (chính)** | C: Δ = +5 (phụ) |
|---|---|---|
| Precision | 68,1% (98/144) | 75,0% (75/100) |
| Recall tất cả | 40,2% (98/244) | 30,7% (75/244) |
| Recall kiểu đã biết / biến thể chưa biết | 57,0% (94/165) / 5,1% (4/79) | 44,8% (74/165) / 1,3% (1/79) |
| F1 | 50,5% | 43,6% |
| **FPR (mọi can thiệp)** | **11,7% (46/393), KTC 95%: 8,9–15,3%** | **6,4% (25/393), KTC 95%: 4,4–9,2%** |
| FPR khách thường / nhóm dễ nhầm | 0% (0/190) / 22,7% (46/203) | 0% / 12,3% (25/203) |
| **FPR nặng (giữ / chặn / khóa)** | **0,5% (2/393), KTC 95%: 0,1–1,8%** | 0% (0/393) |

Số liệu: [A](thuc_nghiem/mo_phong/v5/test_v5_seed13_scale1.md) ([đo hai định nghĩa](thuc_nghiem/mo_phong/v5/test_v5_seed13_scale1_measure.json)), [C](thuc_nghiem/mo_phong/v5/test_v5_seed13_scale1_offset+5.md) ([đo hai định nghĩa](thuc_nghiem/mo_phong/v5/test_v5_seed13_scale1_offset+5_measure.json)). A cùng dấu vân tay bộ quy tắc với seed 12 (`b61c2cc8…`), C khác vì ngưỡng khác (`634cea12…`).

### Đọc kết quả (trung thực)
- **O4 (FPR ≤ 5%) chưa đạt ở cả hai điểm.** A: 11,7%. C: 6,4%. Ngay cả khi chọn ngưỡng để đạt 5% trên dev (4,9%), sang test vẫn vượt. Đúng như dự báo, vì trên dev C chỉ đạt sát nút.
- **Chặn nhầm nặng thấp.** Khách hợp lệ bị giữ hoặc chặn đơn chỉ 0,5% (2 khách mới mua COD giá trị cao, đơn bị giữ chờ duyệt). Khách thường không bị can thiệp lần nào. Phần còn lại của FPR là **hạn chế nhẹ**: gỡ mã người mới, ẩn COD, yêu cầu trả trước. Khách vẫn mua được và có đường khiếu nại.
- **Vì sao không dời ngưỡng để đạt 5%** (số đếm theo nhóm, dev gộp 3 seed):
  - Từ A sang C, hệ thống mất 16/36 kẻ bùng hàng COD, 13/15 kẻ treo đơn COD và 12/12 tài khoản farm nối chuỗi.
  - Đổi lại chỉ bớt chặn nhầm 16 khách mới mua COD giá trị cao và 13 khách mới đặt nhiều đơn COD.
  - Lý do: R17 và R18 cho đúng +40 điểm, bằng ngưỡng hạn chế COD. Dời +5 tức là xóa tác dụng của ADR-014 và ADR-016.
  - Trên test, C mất 9,5 điểm recall (từ 40,2% xuống 30,7%) để giảm 5,3 điểm FPR (từ 11,7% xuống 6,4%).
- **FP còn lại không ngưỡng điểm nào gỡ được.** Ký túc xá, ở trọ chung 4G và đại gia đình chiếm 19/46 FP ở A, và vẫn còn nguyên cả 19 ở C. Lý do là họ dùng chung máy, Wi-Fi, địa chỉ giống hệt farm. Ngay cả khi điểm quy tắc không bao giờ đủ ngưỡng (Δ = +101), lớp điểm tin cậy vẫn gắn cờ họ: FPR dev 3,9%, nhóm dễ nhầm 7,8%. Đây là giới hạn cố hữu của tín hiệu "dùng chung hạ tầng", không phải lỗi ngưỡng.
- **Quyết định: giữ ngưỡng A.** Báo O4 là chưa đạt, kèm phân tích trên. Hướng giảm FPR mà không mất recall phải là **tín hiệu mới** phân biệt được nhà chung với farm (ví dụ hành vi mua thật, lịch sử giao hàng thành công), không phải dời ngưỡng.
- Recall của kiểu đã biết ổn định qua các seed test (seed 12: 56,7%, seed 13: 57,0%). Recall chung thấp vì 79/244 tài khoản là biến thể chưa biết, gần như lọt hết. Giới hạn này đã nêu từ bộ quy tắc v1.

## 3p. Sau ADR-017: cache quy tắc + nhiều tiến trình xử lý nền (2026-11-19, mục tiêu O5)
Cùng máy, 4 worker uvicorn, `--spread` (mỗi người một sản phẩm, địa chỉ riêng: các lượt chấm điểm chạy song song thật), 3 lượt × 200 đơn mỗi mức. "Trước" chạy từ worktree của commit chưa có cache, "sau" là code hiện tại; chạy nối tiếp, không chạy gì khác song song.

| Người dùng đồng thời | Chấm điểm p50 / p95 trước (ms) | **Chấm điểm p50 / p95 sau (ms)** | Request đặt hàng p95 trước → sau (ms) |
|---|---|---|---|
| 1 | 11,1–11,5 / 13,7–15,2 | **7,7–8,3 / 10,2–11,3** | 34,5–38,4 → 30,6–34,5 |
| 10 | 15,1–18,8 / 24,8–44,9 | **11,1–11,6 / 16,7–31,5** | 92–143 → 76–127 |
| 50 | 47,1–53,1 / 132–175 | **32,9–36,2 / 87–117** | 633–692 → 518–668 |

Mọi request đều thành công (3.600 / 3.600 mã 201). Dữ liệu: [trước](thuc_nghiem/do_tai/load_test_20261119_spread_w4_before.json), [sau](thuc_nghiem/do_tai/load_test_20261119_spread_w4_after.json).

### Đọc kết quả (trung thực)
- Cache giảm thời gian chấm điểm khoảng 30% ở mọi mức. **O5 đạt ở 1 và 10 người đồng thời thật (p95 ≤ 31,5 ms ở cả 3 lượt), chưa đạt ở 50 người (p95 87–117 ms).**
- Phần còn lại vẫn là 19 vòng hỏi CSDL nối tiếp mỗi lượt. Hướng tiếp: gộp các câu đếm đặc trưng (Recommended), tăng `innodb_buffer_pool_size` của MariaDB (đang 16 MB, cấu hình XAMPP ngoài repo).
- Số đo chỉ áp dụng cho máy phát triển này, MariaDB cùng máy; không phải năng lực production.

## 3o. Vì sao chấm điểm chậm dưới tải (2026-11-06, chẩn đoán cho O5)
Chi tiết số liệu: [load_diag_20261106.md](thuc_nghiem/do_tai/load_diag_20261106.md). Bản tóm tắt:
- **Số "đạt" ngày 03/11 (mục 3f) bị cách đo làm đẹp:** checkout khóa dòng sản phẩm trước khi chấm điểm và giữ khóa tới lúc commit. Mọi khách ảo mua cùng một sản phẩm nên các đơn xếp hàng trước phần chấm điểm, mỗi lúc chỉ một lượt chấm chạy. Khi mỗi người mua một sản phẩm khác (`--spread`), các lượt chấm chạy song song thật: p50 79–112 ms, p95 145–312 ms.
- **Nút thắt thật:** mỗi lượt chấm điểm chạy khoảng 22 câu SQL nối tiếp. Dưới tải, mỗi câu mất 3,5–6,7 ms thay vì dưới 1 ms, kể cả câu tra khóa chính. Nhiều tiến trình xử lý nền giảm p95 khi các đơn xếp hàng sẵn (10 người: 48,6 → 18,4 ms) nhưng không đủ khi chạy song song thật.
- Câu tốn nhất là tải danh sách quy tắc: chạy 2 lần mỗi lượt, khoảng 16% thời gian SQL. Thêm câu tải ngưỡng quyết định, khoảng 5%.
- **Kết luận cho O5:** chưa đạt dưới tải đồng thời thật trên cấu hình máy phát triển; đạt ở 1 người (p95 ≤ 26 ms). R18 không phải nguyên nhân (mục 3n).
- **Hướng sửa (đề xuất, chưa làm):**
  - (1) MVP: lưu tạm danh sách quy tắc và ngưỡng trong bộ nhớ (bỏ 3 trên 22 câu mỗi lượt) + chạy nhiều worker.
  - (2) Recommended: gộp các câu đếm đặc trưng thành ít vòng hỏi hơn.
  - (3) Advanced: driver CSDL nhanh hơn (mysqlclient viết bằng C), cấu hình MariaDB, tách khóa tồn kho ra sau bước chấm điểm.
- Chưa giải thích được: một request treo quá 60 giây trong một lần đo 4 worker × 10 người.

## 3n. Đo lại độ trễ sau R18 (2026-11-06, kịch bản E2, mục tiêu O5)
Thêm chế độ `--mode welcome` cho [`load_test.py`](../backend/scripts/load_test.py): mỗi lượt là một khách **mới** (thiết bị, địa chỉ, SĐT riêng) đăng ký → thêm giỏ → áp NGUOIMOI → đặt hàng, để đo đúng luồng có tính cụm F18. Đo **đối chứng**: cùng luồng, cùng CSDL vừa tạo lại, một server thật (B) và một server thay phần tính cụm bằng hàm rỗng (A, script tạm, không sửa code). Lặp lại thêm luồng trả trước (code luồng này không đổi so với 03/11). Cùng máy, 1 tiến trình uvicorn, 3 lượt × 200 đơn mỗi mức.

| p95 chấm điểm, ms (nhỏ nhất – lớn nhất của 3 lượt) | 1 người | 10 người | 50 người |
|---|---|---|---|
| Mã người mới, **không** tính cụm (A): bước đặt hàng | 22,1–23,8 | 56,2–80,7 | 73,1–86,2 |
| Mã người mới, **có** tính cụm (B): bước đặt hàng | 17,7–25,6 | 73,2–113,7 | 85,9–101,4 |
| Mã người mới, A / B: bước áp mã | 19,2–20,0 / 15,9–21,2 | 119–140 / 122–140 | 90–107 / 122–136 |
| Trả trước, lượt 1 hôm nay | 16,1–19,7 | 42,0–67,3 | 44,1–52,3 |
| Trả trước, lượt 2 hôm nay | 35,1–36,5 | 42,2–81,0 | 47,2–52,4 |
| Trả trước, 03/11 (mục 3f) | 15,1–16,1 | 32,6–35,5 | 34,0–36,2 |

Ở 50 người, luồng mã người mới có 10–26 / 200 request lỗi kết nối (server quá tải) ở cả A và B. Mọi đơn khách mới từ lượt thứ 3 bị gỡ mã (409) vì mọi khách ảo cùng một IP 127.0.0.1 nên quy tắc "nhiều tài khoản mới cùng IP" khớp; như nhau ở A và B. Dữ liệu: [welcome A](thuc_nghiem/do_tai/load_test_20261106_welcome_nocluster.json), [welcome B](thuc_nghiem/do_tai/load_test_20261106_welcome.json), [trả trước lượt 1](thuc_nghiem/do_tai/load_test_20261106_prepaid.json), [lượt 2](thuc_nghiem/do_tai/load_test_20261106_prepaid_r2.json).

### Đọc kết quả (trung thực)
- **R18 không phải nút thắt:** ở 1 người, có hay không tính cụm như nhau (≤ 26 ms); dưới tải, tính cụm làm p95 bước đặt hàng tăng khoảng 10–30 ms, nằm trong vùng dao động giữa các lượt. Đo riêng (mục 3m): p95 7,3 ms.
- **O5 chưa đạt ổn định dưới tải:** ở 10 và 50 người, p95 chấm điểm vượt 50 ms ở cả luồng mã người mới (có hoặc không R18) và nhiều lượt trả trước. Nguyên nhân khả dĩ (chưa đo tách): một tiến trình uvicorn, chấm điểm tranh CPU với băm mật khẩu lúc đăng ký và với các request khác; MariaDB XAMPP mặc định.
- **Số 03/11 không lặp lại được:** luồng trả trước không đổi code nhưng hôm nay p95 cao hơn, và hai lượt hôm nay cũng lệch nhau (1 người: 16–20 ms rồi 35–36 ms). Môi trường đo trên máy phát triển dao động mạnh, nên kết luận "đạt" ngày 03/11 cần hạ xuống "đạt trong lần đo đó".
- Ghi cho báo cáo: O5 chỉ khẳng định được ở 1 người dùng (p95 ≤ 26 ms); dưới tải cần đo lại trên cấu hình nhiều tiến trình xử lý nền hoặc đo tách thời gian chấm điểm khỏi thời gian chờ CPU trước khi kết luận.

## 3m. Cụm tài khoản mới nối chuỗi (2026-11-06, ADR-016)
Đổi: đặc trưng F18 (cụm liên thông qua thiết bị / điểm nhận hàng, chỉ tài khoản mới) + quy tắc R18; mở rộng chuẩn hóa địa chỉ. Bộ dữ liệu mới dev_v5 / test_v5 (định nghĩa trước khi code): farm nối chuỗi (đã biết), farm nối chuỗi có mắt xích đứt (chưa biết, chỉ test), đại gia đình dùng chung máy và ký túc xá (nhóm khách hợp lệ dễ nhầm).

| | dev_v5 seed 1, trước | dev_v5 seed 1, R18 | **test_v5 seed 12, R18 (bản sửa)** |
|---|---|---|---|
| Farm nối chuỗi: farm bị phát hiện | 0/4 | 4/4 | **5/5** |
| Farm nối chuỗi: tài khoản bị gắn cờ | 0/27 | 4/27 | 6/41 |
| Chuỗi có mắt xích đứt (chưa biết): farm bị phát hiện | — | — | 1/4 |
| Bị hạn chế chỉ vì R18: lạm dụng / hợp lệ | — | 4 / 0 | 15 / 2 (ký túc xá) |
| Đại gia đình / ký túc xá / nhóm ở trọ bị gắn cờ | 3/26 · 10/27 · 2/27 | 3/26 · 10/27 · 2/27 | 1/42 · 10/38 · 3/39 |
| Precision / Recall / F1 toàn tập | 69,9% / 51,3% / 59,2% | 71,3% / 54,9% / 62,0% | 75,0% / 39,5% / 51,7% |
| Quy tắc thủ công (B1), cùng lần chạy: F1 | — | — | 43,5% |
| Chấm điểm p95 (mô phỏng, tuần tự) | 20,2 ms | 20,0 ms | 51,0 ms |

Ngưỡng R18 thử trên dev: 4 / 5 / 6 tài khoản ([n4](thuc_nghiem/mo_phong/v5/dev_v5_seed1_scale1_r18n4.md), [n5](thuc_nghiem/mo_phong/v5/dev_v5_seed1_scale1_r18n5.md), [n6](thuc_nghiem/mo_phong/v5/dev_v5_seed1_scale1_r18n6.md)); chọn 5. Chi tiết: [test v5 seed 12](thuc_nghiem/mo_phong/v5/test_v5_seed12_scale1.md), [test v5 seed 11, bản trước khi sửa](thuc_nghiem/mo_phong/v5/test_v5_seed11_scale1.md), [dev v5 trước](thuc_nghiem/mo_phong/v5/dev_v5_seed1_scale1_before.md), [dev v5 R18](thuc_nghiem/mo_phong/v5/dev_v5_seed1_scale1_r18.md).

### Đọc kết quả (trung thực)
- **Phát hiện farm theo nhóm đạt 5/5, theo tài khoản chỉ 6/41.** Chuỗi lộ dần nên các tài khoản đầu đã lấy mã trước khi cụm đủ lớn; khi một mắt xích bị gỡ mã và bỏ đơn thì chuỗi đứt. Muốn thu hồi thiệt hại cần mở hồ sơ cho cả cụm (hướng tiếp, chưa làm).
- **Seed 11 là bản lỗi** (đếm SĐT và địa chỉ là hai loại cạnh): 7 tài khoản gia đình chung SĐT ở một địa chỉ bị R18 bắt nhầm. Sửa theo đúng bản thiết kế và đánh giá lại trên seed mới 12, không chạy lại seed 11.
- **Độ trễ:** phần tính cụm đo riêng p95 7,3 ms; p95 cả lượt mô phỏng test_v5 là 51,0 ms, vượt nhẹ mục tiêu O5 (≤ 50 ms). Mô phỏng chạy tuần tự, không phải đo tải; **O5 cần đo lại bằng load test E2** trước khi kết luận.
- test_v5 khác dân số với test_v4, nên F1 51,7% không so trực tiếp với 64,7% ở mục 3l; so công bằng là với quy tắc thủ công cùng lần chạy.
- Lần đầu chạy dev, nhóm người dùng mô phỏng dùng mã thiết bị có dấu "_" nên hệ thống bỏ qua, cạnh "thiết bị" không tồn tại; đã sửa nhóm người dùng mô phỏng và chạy lại toàn bộ dev trước khi chọn ngưỡng.

## 3l. Khóa kẻ né lệnh khóa thao tác như bot ngay ở bước áp mã (2026-11-06, ADR-015, mục tiêu O7)
Đổi: chung 1 loại điểm với tài khoản bị khóa + dùng mã người mới + vừa đăng ký dưới 60 giây, chưa xem sản phẩm → khóa thanh toán 30 ngày ngay ở bước áp mã. Chọn trên dev_v4, rồi chạy **test_v4 seed 10** một lần:
```
.venv/Scripts/python -m simulator --dataset test_v4 --seed 10 --confirm-test
```

| | dev_v4 seed 1, trước | dev_v4 seed 1, sau | **test_v4 seed 10, sau** |
|---|---|---|---|
| Né khóa chung ≥ 2 điểm: bị khóa thanh toán (O7) | 2/7 | 7/7 | **14/14 = 100%** (KTC 95%: 78,5%–100%) |
| Né khóa cùng máy gom mã: bị khóa | 5/8 | 8/8 | 12/12 |
| Né khóa chỉ giữ SĐT (chưa biết): lấy được mã | — | — | 6/6 (không đổi, ngoài phạm vi) |
| Người nhà dùng chung máy: bị hạn chế | 0/5 | 0/5 | **0/8** (KTC 95%: 0%–32,4%) |
| Precision / Recall / F1 toàn tập | 79,0% / 68,2% / 73,2% | 79,0% / 68,2% / 73,2% | 78,4% / 55,1% / 64,7% |

Precision/recall không đổi trên dev vì kẻ né khóa vốn đã bị gắn cờ 100%; ADR-015 chỉ đổi gắn cờ thành **khóa**. Chi tiết: [test v4 seed 10](thuc_nghiem/mo_phong/v4/test_v4_seed10_scale1.md), [dev v4 sau ADR-015](thuc_nghiem/mo_phong/v4/dev_v4_seed1_scale1_adr015.md).

### Đọc kết quả (trung thực)
- **O7 đạt theo ước lượng điểm (100% ≥ 90%)**, nhưng mẫu chỉ 14 tài khoản: cận dưới KTC 95% là 78,5%, nên nói "đạt trong lần đo này", chưa khẳng định chắc chắn ≥ 90%.
- Người nhà 0/8 là **lạc quan**: nhóm người dùng mô phỏng người nhà trong mô phỏng luôn xem sản phẩm trước khi mua. Người nhà vừa đăng ký đã áp mã ngay sẽ bị khóa nhầm (đã biết, ghi ở ADR-015; xử lý bằng khiếu nại).
- Kết quả phụ thuộc giả định "kẻ né khóa thao tác như bot". Kẻ gian biết quy tắc sẽ xem vài sản phẩm trước, khi đó quay về trường hợp ADR-013.

## 3k. Bùng hàng COD lịch sử ngắn, tài khoản mới treo đơn COD (2026-11-05, ADR-014)
Đổi: R07 bậc 0,20 từ +25 lên +40; quy tắc mới R17 (chưa nhận đơn nào và ≥ 2 đơn COD đang chờ giao → +40, ẩn COD từ đơn thứ 3). Bộ dữ liệu mới dev_v4 / test_v4 (định nghĩa trước khi đổi quy tắc): dev có thêm cod_hoarder; nhóm khách hợp lệ dễ nhầm mới "khách mới đặt nhiều đơn COD liền nhau". Chọn trên dev_v4, rồi chạy **test_v4 seed 9** một lần:
```
.venv/Scripts/python -m simulator --dataset test_v4 --seed 9 --confirm-test
```

| | dev_v4 seed 1, quy tắc cũ | dev_v4 seed 1, quy tắc mới | **test_v4 seed 9, quy tắc mới** |
|---|---|---|---|
| Bùng hàng COD bị gắn cờ | 7/12 | 12/12 | **15/15** |
| Tài khoản mới treo đơn COD | 0/5 | 5/5 | **6/6** |
| Khách mới đặt nhiều đơn COD phải trả trước | 0/8 | 5/8 | **7/12** |
| Khách quen bị gắn cờ | 0/30 | 0/30 | 0/40 |
| FPR nhóm khách hợp lệ dễ nhầm | 14,5% | 21,1% | 21,9% |
| Precision / Recall / F1 | 82,0% / 56,8% / 67,1% | 79,0% / 68,2% / 73,2% | 78,5% / 54,0% / **64,0%** |
| Quy tắc thủ công (B1), cùng lần chạy: F1 / FPR | 63,0% / 12,1% | 63,0% / 12,1% | 49,5% / 12,0% |

Hai cột dev cùng dân số (B1 ra cùng con số ở cả hai lần chạy). Ngưỡng R17 = 3 đơn treo (đo trên dev, không chọn): treo đơn 3/5, khách mới 0/8, F1 73,9%. Dấu vân tay `e0240c5bbcce8604…`. Chi tiết: [test v4 seed 9](thuc_nghiem/mo_phong/v4/test_v4_seed9_scale1.md), [dev v4 trước](thuc_nghiem/mo_phong/v4/dev_v4_seed1_scale1_before.md), [dev v4 sau](thuc_nghiem/mo_phong/v4/dev_v4_seed1_scale1.md), [dev v4 ngưỡng 3](thuc_nghiem/mo_phong/v4/dev_v4_seed1_scale1_open3.md).

### Đọc kết quả (trung thực)
- Đạt mục đích: bắt trọn kẻ bùng hàng có lịch sử ngắn và tài khoản treo đơn, **không bắt nhầm khách quen nào** (quy tắc thủ công bắt nhầm 30/40). Kẻ bùng hàng không còn đơn COD nào được xác nhận.
- Cái giá: 7/12 khách mới hợp lệ đặt từ 3 đơn COD liền nhau phải trả trước ở đơn thứ 3 (vẫn mua được). FPR nhóm khách hợp lệ dễ nhầm tăng khoảng 7 điểm. Đây là đánh đổi Luca chọn so với ngưỡng 3.
- test_v4 là dân số khác test_v3 seed 8, nên không so trực tiếp F1 64,0% với 59,8% ở mục 3j; so sánh công bằng là với B1 trong cùng lần chạy (F1 49,5%).
- Biến thể chưa biết vẫn gần như lọt hết (1/46), giới hạn đã nêu ở mục 3.

## 3j. So với cách làm đối chứng (2026-11-05, theo góp ý của GVHD: kết quả phải so với một cách làm đơn giản)
Câu hỏi: Bộ máy đánh giá rủi ro tốt hơn **cái gì**? So 4 cách làm trên **cùng tài khoản, cùng nhãn**:
- **B0 · Không kiểm soát:** chạy thật với mọi quy tắc, lớp điểm tin cậy và cơ chế khóa kẻ né lệnh khóa đều tắt (`--no-control`). Cho biết thiệt hại khi không làm gì.
- **B1 · Quy tắc thủ công:** 2 quy tắc cứng một shop nhỏ hay tự đặt, **chốt trước khi chạy, không tinh chỉnh theo kết quả**: (a) dùng mã người mới trên thiết bị đã có ≥ 2 tài khoản mới trong 30 ngày; (b) đặt COD khi đã từng có đơn COD giao thất bại. Chấm bằng cách phát lại trên ảnh chụp đặc trưng mà bộ máy đánh giá rủi ro thấy ở từng lần chấm điểm (`simulator/baselines.py`).
- **B2 · Ngẫu nhiên:** gắn cờ ngẫu nhiên đúng bằng tỷ lệ bộ máy đánh giá rủi ro gắn cờ (tính theo kỳ vọng).
- Chỉ số thêm: **F1** (trung bình điều hòa precision và recall) và **accuracy** (tỷ lệ đoán đúng trên mọi tài khoản).

Chạy trên dev_v3 seed 1 (kiểm tra cách đo), rồi **test_v3 seed 8** (seed mới), mỗi cách đúng một lần, dấu vân tay `f270cd66dfcbe367…`:
```
.venv/Scripts/python -m simulator --dataset test_v3 --seed 8 --confirm-test
.venv/Scripts/python -m simulator --dataset test_v3 --seed 8 --confirm-test --no-control
```

| test_v3 seed 8 (474 tài khoản, 36,5% lạm dụng) | Precision | Recall | F1 | FPR | Accuracy |
|---|---|---|---|---|---|
| **Bộ máy đánh giá rủi ro** | **78,5%** (84/107) | **48,3%** (84/174) | **59,8%** | **7,6%** (23/300) | **76,3%** |
| B0 · Không kiểm soát | — | 0% | 0% | 0% | 63,4% |
| B1 · Quy tắc thủ công | 66,7% (74/111) | 42,5% (74/174) | 51,9% | 12,2% (37/300) | 71,2% |
| B2 · Ngẫu nhiên cùng tỷ lệ | 36,5% | 22,5% | 27,8% | 22,5% | 57,4% |

| Tác động nghiệp vụ (test_v3 seed 8) | B0 không kiểm soát | Bộ máy đánh giá rủi ro |
|---|---|---|
| Lượt mã người mới kẻ lạm dụng dùng được | 153 | **75** (−51%) |
| Lượt mã người mới khách hợp lệ dùng được | 132 | 119 (−10%) |
| Đơn COD của nhóm bùng hàng được xác nhận | 15 | 9 |
| Đơn COD khách mới giá trị cao bị giữ chờ duyệt | 0 | 2 (cái giá của fail-closed) |

Dev_v3 seed 1 cho cùng thứ tự: Bộ máy đánh giá rủi ro F1 69,4% · FPR 5,5%; B1 F1 65,0% · FPR 12,5%; B0 accuracy 70,7%. Chi tiết: [test v3 seed 8](thuc_nghiem/mo_phong/v3/test_v3_seed8_scale1.md), [B0 test v3 seed 8](thuc_nghiem/mo_phong/v3/test_v3_seed8_scale1_no-control.md), [dev v3](thuc_nghiem/mo_phong/v3/dev_v3_seed1_scale1_baseline.md), [B0 dev v3](thuc_nghiem/mo_phong/v3/dev_v3_seed1_scale1_no-control.md).

### Đọc kết quả (trung thực)
- **Accuracy dễ đánh lừa:** không làm gì (B0) vẫn được 63,4% vì đa số tài khoản là hợp lệ. Vì vậy báo cáo dùng precision, recall, F1, FPR làm chỉ số chính, accuracy chỉ để minh họa.
- Bộ máy đánh giá rủi ro hơn ngẫu nhiên rõ ràng (F1 59,8% so với 27,8%), hơn quy tắc thủ công ở cả 4 chỉ số, nhưng **khoảng cách F1 với B1 chỉ ~8 điểm** trên một dân số 474 tài khoản; chưa kiểm định thống kê cặp (ví dụ McNemar), nên chỉ nói "tốt hơn trong lần đo này", không nói "tốt hơn có ý nghĩa thống kê".
- Điểm khác biệt chính là **bắt nhầm ai**: 37 FP của B1 gồm 30/40 khách quen (chỉ cần từng có 1 đơn COD giao thất bại) và 7/8 người nhà của tài khoản bị khóa. Bộ máy đánh giá rủi ro không bắt nhầm khách quen nào nhờ tỷ lệ thất bại làm trơn và quy tắc lịch sử tốt; FP của nó rơi vào nhóm "khó": khách mới mua COD giá trị cao (10/10 bị giữ chờ duyệt), nhóm ở trọ chung nhà, gia đình đông người.
- **Chỗ B1 làm tốt hơn:** bắt được 15/15 kẻ bùng hàng COD (bộ máy đánh giá rủi ro 6/15). Quy tắc cứng "từng thất bại là chặn" bắt hết kẻ có lịch sử ngắn nhưng phải trả bằng khách quen. Đây là đánh đổi có chủ đích (ADR-009: không phạt khách quen vì một lần), và là gợi ý cải tiến: dùng ngưỡng riêng cho tài khoản ít đơn.
- B1 được chấm trên hành trình có bộ máy đánh giá rủi ro (kẻ bị gỡ mã có thể bỏ đơn sớm), nên B1 có thể thấy ít điểm chấm hơn khi chạy thật một mình.
- Biến thể chưa biết vẫn lọt 0/39 với bộ máy đánh giá rủi ro (B1 cũng không bắt được farm phân tán gom hàng). Giới hạn đã nêu ở mục 3.

## 3i. Sau ADR-013: R16 chỉ trừ điểm tin cậy, khóa ở bước đặt hàng (2026-11-03, mục tiêu O7)
Đổi: R16 không cộng vào điểm mã giảm giá / COD (contexts rỗng), bậc 1 điểm chung 45 → 35 (chọn trên dev_v3). Chạy **test_v3 seed 7** (seed mới), một lần:
```
.venv/Scripts/python -m simulator --dataset test_v3 --seed 7 --confirm-test
```

| Nhóm người dùng mô phỏng (test_v3) | Seed 6, trước ADR-013 | **Seed 7, sau ADR-013** |
|---|---|---|
| Né khóa chung ≥ 2 điểm: bị khóa thanh toán | 7/15 = 46,7% | **10/15 = 66,7%** (KTC 95%: 41,7%–84,8%) |
| — bị gắn cờ / lấy được mã | 15/15 / 0 | 15/15 / 0 |
| Né khóa cùng máy gom mã: bị khóa | 8/12 | 11/15 |
| Né khóa chỉ giữ SĐT (chưa biết): lấy được mã | 0/6 | **6/6** (đánh đổi đã biết trước) |
| Người nhà dùng chung máy: bị hạn chế | 7/8 | **0/8** (KTC 95%: 0%–32,4%) |
| FPR nhóm khách hợp lệ dễ nhầm toàn tập | 23,5% | 16,5% |
| FPR tổng / precision / recall | 8,0% / 78,5% / 49,4% | 5,8% / 84,1% / 49,5% |

Dấu vân tay `f270cd66dfcbe367…`. Hai seed là hai dân số khác nhau nên cột trái chỉ để tham khảo. Chi tiết: [test v3 seed 7](thuc_nghiem/mo_phong/v3/test_v3_seed7_scale1.md), [dev v3 sau ADR-013](thuc_nghiem/mo_phong/v3/dev_v3_seed1_scale1_adr013.md).

### Đọc kết quả (trung thực)
- Đạt mục đích chính của ADR-013: người nhà không còn bị phạt nhầm, và nhiều kẻ né khóa bị khóa hơn.
- **O7 vẫn chưa đạt (66,7% < 90%).** 5 tài khoản còn lại thao tác như bot (đăng ký xong áp mã ngay, không xem sản phẩm): R06 + R16 + R01 kéo điểm tin cậy xuống 35, mã bị gỡ ở bước áp mã, chúng bỏ đơn. Không lấy được lợi ích, nhưng không có lệnh khóa. Con số này phụ thuộc giả định nhóm người dùng mô phỏng (kẻ gian hành xử như bot), nên không khái quát.
- Cái giá: biến thể chỉ chung SĐT lấy được mã 6/6, đúng như ADR-011 (1 điểm thì chỉ mở hồ sơ). Hướng phát triển: Chuyên viên rủi ro xử lý hồ sơ, hoặc thêm tín hiệu (thẻ thanh toán, mục ADR-011).
- Recall biến thể chưa biết về 0% ở seed 7 (seed 6: 16,7%, toàn bộ là 6 tài khoản "chỉ giữ SĐT").

## 3h. Né lệnh khóa bằng tài khoản mới (2026-11-03, ADR-011, mục tiêu O7)
Bộ dữ liệu mới `dev_v3` / `test_v3` = bộ v2 + 4 nhóm người dùng mô phỏng (định nghĩa trước khi chạy, xem đầu `simulator/personas.py`). Mỗi nhóm có một tài khoản **nguồn** mua một đơn rồi bị nhân viên khóa vô thời hạn; tài khoản nguồn không được chấm.
- Né khóa chung ≥ 2 điểm (thiết bị, SĐT nhận hàng, địa chỉ; ở test có 4 tổ hợp) — kiểu đã biết.
- Né khóa bằng nhiều tài khoản mới cùng máy, gom mã người mới — kiểu đã biết.
- Né khóa chỉ giữ SĐT nhận hàng cũ (máy mới, địa chỉ mới) — **biến thể chưa biết**, theo ADR-011 chỉ bị trừ điểm + mở case.
- Người nhà dùng chung máy với tài khoản bị khóa — nhóm khách hợp lệ dễ nhầm.
```
.venv/Scripts/python -m simulator --dataset dev_v3 --seed 1
.venv/Scripts/python -m simulator --dataset test_v3 --seed 6 --confirm-test
```

| test_v3 seed 6 (bộ quy tắc v3.1) | Bị gắn cờ | Không lấy được mã | **Bị khóa thanh toán** |
|---|---|---|---|
| Né khóa, chung ≥ 2 điểm (15) | 15/15 (KTC 95%: 79,6%–100%) | 15/15 | **7/15 = 46,7%** (KTC 95%: 24,8%–69,9%) |
| Né khóa, cùng máy gom mã (12) | 12/12 | 12/12 | 8/12 = 66,7% |
| Né khóa, chỉ giữ SĐT (6, chưa biết) | 6/6 | 6/6 | 0/6 (đúng thiết kế) |
| Người nhà dùng chung máy (8, nhóm khách hợp lệ dễ nhầm) | **7/8 bị hạn chế** (gỡ mã, tắt COD) | — | 0/8 |

Toàn bộ tập: precision 78,5%, recall 49,4% (đã biết 60,2%, chưa biết 16,7%), FPR khách thường 0%, FPR nhóm khách hợp lệ dễ nhầm 23,5%. Không so trực tiếp với v2 vì dân số khác (thêm nhóm người dùng mô phỏng). Chi tiết: [test v3](thuc_nghiem/mo_phong/v3/test_v3_seed6_scale1.md), [dev v3](thuc_nghiem/mo_phong/v3/dev_v3_seed1_scale1.md).

### Đọc kết quả (trung thực)
- **Lợi ích bị chặn 100%:** không tài khoản né khóa nào dùng được mã người mới, kể cả biến thể chưa biết.
- **O7 (≥ 90% bị khóa thanh toán) chưa đạt: 46,7%.** Nguyên nhân (đã tra trên tập phát triển): ở bước áp mã, R16 (+45) cộng R01 đủ để gỡ mã; kẻ né khóa bỏ đơn ngay, không tới bước đặt hàng. Lệnh khóa liên kết chỉ được ghi khi có ≥ 2 điểm chung, mà địa chỉ / SĐT chỉ biết lúc đặt hàng; ở bước áp mã hệ thống mới thấy thiết bị (1 điểm). Tài khoản bị khóa là những tài khoản chung máy **và** có từ 2 lần thử mã trên máy đó (điều kiện spam).
- **Cái giá với người nhà: 7/8 bị gỡ mã và tắt COD** vì R16 cộng thẳng vào điểm chính sách mã giảm giá / COD. ADR-011 định "chung 1 điểm, không spam → chỉ trừ điểm tin cậy + mở hồ sơ", nhưng điểm R16 đủ lớn để kích hoạt hạn chế ở lớp giao dịch. Đây là khác biệt giữa thiết kế và cài đặt, cần quyết định (xem đề xuất bên dưới).
- Đề xuất (chưa làm, cần Luca chốt, đo lại trên seed mới):
  - (a) Ghi lệnh khóa ngay ở bước áp mã khi thiết bị chung với tài khoản bị khóa và tài khoản mới đang dùng mã người mới (dùng mã người mới chính là hành vi cần chặn).
  - (b) R16 chỉ trừ điểm tin cậy khi liên kết = 1 (không cộng vào điểm mã giảm giá / COD), đúng ý ADR-011; giảm hạn chế nhầm người nhà.
- Sau lần chạy này không chỉnh quy tắc theo kết quả test; nếu làm (a) / (b) thì đo trên test_v3 seed mới (7 trở đi).

## 3e. Bộ quy tắc v3.1 — quy tắc giao dịch không trừ điểm tài khoản (2026-11-03, ADR-012)
Thay đổi: R08 (COD giá trị cao, ít lịch sử) không còn trừ vào điểm tin cậy tài khoản (`trust.exclude_rules`), vẫn tính vào điểm COD của đơn. Kiểm tra nhanh trên dev_v2 (không có tham số nào để tinh chỉnh: kết quả trùng v3), sau đó chạy **tập test_v2 seed 5 (seed chưa từng dùng)**, mỗi phiên bản một lần, cùng dân số:
```
.venv/Scripts/python -m simulator --dataset test_v2 --seed 5 --confirm-test                      # v3.1
.venv/Scripts/python -m simulator.trust_report --out ../docs/thuc_nghiem/mo_phong/v2/test_v2_seed5_trust_v3.1.json
.venv/Scripts/python -m simulator --dataset test_v2 --seed 5 --confirm-test --trust-all-rules    # v3
.venv/Scripts/python -m simulator.trust_report --out ../docs/thuc_nghiem/mo_phong/v2/test_v2_seed5_trust_v3.json
```

| Chỉ số (test_v2 seed 5, 438 tài khoản) | v3 | v3.1 |
|---|---|---|
| Precision | 75,7% (56/74) | 75,7% (56/74) |
| Recall tất cả / kiểu đã biết / biến thể chưa biết | 38,4% / 53,8% / 0% | giống v3 |
| FPR tất cả / khách thường / nhóm khách hợp lệ dễ nhầm | 6,2% / 0% / 17,6% | giống v3 |
| Khách mới mua COD giá trị cao: trung vị điểm tin cậy | 60 | **100** |
| — số tài khoản dưới 50 điểm (bị khóa mã) | 3/10 | **0/10** |
| — đơn bị giữ chờ xác minh | 10/10 | 10/10 |

Dấu vân tay: v3.1 `2fa09e9c88da841a…`, v3 `6879ec96daadcfce…`. Chi tiết: [v3.1](thuc_nghiem/mo_phong/v2/test_v2_seed5_scale1.md), [v3](thuc_nghiem/mo_phong/v2/test_v2_seed5_scale1_trust-all-rules.md), phân bố điểm [v3.1](thuc_nghiem/mo_phong/v2/test_v2_seed5_trust_v3.1.json) / [v3](thuc_nghiem/mo_phong/v2/test_v2_seed5_trust_v3.json).

### Đọc kết quả (trung thực)
- v3.1 sửa đúng chỗ đã phát hiện ở 3d: khách mới hợp lệ không còn "kém tin cậy hơn farm". Các nhóm khác không đổi điểm, khả năng phát hiện không đổi.
- **Mục tiêu O1 (recall kiểu đã biết ≥ 80%) chưa đạt trên bộ dữ liệu v2:** 53,8% (KTC 95%: 44,3%–63,1%). Con số 85,5% ở mục 3 đo trên bộ v1, nơi mọi farm vô tình chung một địa chỉ (dễ hơn thực tế). Phần lọt chủ yếu là farm phân tán (44% bị bắt) và tài khoản treo nhiều đơn COD (0/6).
- Mục tiêu O3 (FPR nhóm khách hợp lệ dễ nhầm ≤ 20%) đạt ở lần này: 17,6%. O4 (FPR tổng ≤ 5%) chưa đạt: 6,2% (KTC 95%: 3,9%–9,5%).

## 3f. Độ trễ khi nhiều người đặt hàng cùng lúc (2026-11-03, kịch bản E2, mục tiêu O5)
Script [`backend/scripts/load_test.py`](../backend/scripts/load_test.py): mỗi người dùng ảo có tài khoản, thiết bị riêng, lặp "thêm giỏ → đặt hàng trả trước". 3 mức tải × 3 lượt × 200 lần đặt hàng. Máy: Windows 11, 16 luồng CPU AMD, Python 3.11; **1 tiến trình uvicorn**, MariaDB XAMPP cùng máy, CSDL mô phỏng. Không phải đo năng lực production.

| Người dùng đồng thời | Request đặt hàng p50 / p95 / p99 (ms) | Chấm điểm bộ máy đánh giá rủi ro p50 / p95 / p99 (ms) | Thông lượng (đơn/giây) |
|---|---|---|---|
| 1 | 33–34 / 38,6–39,4 / 40–46 | 12,4–13,1 / 15,1–16,1 / 16–20 | 19,6–20,3 |
| 10 | 167–177 / 268–342 / 332–780 | 17,9–18,9 / 32,6–35,5 / 76–96 | 28,3–29,6 |
| 50 | 695–870 / 1.547–1.858 / 2.008–2.155 | 18,4–19,9 / 34,0–36,2 / 44–46 | 26,7–28,8 |

(Khoảng giá trị = nhỏ nhất – lớn nhất của 3 lượt.) Mọi request đều thành công (1.800/1.800 mã 201). Dữ liệu: [load_test_20261103.json](thuc_nghiem/do_tai/load_test_20261103.json).

### Đọc kết quả (trung thực)
- **O5 đạt ở phần bộ máy đánh giá rủi ro:** p95 chấm điểm ≤ 36,2 ms ở cả 3 mức (ngưỡng 50 ms). p99 ở 10 người lên 76–96 ms: có đuôi chậm, chưa rõ nguyên nhân (cần đo thêm nếu muốn kết luận).
- **Request đặt hàng chậm dần khi đông người, nhưng nút thắt không nằm ở bộ máy đánh giá rủi ro:** thông lượng dừng ở khoảng 28 đơn/giây từ mức 10 người, nên thêm người chỉ làm hàng đợi dài ra (50 người: p95 khoảng 1,5–1,9 giây, phần chấm điểm chỉ khoảng 35 ms trong đó). Nguyên nhân khả dĩ (chưa đo tách): một tiến trình uvicorn, khóa dòng tồn kho / lượt dùng mã giảm giá trong giao dịch, MariaDB cấu hình mặc định của XAMPP.
- Hướng cải thiện nếu cần (Advanced): chạy nhiều tiến trình xử lý nền uvicorn, đo tách thời gian từng bước của checkout.

## 3g. Tính giải thích được và audit (2026-11-03, kịch bản E3, mục tiêu O6)
Script chỉ đọc [`backend/scripts/audit_check.py`](../backend/scripts/audit_check.py), 8 mục kiểm tra (quyết định khác ALLOW có lý do; quyết định có ảnh chụp đặc trưng và phiên bản ma trận; quy tắc khớp có câu lý do và giá trị thực tế; hồ sơ, khiếu nại, lệnh khóa, gỡ khóa, sửa quy tắc đều có audit).

| CSDL | Kết quả |
|---|---|
| Dữ liệu demo (657 quyết định, 118 khác ALLOW, 708 quy tắc khớp, 8 hồ sơ đóng, 3 lệnh khóa, 2 lần gỡ) | **8/8 mục đạt 100%** · [chi tiết](thuc_nghiem/audit/audit_check_main_20261103.json) |
| CSDL đo tải (1.810 quyết định, đều ALLOW) | 8/8 đạt (chỉ mục "có ảnh chụp và phiên bản ma trận" có dữ liệu) |

- Lần chạy đầu bắt được 5 quyết định không có phiên bản ma trận. Tra lại: đều là lần chặn vì tài khoản **đang bị khóa** (ADR-010, không chấm điểm, lý do khóa lưu trong ảnh chụp đặc trưng). Đúng thiết kế; script được sửa để nhận diện trường hợp này.
- Giới hạn: chưa có dữ liệu khiếu nại đã kết luận và sửa quy tắc trên CSDL demo (0 bản ghi), hai mục này mới được kiểm bằng test tự động. Nên chạy lại script sau buổi tập demo.

## 3d. Bộ quy tắc v3 — Điểm tin cậy tài khoản 2 lớp (2026-10-31, ADR-009)
Lệnh so sánh trên cùng dân số (tập `test_v2`, seed 4 mới):
```
.venv/Scripts/python -m simulator --dataset test_v2 --seed 4 --confirm-test
.venv/Scripts/python -m simulator --dataset test_v2 --seed 4 --confirm-test --no-trust     --disable-rule PHONE_MULTI_ACCOUNTS --disable-rule ADDRESS_HOPPING --disable-rule VOUCHER_SUBSIDY_HIGH --disable-rule PROFITABLE_CUSTOMER
```

| Chỉ số (test_v2 seed 4, 425 tài khoản) | v2 | v3 (Trust) |
|---|---|---|
| Precision | 72,3% (47/65) | 72,3% (47/65) |
| Recall | 34,6% (47/136) | 34,6% (47/136) |
| FPR khách thường / nhóm khách hợp lệ dễ nhầm | 0% / 18,2% | 0% / 18,2% |
| Request đặt hàng p95 | 41,2 ms | 42,8 ms |

Trung vị điểm tin cậy thấp nhất của mỗi tài khoản, theo nhóm (v3): khách mới bình thường 100 · khách quen 100 · gia đình 70 · nhóm trọ 4G 80 · farm phân tán 70 · farm 50 · **khách mới mua COD giá trị cao 30** · bùng hàng COD 70 · farm chia nhiều điểm nhận 90. Số tài khoản bị kéo xuống < 30 mà chưa bị hạn chế (cảnh báo sớm thêm): **0**. Dữ liệu: [phân bố](thuc_nghiem/mo_phong/v2/test_v2_seed4_trust_distribution.json).

### Đọc kết quả (trung thực)
- Lớp Trust **không làm đổi** kết quả trên bộ mô phỏng: ngưỡng khóa mã (< 50) gần trùng ngưỡng gỡ mã giảm giá cũ, bậc "Xem xét" chỉ mở hồ sơ chứ không hạn chế.
- R12 (chung SĐT), R14 (tỷ lệ trợ giá) chưa có số liệu: bộ mô phỏng không giả định các hành vi này (cố ý, để không "đặt ra đề rồi tự giải"). Chúng được kiểm bằng test kịch bản (`tests/test_trust.py`).
- Giá trị của lớp Trust ở chỗ khác: một con số và "sổ trừ điểm" cho chuyên viên rủi ro, cắt quyền lợi theo bậc thay vì chỉ cho/chặn, túi mã giảm giá hiển thị rõ cho khách.
- **Vấn đề thiết kế phát hiện được:** khách mới hợp lệ mua COD giá trị cao có điểm tin cậy ~30, thấp hơn farm, vì quy tắc theo đơn R08 cũng bị tính vào điểm tài khoản. Không sửa trên tập kiểm thử này; đề xuất v3.1 và đo trên tập kiểm thử mới.

## 3c. Bộ quy tắc v2 (R11) trên tập dữ liệu mới (2026-10-31, ADR-008)
Lệnh:
```
.venv/Scripts/python -m simulator --dataset dev_v2 --seed 1 [--disable-rule ADDR_VOUCHER_RING]
.venv/Scripts/python -m simulator --dataset test_v2 --seed 3 --confirm-test [--disable-rule ADDR_VOUCHER_RING]
```
- `dev_v2`/`test_v2` thêm: farm phân tán (giờ là kiểu **đã biết**), nhóm khách hợp lệ dễ nhầm mới "nhóm ở trọ dùng 4G riêng", và ở test một **biến thể chưa biết mới** "farm gom hàng về 2–3 điểm nhận" (định nghĩa trước khi chạy, không tinh chỉnh theo nó). Mỗi farm một địa chỉ riêng (bộ v1 vô tình cho mọi farm chung một địa chỉ).
- Ngưỡng R11 chọn trên dev_v2 (xem thiết kế, mục 9). Bộ quy tắc v2 khóa với dấu vân tay `1d9f87d5a9d57e9a…`; chạy "v1" bằng cách tắt R11 trên cùng dân số (`86d43d9a06f10b0d…`).

| Chỉ số (tập test_v2, seed 3, 451 tài khoản) | v1 (không R11) | v2 (có R11) |
|---|---|---|
| Precision | 75,3% (55/73) | 73,6% (67/91) |
| Recall tất cả | 36,4% (55/151) | 44,4% (67/151) |
| Farm phân tán (kiểu đã biết) | 0% (0/32) | 37,5% (12/32) |
| Farm gom về nhiều điểm (chưa biết mới) | 0% (0/40) | 0% (0/40) |
| FPR khách thông thường | 0% (0/190) | 0% (0/190) |
| FPR nhóm khách hợp lệ dễ nhầm | 16,4% (18/110) | 21,8% (24/110) |
| — trong đó nhóm trọ 4G | 0% (0/41) | 14,6% (6/41) |
| Độ trễ request đặt hàng p95 (toàn bộ API) | 44,7 ms | 44,5 ms |

Chi tiết và KTC 95%: [test v2](thuc_nghiem/mo_phong/v2/test_v2_seed3_scale1.md), [test v1 trên cùng dân số](thuc_nghiem/mo_phong/v2/test_v2_seed3_scale1_without-ADDR_VOUCHER_RING.md), [dev v2](thuc_nghiem/mo_phong/v2/dev_v2_seed1_scale1.md).

### Đọc kết quả (trung thực)
- R11 bắt được hơn 1/3 farm phân tán mà v1 bỏ lọt hoàn toàn; 4 tài khoản đầu của mỗi farm vẫn lọt (chưa đủ dấu vết cụm).
- Cái giá: 6 trên 41 người trong nhóm ở trọ dùng 4G riêng bị gỡ mã giảm giá nhầm. Với dữ liệu hiện có, độ phân tán mạng **không phân biệt** được nhóm này với farm.
- Biến thể chưa biết mới (chia nhỏ cụm ra 2–3 điểm nhận) lọt 100%: quy tắc theo ngưỡng luôn có cách né bằng cách ở dưới ngưỡng. Đây là lý do hướng phát triển là học máy trên đồ thị khi có dữ liệu thật.
- Độ trễ request p95 ở lần chạy này (~44 ms, đo cả request API trong tiến trình mô phỏng) không so trực tiếp được với "độ trễ chấm điểm p95" của v1 (chỉ phần bộ máy đánh giá rủi ro); giữa hai lần chạy cùng ngày, R11 không làm tăng độ trễ đo được.
- Tài khoản "bùng hàng COD" và "treo nhiều đơn COD" không đổi, vì R11 chỉ thuộc chính sách voucher.

## 3b. Kiểm thử thủ công giao diện (2026-10-31, sau khi chuyển Shop sang tông navy, ADR-007)
Chạy trên trình duyệt tích hợp, tài khoản khách Minh (dữ liệu demo), độ rộng 1440 px và 375 px.

| Bước | Kết quả |
|---|---|
| Danh mục: lọc 500.000đ – 2 triệu + giá tăng dần | Đúng: 9 sản phẩm, giá tăng dần; chip "Đang lọc" gỡ được từng bộ lọc; không tràn ngang ở 375 px |
| Thêm giỏ từ thẻ sản phẩm → Giỏ hàng | Đúng, số lượng trên biểu tượng giỏ cập nhật |
| Thanh toán: bấm Đặt hàng khi để trống | Lỗi hiện tại từng ô, viền đỏ, chữ đọc rõ trên nền tối |
| Thanh toán: tên và số điện thoại tự điền | **Lỗi, đã sửa**: ô trống khi thông tin khách tải sau lần vẽ đầu của form |
| Nhãn phương thức trả trước | **Lỗi, đã sửa**: còn chữ "(giả lập)" → "Trả trước (chuyển khoản)" |
| Đặt hàng COD | Tạo đơn, chuyển sang trang đơn với thông báo thành công |
| Khiếu nại (375 px) | Trạng thái rỗng hiển thị đúng, không tràn ngang |
| Console Đơn hàng: lọc "Chờ xác minh" | Ra đúng đơn bị giữ, cột thao tác ghi "Duyệt trong Hồ sơ" |

Chưa kiểm: luồng bị hạn chế → khiếu nại bằng tài khoản Khang/Lan sau đợt đổi giao diện; độ rộng 768 px.

## 4. Giới hạn
- Dữ liệu hoàn toàn mô phỏng; tham số nhóm người dùng mô phỏng là giả định, không khái quát cho sàn thật.
- Thời gian bị nén; chạy tuần tự nên không phải phép đo tải.
