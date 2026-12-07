import { useState } from "react"

import { Skeleton } from "@/components/ui/skeleton"
import { ROLE_LABELS, useMe, type Role } from "@/lib/api/auth"
import { useAuditLogs } from "@/lib/api/reports"
import { formatDateTime } from "@/lib/format"
import { cn } from "@/lib/utils"

const FILTERS = [
  { value: "", label: "Tất cả" },
  { value: "case", label: "Hồ sơ" },
  { value: "rule", label: "Quy tắc" },
  { value: "lab_run", label: "Mô phỏng tấn công" },
  { value: "user", label: "Khách hàng" },
  { value: "appeal", label: "Khiếu nại" },
]

const ACTION_LABELS: Record<string, string> = {
  "case.claim": "Nhận xử lý hồ sơ",
  "case.resolve": "Kết luận hồ sơ",
  "rule.new_version": "Tạo phiên bản quy tắc",
  "lab.start": "Chạy kịch bản mô phỏng tấn công",
  "user.reveal_contact": "Xem thông tin liên hệ khách",
  "appeal.resolve": "Kết luận khiếu nại",
  "account.restrict": "Tự động khóa mua hàng",
  "account.ban": "Khóa mua hàng vô thời hạn",
  "account.unrestrict": "Gỡ khóa mua hàng",
}

const ENTITY_LABELS: Record<string, string> = {
  case: "Hồ sơ",
  rule: "Quy tắc",
  lab_run: "Lần chạy",
  user: "Khách hàng",
  appeal: "Khiếu nại",
}

// Tên trường và giá trị lưu trong audit log là mã nội bộ; chỉ hiển thị bản tiếng Việt.
const FIELD_LABELS: Record<string, string> = {
  status: "Trạng thái",
  order_status: "Đơn hàng",
  version: "Phiên bản",
  enabled: "Đang bật",
  scenario: "Kịch bản",
  kind: "Loại khóa",
  until: "Đến",
  linked_to: "Liên kết với tài khoản",
  exempt_policy: "Miễn kiểm tra",
  exempt_days: "Số ngày miễn",
}
const HIDDEN_FIELDS = new Set(["params", "assigned_to", "lifted"]) // params dài, xem ở trang Luật

const VALUE_LABELS: Record<string, string> = {
  OPEN: "Mở",
  IN_REVIEW: "Đang xử lý",
  CONFIRMED_ABUSE: "Xác nhận lạm dụng",
  CLEARED: "Không vi phạm",
  ACCEPTED: "Chấp nhận",
  REJECTED: "Từ chối",
  CONFIRMED: "Đã xác nhận",
  PENDING_REVIEW: "Chờ xác minh",
  purchase_cooldown: "Tạm khóa 24 giờ",
  purchase_ban: "Khóa vô thời hạn",
  purchase_linked: "Khóa do liên kết",
  voucher: "Mã giảm giá",
  cod: "COD",
  farm_voucher: "Gom mã bằng nhiều tài khoản",
  family_wifi: "Gia đình dùng chung Wi-Fi",
  cod_high_value: "COD giá trị cao",
  cod_bad_history: "Lịch sử giao COD thất bại",
  true: "Có",
  false: "Không",
}

function show(key: string, v: unknown): string {
  if (v === null || v === undefined) return "—"
  if (Array.isArray(v)) return v.map((x) => `#${String(x)}`).join(", ")
  if (key === "until" && typeof v === "string") return formatDateTime(v)
  if (key === "exempt_days") return `${String(v)} ngày`
  return VALUE_LABELS[String(v)] ?? String(v)
}

function describe(
  before: Record<string, unknown> | null,
  after: Record<string, unknown> | null
) {
  const keys = new Set([
    ...Object.keys(before ?? {}),
    ...Object.keys(after ?? {}),
  ])
  return [...keys]
    .filter((k) => !HIDDEN_FIELDS.has(k))
    .map((k) => {
      const a = before?.[k]
      const b = after?.[k]
      if ((a === null || a === undefined) && (b === null || b === undefined)) return null
      const label = FIELD_LABELS[k] ?? k
      return a === undefined || a === null
        ? `${label}: ${show(k, b)}`
        : b === undefined
          ? `${label}: ${show(k, a)}`
          : `${label}: ${show(k, a)} → ${show(k, b)}`
    })
    .filter(Boolean)
    .join(" · ")
}

