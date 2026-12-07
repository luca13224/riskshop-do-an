# Kiến trúc hệ thống

> Cập nhật 2026-12-08. Quyết định gốc: ADR-003 (ứng dụng một khối chia mô-đun), ADR-004 (kho đặc trưng chỉ đọc), xem [QUYET_DINH.md](QUYET_DINH.md). Bộ quy tắc, đặc trưng và ma trận quyết định: [BO_LUAT_RUI_RO.md](BO_LUAT_RUI_RO.md). Thiết kế cơ sở dữ liệu: [ERD.md](ERD.md).

## 1. Tổng quan: ứng dụng một khối chia mô-đun

```
Trình duyệt ── Shop (React) ─────┐
           └── Risk Console ─────┤ HTTP /api (JSON)
                                  ▼
            Backend FastAPI (một tiến trình, 13 mô-đun)
            auth · catalog · cart · promotion · order · risk · cases
            appeals · reports · audit · events · lab · simulation
                                  │ SQL
                                  ▼
                              MariaDB  ◄── Worker (đọc bảng jobs: mở hồ sơ, chạy mô phỏng tấn công)
```

Một ứng dụng duy nhất, chia mô-đun theo nghiệp vụ; mỗi mô-đun có model, service, router riêng. Chọn vì một người làm, dễ chạy, dễ kiểm thử, giao dịch ACID trong một cơ sở dữ liệu (ADR-003). Bảng `jobs` cùng một tiến trình xử lý nền thay cho Celery và Redis: đủ cho quy mô đồ án, bớt hạ tầng phải vận hành.

## 2. Nguyên tắc

- Mô-đun gọi nhau qua hàm công khai trong `service.py`, không truy cập trực tiếp bảng của mô-đun khác.
- `risk` **không import** `cart`, `order`, `catalog`, `promotion`: bán hàng gọi vào bộ máy đánh giá, bộ máy không gọi ngược. Nó nhận một ngữ cảnh, trả về quyết định, hành động và lý do.
- **Quyết định đồng bộ** tại ba điểm kiểm soát: áp mã giảm giá, xem lựa chọn thanh toán, đặt hàng. **Việc nền** (mở hồ sơ rủi ro) do tiến trình xử lý nền xử lý, không đảo ngược quyết định đã trả cho khách.
- Quyết định lưu **bất biến**, kèm quy tắc đã khớp, giá trị đặc trưng và phiên bản quy tắc; sửa lại bằng cách tạo quyết định mới.
- Bộ mô phỏng gọi **đúng API** mà Shop dùng. Nhãn thật nằm ở bảng riêng mà bộ máy đánh giá không bao giờ đọc.

## 3. Một lần khách thao tác được xử lý thế nào

Ví dụ khách bấm "Đặt hàng" với mã người mới và COD:

1. **Tính đặc trưng.** Backend tính các con số về khách và đơn bằng SQL chỉ đọc (tuổi tài khoản, số tài khoản mới trên cùng thiết bị trong 30 ngày, số tài khoản cùng địa chỉ, tỷ lệ COD giao thất bại, số đơn COD đang treo…). Có 18 mã đặc trưng F01–F18.
2. **Chạy 18 quy tắc.** Mỗi quy tắc có điều kiện, số điểm và độ mạnh (mạnh, vừa, yếu). R09 và R15 là quy tắc tích cực, trừ điểm.
3. **Tính điểm theo từng chính sách.** Điểm mã giảm giá và điểm COD tính riêng, kẹp 0–100. Đồng thời tính **điểm tin cậy tài khoản** (100 trừ điểm các quy tắc đã khớp).
4. **Ra quyết định bằng ma trận ngưỡng** (hàm thuần `decide()`): mã giảm giá ≥ 50 thì gỡ mã, ≥ 80 thì mở hồ sơ; COD ≥ 40 thì ẩn COD, ≥ 70 và có ít nhất 1 quy tắc mạnh thì giữ đơn chờ duyệt, ≥ 90 và có ít nhất 2 quy tắc mạnh thì chặn đơn. Nhiều tín hiệu yếu cộng lại không bao giờ đủ để giữ hay chặn đơn.
5. **Lưu vết.** Ghi quy tắc đã khớp, giá trị thật của đặc trưng, phiên bản quy tắc, ảnh chụp đặc trưng.
6. **Việc nền.** Nếu cần mở hồ sơ, backend ghi một việc vào bảng `jobs` cùng giao dịch với quyết định; tiến trình xử lý nền đọc và mở hồ sơ. Khách không phải chờ.
7. **Con người xử lý.** Chuyên viên rủi ro mở hồ sơ trên Risk Console, xem bằng chứng và mạng liên kết tài khoản, rồi kết luận. Khách bị hạn chế có thể khiếu nại; quản lý rủi ro hoặc quản trị viên kết luận; chấp nhận thì tự miễn trừ hoặc gỡ khóa.

