from datetime import UTC, datetime, timedelta

VN_OFFSET = timedelta(hours=7)


def utcnow() -> datetime:
    """Thời điểm hiện tại theo UTC, dạng không kèm múi giờ (MariaDB DATETIME không lưu múi giờ).

    Quy ước toàn dự án: CSDL luôn lưu UTC; chỉ đổi sang giờ Việt Nam khi hiển thị.
    """
    return datetime.now(UTC).replace(tzinfo=None)


def vn_date_code(at: datetime | None = None) -> str:
    """Phần ngày "yymmdd" trong mã đơn (RS…) và mã hồ sơ (CS…), tính theo giờ Việt Nam.

    Dùng giờ Việt Nam để ngày trong mã khớp với ngày hiển thị trên giao diện
    (đơn tạo lúc 6 giờ sáng 14/12 giờ Việt Nam vẫn là 13/12 theo UTC).
    """
    return ((at or utcnow()) + VN_OFFSET).strftime("%y%m%d")