function entity(type: string, id: string) {
  return `${ENTITY_LABELS[type] ?? type} ${type === "user" || type === "lab_run" ? "#" : ""}${id}`
}

export function AuditLogPage() {
  const { data: me } = useMe()
  const [filter, setFilter] = useState("")
  const logs = useAuditLogs(filter)

  if (me && me.role === "analyst") {
    return (
      <p className="text-muted-foreground">
        Nhật ký hoạt động chỉ dành cho Quản lý rủi ro và Quản trị viên.
      </p>
    )
  }

  return (
    <div className="grid gap-6">
      <div>
        <h1 className="text-2xl font-semibold tracking-tight">Nhật ký hoạt động</h1>
        <p className="text-sm text-muted-foreground">
          Nhật ký mọi thao tác của nhân viên. Chỉ ghi thêm; không có chức năng
          sửa hay xóa.
        </p>
      </div>
      <div className="flex flex-wrap gap-2">
        {FILTERS.map((f) => (
          <button
            key={f.value}
            type="button"
            aria-pressed={filter === f.value}
            onClick={() => setFilter(f.value)}
            className={cn(
              "rounded-full border px-3 py-1.5 text-sm hover:bg-muted",
              filter === f.value &&
                "border-foreground bg-foreground text-background hover:bg-foreground/90"
            )}
          >
            {f.label}
          </button>
        ))}
      </div>
      {logs.isPending ? (
        <Skeleton className="h-40 w-full rounded-xl" />
      ) : logs.isError ? (
        <p className="text-destructive">{logs.error.message}</p>
      ) : logs.data.length === 0 ? (
        <p className="rounded-xl border p-8 text-center text-muted-foreground">
          Chưa có thao tác nào.
        </p>
      ) : (
        <div className="overflow-x-auto rounded-xl border">
          <table className="w-full text-sm">
            <thead className="bg-muted/50 text-left text-muted-foreground">
              <tr>
                <th className="px-3 py-2 font-medium">Thời gian</th>
                <th className="hidden px-3 py-2 font-medium sm:table-cell">Người thực hiện</th>
                <th className="hidden px-3 py-2 font-medium sm:table-cell">Thao tác</th>
                <th className="hidden px-3 py-2 font-medium md:table-cell">Đối tượng</th>
                <th className="px-3 py-2 font-medium">Thay đổi / ghi chú</th>
              </tr>
            </thead>
            <tbody>
              {logs.data.map((a) => (
                <tr key={a.id} className="border-t align-top">
                  <td className="px-3 py-2">
                    <span className="whitespace-nowrap tabular-nums">{formatDateTime(a.created_at)}</span>
                    {/* Điện thoại: gom người làm, thao tác, đối tượng vào cột đầu thay vì 5 cột hẹp */}
                    <span className="mt-1 block font-medium sm:hidden">{ACTION_LABELS[a.action] ?? a.action}</span>
                    <span className="block text-xs text-muted-foreground sm:hidden">
                      {a.actor_name ?? "Hệ thống"} · {entity(a.entity_type, a.entity_id)}
                    </span>
                  </td>
                  <td className="hidden px-3 py-2 sm:table-cell">
                    {a.actor_name ?? "Hệ thống"}
                    {a.actor_role && (
                      <span className="block text-xs text-muted-foreground">
                        {ROLE_LABELS[a.actor_role as Role] ?? a.actor_role}
                      </span>
                    )}
                  </td>
                  <td className="hidden px-3 py-2 sm:table-cell">
                    {ACTION_LABELS[a.action] ?? a.action}
                  </td>
                  <td className="hidden px-3 py-2 text-xs md:table-cell">
                    {entity(a.entity_type, a.entity_id)}
                  </td>
                  <td className="px-3 py-2">
                    <span className="text-muted-foreground">
                      {describe(a.before_data, a.after_data)}
                    </span>
                    {a.note && <p>{a.note}</p>}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  )
}