Ngoài ra có **khóa mua hàng**: tự khóa 24 giờ khi bị từ chối mà vẫn cố đặt lặp (ADR-010); khóa tài khoản mới dùng chung từ 2 điểm (thiết bị, SĐT, địa chỉ) với tài khoản đang bị khóa (ADR-011, 013, 015). Không khóa chỉ vì chung IP.

## 4. Công nghệ

| Thành phần | Công nghệ |
|---|---|
| Frontend | React 19, TypeScript, Vite, Tailwind CSS, shadcn/ui, TanStack Query |
| Backend | Python 3.11, FastAPI, SQLAlchemy 2, Alembic, Pydantic, pytest, ruff |
| Cơ sở dữ liệu | MariaDB (XAMPP, `D:\xampp`), chỉ nhận kết nối từ localhost |
| Việc nền | Bảng `jobs` + tiến trình xử lý nền Python |
| Giám sát trực tiếp | Gọi lại API theo chu kỳ (polling), chưa dùng SSE |
| Mô phỏng | Bộ mô phỏng Python gọi API thật; cơ sở dữ liệu riêng `riskshop_sim` |

## 5. Bản đồ mã nguồn

> Tên file code giữ tiếng Anh theo quy ước chung của FastAPI và React. Cập nhật mục này khi thêm, xóa hoặc chuyển file.

### 5.1. Tổng thể
| Thư mục | Vai trò |
|---|---|
| `backend/` | Máy chủ API (FastAPI, Python 3.11) + bộ máy đánh giá rủi ro + tiến trình xử lý nền + bộ mô phỏng |
| `frontend/` | Giao diện React + TypeScript: cửa hàng (Shop) và Risk Console |
| `docs/` | Tài liệu dự án và kết quả thực nghiệm (bản đồ ở README.md) |
| `.claude/skills/` | Hướng dẫn quy trình cho Claude trong dự án (ADR, tổng kết phiên, chuẩn module...) |
| `scripts/` | Script vận hành bấm đúp: `start` (bật), `stop` (tắt), `check` (kiểm tra), `prepare_demo` (dữ liệu demo); `.bat` gọi `.ps1` cùng tên, hàm dùng chung ở `common.ps1`. Xem [SO_TAY_VAN_HANH.md](SO_TAY_VAN_HANH.md) |

### 5.2. Backend: `backend/app/`
Mỗi module nghiệp vụ trong `app/modules/<tên>/` theo cùng một khuôn:

| File | Vai trò |
|---|---|
| `models.py` | Bảng CSDL (SQLAlchemy) |
| `schemas.py` | Dữ liệu vào / ra của API (Pydantic), kiểm tra đầu vào |
| `service.py` | Nghiệp vụ chính; router chỉ gọi vào đây |
| `router.py` | Đường dẫn API (endpoint), phân quyền bằng `require_roles` |

