# Đồ án tốt nghiệp — Hệ thống kiểm soát rủi ro và ngăn ngừa lạm dụng chính sách trên sàn thương mại điện tử

Sinh viên: Luca, ngành Hệ thống thông tin quản lý, Trường Đại học Thủy Lợi. Giảng viên hướng dẫn: ThS. Tạ Chí Hiếu.

Hệ thống gồm một sàn mô phỏng (**Shop**) và khu quản trị (**Risk Console**). Mỗi lần khách áp mã giảm giá, chọn thanh toán hoặc đặt hàng, bộ máy đánh giá rủi ro chấm điểm bằng 18 quy tắc có giải thích rồi cho phép, hạn chế, giữ hoặc chặn. Chuyên viên rủi ro xử lý hồ sơ, khách bị hạn chế nhầm có thể khiếu nại. Hệ thống không dùng AI hay học máy; số đo đến từ dữ liệu mô phỏng. Chi tiết: [docs/TONG_QUAN.md](docs/TONG_QUAN.md).

## Cách chạy (Windows)

**Cần có:** XAMPP tại `D:\xampp` (dùng MariaDB), Python 3.11, Node.js 24.

**Hằng ngày:** bấm đúp `scripts\start.bat` (bật), `scripts\check.bat` (kiểm tra), `scripts\stop.bat` (tắt), `scripts\prepare_demo.bat` (chuẩn bị dữ liệu demo, **xóa và tạo lại** dữ liệu). Tài khoản demo, phân quyền và xử lý sự cố: [docs/SO_TAY_VAN_HANH.md](docs/SO_TAY_VAN_HANH.md).

**Lần đầu cài đặt:**

```bash
cd backend
python -m venv .venv
.venv/Scripts/python -m pip install -r requirements-dev.txt
cp .env.example .env                      # rồi điền mật khẩu CSDL, DEMO_MODE=true để dùng demo
.venv/Scripts/alembic upgrade head
.venv/Scripts/python -m app.modules.catalog.seed     # 24 sản phẩm mẫu
.venv/Scripts/python -m app.modules.promotion.seed   # mã giảm giá NGUOIMOI, GIAM10
.venv/Scripts/python -m app.modules.risk.seed        # bộ quy tắc R01–R18 và ngưỡng quyết định
cd ../frontend && npm install
```

Sau đó bật bằng `scripts\start.bat`. Shop: http://localhost:5173 · Risk Console: http://localhost:5173/console · Tài liệu API: http://localhost:8000/docs.

**Tài khoản nhân viên** (API đăng ký chỉ tạo khách hàng) tạo bằng `cd backend` rồi `.venv/Scripts/python -m app.modules.auth.cli --email <email> --name "<tên>" --role analyst` (vai trò: `analyst`, `risk_manager`, `admin`). Đăng nhập bằng tài khoản nhân viên sẽ vào được Risk Console; khách hàng vào đó bị chặn. Tài khoản test local ghi vào `backend/.env.accounts` (đã nằm trong `.gitignore`).

**Kiểm thử:** `cd backend` rồi `.venv/Scripts/python -m pytest -q` và `.venv/Scripts/python -m ruff check .`; `cd frontend` rồi `npx tsc -b` và `npx eslint src`.

## Chạy thực nghiệm mô phỏng

Cần `SIM_DATABASE_URL` trong `backend/.env` (cơ sở dữ liệu riêng, bị xóa mỗi lần chạy):

```bash
cd backend
.venv/Scripts/python -m alembic -x target=sim upgrade head
.venv/Scripts/python -m simulator --dataset dev --seed 1
```

Báo cáo ghi vào `docs/thuc_nghiem/mo_phong/v<phiên bản bộ dữ liệu>/` (mục lục: [docs/thuc_nghiem/README.md](docs/thuc_nghiem/README.md)). Tập `test` chỉ chạy một lần cho mỗi seed, sau khi đã khóa quy tắc (xem [docs/KIEM_THU.md](docs/KIEM_THU.md) mục 2).

## Cấu trúc thư mục

| Thư mục | Nội dung |
|---|---|
| `backend/` | FastAPI: `app/core`, `app/modules` (các mô-đun nghiệp vụ, bộ máy đánh giá rủi ro), `migrations`, `tests`, `worker`, `simulator`, `scripts` |
| `frontend/` | React, Vite, TypeScript, Tailwind, shadcn/ui: `shop/` (cửa hàng), `console/` (Risk Console) |
| `scripts/` | Script bật, tắt, kiểm tra, chuẩn bị demo (bấm đúp `.bat`) |
| `docs/` | Tài liệu dự án và kết quả thực nghiệm |
| `.claude/` | Cấu hình và quy trình làm việc cho Claude Code |

Vai trò từng file code: [docs/KIEN_TRUC.md](docs/KIEN_TRUC.md) mục 5.

## Tài liệu dự án

| File | Nội dung |
|---|---|
| [docs/TONG_QUAN.md](docs/TONG_QUAN.md) | Đọc đầu tiên: vấn đề, mục tiêu O1–O9, phạm vi, hiện trạng, rủi ro |
| [docs/NGUON_SU_THAT.md](docs/NGUON_SU_THAT.md) | Số liệu đã xác minh và các điểm còn mâu thuẫn |
| [docs/CHUAN_NGON_NGU.md](docs/CHUAN_NGON_NGU.md) | Cách gọi thống nhất, từ điển thuật ngữ, cách viết |
| [docs/YEU_CAU.md](docs/YEU_CAU.md) | Yêu cầu chức năng, phi chức năng, quy tắc nghiệp vụ, use hồ sơ |
| [docs/KIEN_TRUC.md](docs/KIEN_TRUC.md) | Kiến trúc, luồng xử lý, bản đồ mã nguồn, khả năng tích hợp |
| [docs/BO_LUAT_RUI_RO.md](docs/BO_LUAT_RUI_RO.md) | Đặc trưng, 18 quy tắc R01–R18, ma trận quyết định |
| [docs/ERD.md](docs/ERD.md) | Thiết kế cơ sở dữ liệu |
| [docs/QUYET_DINH.md](docs/QUYET_DINH.md) | Các quyết định kiến trúc (ADR) |
| [docs/KIEM_THU.md](docs/KIEM_THU.md) | Kiểm thử và kết quả thực nghiệm (kèm dữ liệu gốc trong `docs/thuc_nghiem/`) |
| [docs/SO_TAY_VAN_HANH.md](docs/SO_TAY_VAN_HANH.md) | Vận hành, tài khoản demo, chuẩn bị demo, xử lý sự cố |
| [docs/KICH_BAN_DEMO.md](docs/KICH_BAN_DEMO.md) | Kịch bản demo bảo vệ |
| [docs/MACH_BAO_VE.md](docs/MACH_BAO_VE.md) | Câu chuyện bảo vệ chuẩn |
| [docs/BAO_CAO_DAN_Y.md](docs/BAO_CAO_DAN_Y.md) | Dàn ý quyển báo cáo |
| [docs/NHAT_KY_TIEN_DO.md](docs/NHAT_KY_TIEN_DO.md) | Nhật ký tiến độ từng phiên |
| `docs/thuc_nghiem/` | Kết quả mô phỏng, đo tải, kiểm tra (bằng chứng, không sửa) |
| `docs/tu_van/` | Bản tư vấn, rà soát, thiết kế (chưa phải quyết định) |
| `docs/so_do/`, `docs/hinh_anh/` | Sơ đồ kiến trúc và luồng đặt hàng; nguồn ảnh sản phẩm |