#### 5.2.1. Phần dùng chung `app/core/`
| File | Vai trò |
|---|---|
| `config.py` | Đọc cấu hình từ `.env` (CSDL, khóa bí mật, mật khẩu demo) |
| `db.py` | Kết nối CSDL, phiên làm việc cho mỗi request |
| `errors.py` | Định dạng lỗi chung `{error: {code, message, request_id}}` |
| `jobs.py` | Hàng đợi việc nền trong CSDL (ví dụ mở hồ sơ), tiến trình xử lý nền lấy việc ra chạy |
| `privacy.py` | Che email, SĐT trước khi trả về Console |
| `search.py` | Tìm kiếm an toàn với `LIKE` (thoát ký tự đặc biệt) |
| `time.py` | Giờ UTC thống nhất cho toàn hệ thống |
| `health.py` | API kiểm tra hệ thống sống / CSDL kết nối được |
| `../main.py` | Tạo ứng dụng FastAPI, gắn các router |
| `../models.py` | Gom mọi bảng để Alembic tạo migration |

#### 5.2.2. Các module nghiệp vụ `app/modules/`
| Module | Vai trò |
|---|---|
| `auth/` | Đăng ký, đăng nhập, phiên, vai trò; ghi thiết bị / IP của khách (`security.py`: băm mật khẩu Argon2; `deps.py`: kiểm tra đăng nhập và quyền; `cli.py`: tạo tài khoản nhân viên) |
| `catalog/` | Sản phẩm, danh mục, tồn kho (`seed.py`: dữ liệu sản phẩm mẫu; `seo.py`: sitemap, robots.txt) |
| `cart/` | Giỏ hàng, áp mã giảm giá (gọi bộ máy đánh giá rủi ro ở bước áp mã) |
| `promotion/` | Mã giảm giá, túi mã giảm giá, điều kiện nghiệp vụ của mã (`seed.py`: NGUOIMOI, GIAM10) |
| `order/` | Đặt hàng, địa chỉ, chuẩn hóa địa chỉ, cập nhật trạng thái giao hàng (gọi bộ máy đánh giá rủi ro ở bước đặt hàng) |
| `events/` | Ghi sự kiện hành vi (xem sản phẩm, thử mã, đăng ký) làm dữ liệu cho đặc trưng |
| `risk/` | **Bộ máy đánh giá rủi ro** (xem 2.3) |
| `cases/` | Hồ sơ cho chuyên viên rủi ro: mở, nhận xử lý, kết luận |
| `appeals/` | Khiếu nại của khách, duyệt khiếu nại, miễn trừ |
| `reports/` | Số liệu Tổng quan và Báo cáo của Console |
| `audit/` | Nhật ký thao tác của nhân viên (ai làm gì, lúc nào, trước / sau) |
| `lab/` | Mô phỏng tấn công (`scenarios.py`: kịch bản tấn công mẫu) và demo reset (`reset.py`) |
| `simulation/` | Bảng lưu lần chạy mô phỏng và nhãn thật (bộ máy đánh giá rủi ro không bao giờ đọc) |

#### 5.2.3. Bộ máy đánh giá rủi ro `app/modules/risk/`
| File | Vai trò |
|---|---|
| `service.py` | Luồng chấm điểm: tính đặc trưng → chạy quy tắc → điểm tin cậy → ma trận quyết định → khóa kẻ né lệnh khóa; ghi quyết định; bộ nhớ đệm quy tắc (ADR-017) |
| `features.py` | Tính đặc trưng F01–F18 bằng SQL chỉ đọc (gồm cụm liên kết F18) |
| `rules.py` | Các LOẠI quy tắc (ngưỡng đếm, ngưỡng tỷ lệ, kết hợp) và cách ghép câu giải thích |
| `seed.py` | Bộ quy tắc R01–R18 và ngưỡng quyết định; tạo phiên bản mới khi nội dung đổi |
| `rules_admin.py` | Sửa quy tắc trên Console: chỉ đổi con số, tạo phiên bản mới, ghi audit |
| `backtest.py` | Chạy thử tham số quy tắc trên quyết định cũ (FR-43) |
| `restrictions_admin.py` | Danh sách mọi lệnh khóa quyền mua hàng cho trang "Tài khoản bị khóa" (FR-44) |
| `graph.py` | Đồ thị liên kết tài khoản – thiết bị – IP – địa chỉ cho Console |
| `models.py` / `schemas.py` / `router.py` | Bảng quy tắc, quyết định, khóa tài khoản; API Console |

#### 5.2.4. Ngoài `app/`
| Thư mục / file | Vai trò |
|---|---|
| `migrations/` | Lịch sử thay đổi cấu trúc CSDL (Alembic) |
| `worker/main.py` | Tiến trình nền chạy việc trong hàng đợi |
| `tests/` | Test tự động (pytest), chạy trên CSDL test riêng |
| `simulator/` | Bộ mô phỏng: `personas.py` (nhóm khách giả lập, bộ dữ liệu dev / test v1–v5), `runner.py` (chạy qua API thật, chấm kết quả), `baselines.py` (so với cách làm đơn giản), `report.py` (viết báo cáo), `trust_report.py` (phân bố điểm tin cậy), `history.py` (tạo lịch sử 14 ngày cho CSDL demo), `sweep.py` (phát lại quyết định với ngưỡng dời Δ, đường PR, chỉ trên dev), `sweep_report.py` (gộp nhiều seed, chọn điểm hoạt động, vẽ SVG), `ablation.py` (8 cấu hình bộ quy tắc cộng dồn trên cùng seed, bảng ablation) |
| `scripts/load_test.py` | Đo độ trễ khi nhiều người đặt hàng cùng lúc (O5) |
| `scripts/audit_check.py` | Kiểm tra tính giải thích được và audit của quyết định (O6) |
| `scripts/demo_attack.py` | Gửi tấn công mẫu cho buổi demo (cảnh 5c, 5e) |
| `scripts/demo_status.py` | Tình trạng dữ liệu demo (còn mới không, đủ tài khoản không), dùng cho `scripts/check.ps1` |
| `scripts/check_links.py` | Tìm link hỏng trong tài liệu sau khi đổi tên / chuyển chỗ file |
| `ruff.toml` | Cấu hình ruff: tìm import / biến thừa, tên chưa định nghĩa (`.venv/Scripts/python -m ruff check .`) |

### 5.3. Frontend: `frontend/src/`
| Thư mục / file | Vai trò |
|---|---|
| `main.tsx`, `App.tsx` | Khởi động ứng dụng, bản đồ đường dẫn của Shop và Console |
| `index.css` | Màu sắc, kiểu chữ dùng chung (Tailwind) |
| `lib/api/` | Gọi API theo từng module backend (`client.ts`: hàm gọi chung và định dạng lỗi) |
| `lib/` | Tiện ích: `device.ts` (mã thiết bị gửi kèm request), `format.ts` (tiền, ngày giờ), `seo.tsx`, `utils.ts` |
| `components/` | Thành phần dùng chung cả hai phía; `components/ui/` là thành phần shadcn/ui |
| `shop/` | Cửa hàng: `ShopLayout.tsx` (khung trang), `pages/` (trang chủ, danh mục, sản phẩm, giỏ, thanh toán, đơn hàng, khiếu nại, đăng nhập, đăng ký), `components/` (thẻ sản phẩm, header, footer, xem nhanh...) |
| `console/` | Risk Console: `ConsoleLayout.tsx` (menu theo vai trò), `RequireStaff.tsx` / `RequireRole.tsx` (chặn theo vai trò), `pages/` (Tổng quan, Giám sát trực tiếp, Báo cáo, Hồ sơ, Khiếu nại, Tài khoản bị khóa, Đơn hàng, Quy tắc, Mô phỏng tấn công, Nhật ký hoạt động), `components/` (biểu đồ, đồ thị liên kết, chạy thử quy tắc...) |
| `../public/` | Ảnh sản phẩm, danh mục (tên file theo mã SKU) |

### 5.4. Luồng chính, đi theo file
- **Áp mã giảm giá:** `cart/router.py` → `cart/service.py` → `promotion/service.py` (điều kiện nghiệp vụ) → `risk/service.py` (`evaluate`) → `risk/features.py` + `risk/rules.py`.
- **Đặt hàng:** `order/router.py` → `order/service.py` (`checkout`: giữ tồn kho, lưu địa chỉ, chấm điểm, tạo đơn) → `risk/service.py` → `core/jobs.py` (mở hồ sơ) → `worker/main.py`.
- **Xử lý hồ sơ:** Console `console/pages/CaseDetailPage.tsx` → `lib/api/cases.ts` → `cases/router.py` → `cases/service.py` → `audit/service.py`.

## 6. Khả năng tích hợp: Bộ máy đánh giá rủi ro như một khối "cắm được" (2026-10-31)
> Mức trình bày (MVP): chưa tách thành dịch vụ riêng. Lộ trình tách ở mục 6.5. Bối cảnh: ADR-002 (phương án lai WooCommerce) đã dừng, ADR-003 giữ modular monolith.

### 6.1 Hai cổng vào, một cổng ra
- **Cổng vào A, yêu cầu chấm điểm:** bên bán gọi ở 3 thời điểm (`voucher_apply`, `payment_options`, `place_order`).
- **Cổng vào B, dữ liệu hành vi:** nơi engine lấy lịch sử để tính đặc trưng F01–F18. Hiện là adapter đọc thẳng CSDL RiskShop (`risk/features.py`, `risk/graph.py`); tương lai là adapter nhận sự kiện do hệ thống khác đẩy sang.
- **Cổng ra:** quyết định + danh sách hành động + lý do (quy tắc khớp, điểm tin cậy). Hồ sơ, khiếu nại, audit xử lý bên trong.

### 6.2 Hợp đồng tích hợp
| Thời điểm gọi | Bên bán gửi | Engine trả | Bên bán phải làm | Ở WooCommerce [cần xác minh khi cài] |
|---|---|---|---|---|
| Áp mã | tài khoản, thiết bị, IP, mã, giá trị giỏ | cho phép / gỡ mã | gỡ mã khỏi giỏ | hook kiểm tra coupon |
| Chọn thanh toán | như trên + phương thức | có / không cho COD | ẩn COD | bộ lọc phương thức thanh toán |
| Đặt hàng | như trên + địa chỉ, SĐT | cho phép / hạn chế / giữ chờ duyệt / chặn | đổi trạng thái đơn | trạng thái đơn "on-hold" |

### 6.3 Sự kiện tối thiểu một hệ thống khác phải cung cấp
| Sự kiện | Dùng cho |
|---|---|
| Đăng ký tài khoản | F01 tuổi tài khoản |
| Thiết bị, IP mỗi lần đăng nhập/thao tác | F02, F04, F13 |
| Lần thử mã giảm giá | F05 |
| Lượt xem sản phẩm | F06 |
| Đơn hàng kèm địa chỉ, SĐT, tiền giảm | F03, F11, F12, F14–F16 |
| Kết quả giao hàng | F07–F10 |

### 6.4 Bằng chứng trong code
- Module `risk` **không import** `cart`, `order`, `catalog`, `promotion`: bán hàng gọi vào engine, engine không gọi ngược.
- Chỗ còn dính: (1) đọc 6 bảng `users`, `user_devices`, `user_ips`, `addresses`, `orders`, `events` bằng SQL, gom trong `features.py` và `graph.py`; (2) dùng module `auth` để băm IP và ghi nhận thiết bị. Đây là lớp chuyển đổi duy nhất phải thay khi cắm vào hệ thống khác; quy tắc, ma trận, Điểm tin cậy tài khoản, hồ sơ, khiếu nại giữ nguyên.

### 6.5 Giới hạn và lộ trình
- Nhiều bên bán dùng chung: tách dữ liệu theo từng bên, khóa API.
- Gọi qua mạng: độ trễ và lúc engine sập; đã có dự phòng fail-open/fail-closed (BO_LUAT_RUI_RO mục 4).
- Quyền riêng tư: SĐT, IP phải băm trước khi gửi (IP đã băm sẵn).
- Lộ trình: API có phiên bản + khóa (`/api/risk/v1/evaluate`) → API nhận sự kiện (`/api/risk/v1/events`) → plugin WooCommerce.
