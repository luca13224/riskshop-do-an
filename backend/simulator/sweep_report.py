"""Gộp các file quét ngưỡng của nhiều seed dev -> bảng CSV, báo cáo Markdown, 2 biểu đồ SVG.

    .venv/Scripts/python -m simulator.sweep_report ../docs/thuc_nghiem/nguong dev_v5 \
        ../docs/thuc_nghiem/mo_phong/v5/dev_v5_seed1_scale1_sweep.json ...

Gộp bằng cách CỘNG số đếm (TP, FP, FN, TN và tử / mẫu từng nhóm) của các seed rồi mới chia,
không lấy trung bình các tỷ lệ. Ba điểm hoạt động ứng viên được chọn bằng tiêu chí viết sẵn bên dưới
(trước khi chạy tập test), để không ai chọn ngưỡng "cho đẹp" sau khi đã thấy kết quả test.
"""

from __future__ import annotations

import csv
import json
import sys
from collections import defaultdict
from pathlib import Path

RECALL_DROP_MAX = 0.10  # điểm "cân bằng": recall không được giảm quá 10 điểm % so với ngưỡng hiện tại
FPR_TARGET = 0.05       # chỉ tiêu GVHD: FPR <= 5%


def _pool(files: list[Path]) -> tuple[list[dict], list[dict]]:
    runs = [json.loads(f.read_text(encoding="utf-8")) for f in files]
    acc: dict[tuple, dict] = defaultdict(lambda: defaultdict(int))
    for run in runs:
        for row in run["rows"]:
            for level in ("any", "severe"):
                m, a = row[level], acc[(row["trust_shift"], row["offset"], level)]
                for k in ("TP", "FP", "FN", "TN"):
                    a[k] += m[k]
                for k, v in m["counts"].items():
                    a[k] += v
                for key in ("fp_by_persona", "tp_by_persona", "n_by_persona"):
                    for persona, c in m.get(key, {}).items():
                        a[key[:2] + ":" + persona] += c
    out = []
    for (shift, offset, level), a in acc.items():
        tp, fp, fn, tn = a["TP"], a["FP"], a["FN"], a["TN"]
        r = lambda k, n: round(k / n, 4) if n else None  # noqa: E731
        out.append({
            "trust_shift": "off" if shift is None else shift, "offset": offset, "level": level,
            "TP": tp, "FP": fp, "FN": fn, "TN": tn,
            "precision": r(tp, tp + fp), "recall": r(tp, tp + fn),
            "f1": round(2 * tp / (2 * tp + fp + fn), 4) if tp + fp + fn else None,
            "fpr": r(fp, fp + tn), "fpr_normal": r(a["normal_fp"], a["normal_n"]),
            "fpr_hard": r(a["hard_fp"], a["hard_n"]),
            "recall_seen": r(a["seen_tp"], a["seen_n"]), "recall_unseen": r(a["unseen_tp"], a["unseen_n"]),
            "fp_by_persona": {k[3:]: v for k, v in sorted(a.items()) if k.startswith("fp:") and v},
            "tp_by_persona": {k[3:]: v for k, v in sorted(a.items()) if k.startswith("tp:")},
            "n_by_persona": {k[3:]: v for k, v in sorted(a.items()) if k.startswith("n_:")},
        })
    meta = [{"dataset": run["dataset"], "seed": run["seed"], "accounts": run["accounts"],
             "decisions": run["decisions"], "replay_agreement": run["replay_agreement"],
             "rules_fingerprint": run["rules_fingerprint"]} for run in runs]
    return out, meta


def candidates(rows: list[dict]) -> dict[str, dict]:
    """Ba điểm hoạt động, chọn theo tiêu chí cố định (định nghĩa 'any': mọi can thiệp)."""
    pts = [r for r in rows if r["level"] == "any"]
    current = next(r for r in pts if r["trust_shift"] == 0 and r["offset"] == 0)
    floor = current["recall"] - RECALL_DROP_MAX
    balanced = min((r for r in pts if r["recall"] >= floor - 1e-9),
                   key=lambda r: (r["fpr_hard"], -r["f1"], r["offset"]))
    within = [r for r in pts if r["fpr"] <= FPR_TARGET]
    target = max(within, key=lambda r: (r["recall"], -r["fpr"], -r["offset"])) if within else None
    out = {"A_hien_tai": current, "B_can_bang": balanced}
    if target:
        out["C_dat_fpr_5"] = target
    return out


def _svg_pr(rows: list[dict], marks: dict[str, dict]) -> str:
    """Đường precision–recall: mỗi mức hạ min_trust một đường, mỗi chấm là một mức dời ngưỡng Δ."""
    w, h, pad = 640, 440, 56
    x = lambda v: pad + v * (w - 2 * pad)  # noqa: E731
    y = lambda v: h - pad - (v - 0.4) / 0.6 * (h - 2 * pad)  # noqa: E731  (trục precision từ 40%)
    colors = {0: "#2563eb", 10: "#0d9488", 20: "#d97706", 30: "#9333ea", "off": "#64748b"}
    names = {0: "min_trust giữ nguyên", 10: "min_trust −10", 20: "min_trust −20", 30: "min_trust −30",
             "off": "tắt lớp tin cậy"}
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" font-family="Segoe UI, sans-serif" '
             f'font-size="12"><rect width="{w}" height="{h}" fill="#fff"/>']
    for t in range(4, 11):
        v = t / 10
        parts.append(f'<line x1="{x(0)}" y1="{y(v)}" x2="{x(1)}" y2="{y(v)}" stroke="#e5e7eb"/>'
                     f'<text x="{x(0) - 8}" y="{y(v) + 4}" text-anchor="end" fill="#6b7280">{t * 10}%</text>')
    for t in range(0, 11, 2):
        parts.append(f'<text x="{x(t / 10)}" y="{y(0.4) + 18}" text-anchor="middle" fill="#6b7280">{t * 10}%</text>')
    parts.append(f'<text x="{w / 2}" y="{h - 12}" text-anchor="middle" fill="#111827">Recall (bắt được bao nhiêu kẻ gian)</text>'
                 f'<text x="16" y="{h / 2}" text-anchor="middle" fill="#111827" '
                 f'transform="rotate(-90 16 {h / 2})">Precision (gắn cờ đúng bao nhiêu)</text>')
    for i, (shift, color) in enumerate(colors.items()):
        line = sorted((r for r in rows if r["level"] == "any" and r["trust_shift"] == shift),
                      key=lambda r: r["recall"])
        pts = " ".join(f"{x(r['recall']):.1f},{y(r['precision']):.1f}" for r in line if r["precision"] is not None)
        parts.append(f'<polyline points="{pts}" fill="none" stroke="{color}" stroke-width="2"/>')
        for r in line:
            if r["precision"] is not None:
                parts.append(f'<circle cx="{x(r["recall"]):.1f}" cy="{y(r["precision"]):.1f}" r="3" fill="{color}"/>')
        ly = pad + 4 + i * 18
        parts.append(f'<rect x="{w - 210}" y="{ly - 9}" width="12" height="12" rx="2" fill="{color}"/>'
                     f'<text x="{w - 192}" y="{ly + 1}" fill="#111827">{names[shift]}</text>')
    merged: dict[tuple, list[str]] = {}
    for label, r in marks.items():
        merged.setdefault((r["recall"], r["precision"]), []).append(label[0])
    for (rec, prec), letters in merged.items():
        r = {"recall": rec, "precision": prec}
        label = "=".join(letters)
        parts.append(f'<circle cx="{x(r["recall"]):.1f}" cy="{y(r["precision"]):.1f}" r="8" fill="none" '
                     f'stroke="#111827" stroke-width="2"/><text x="{x(r["recall"]) + 11:.1f}" '
                     f'y="{y(r["precision"]) - 9:.1f}" font-weight="700" fill="#111827">{label}</text>')
    parts.append("</svg>")
    return "".join(parts)


def _svg_fpr(rows: list[dict]) -> str:
    """FPR và recall theo mức dời ngưỡng Δ (min_trust giữ nguyên), kèm đường 5%."""
    line = sorted((r for r in rows if r["level"] == "any" and r["trust_shift"] == 0 and r["offset"] <= 60),
                  key=lambda r: r["offset"])
    sev = {r["offset"]: r for r in rows if r["level"] == "severe" and r["trust_shift"] == 0}
    w, h, pad = 640, 400, 56
    xs = [r["offset"] for r in line]
    x = lambda v: pad + (v - xs[0]) / (xs[-1] - xs[0]) * (w - 2 * pad)  # noqa: E731
    y = lambda v: h - pad - v / 0.8 * (h - 2 * pad)  # noqa: E731
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" font-family="Segoe UI, sans-serif" '
             f'font-size="12"><rect width="{w}" height="{h}" fill="#fff"/>']
    for t in range(0, 9):
        v = t / 10
        parts.append(f'<line x1="{x(xs[0])}" y1="{y(v)}" x2="{x(xs[-1])}" y2="{y(v)}" stroke="#e5e7eb"/>'
                     f'<text x="{pad - 8}" y="{y(v) + 4}" text-anchor="end" fill="#6b7280">{t * 10}%</text>')
    for o in xs[::2]:
        parts.append(f'<text x="{x(o)}" y="{h - pad + 18}" text-anchor="middle" fill="#6b7280">{o:+d}</text>')
    parts.append(f'<line x1="{x(xs[0])}" y1="{y(0.05)}" x2="{x(xs[-1])}" y2="{y(0.05)}" stroke="#dc2626" '
                 f'stroke-dasharray="6 4"/><text x="{x(xs[0]) + 4}" y="{y(0.05) - 6}" '
                 f'fill="#dc2626">chỉ tiêu FPR 5%</text>')
    series = [("recall", "#2563eb", "Recall", line), ("fpr_hard", "#d97706", "FPR nhóm dễ nhầm", line),
              ("fpr", "#111827", "FPR toàn bộ khách hợp lệ", line),
              ("fpr", "#16a34a", "FPR nặng (giữ / chặn / khóa)", [sev[o] for o in xs])]
    for i, (key, color, name, data) in enumerate(series):
        pts = " ".join(f"{x(r['offset']):.1f},{y(r[key]):.1f}" for r in data)
        parts.append(f'<polyline points="{pts}" fill="none" stroke="{color}" stroke-width="2.2"/>')
        ly = 18 + (i // 2) * 18
        lx = pad + (i % 2) * 260
        parts.append(f'<rect x="{lx}" y="{ly - 9}" width="12" height="12" rx="2" fill="{color}"/>'
                     f'<text x="{lx + 17}" y="{ly + 1}" fill="#111827">{name}</text>')
    parts.append(f'<text x="{w / 2}" y="{h - 10}" text-anchor="middle" fill="#111827">'
                 f'Δ: dời mọi ngưỡng điểm của ma trận quyết định (điểm)</text></svg>')
    return "".join(parts)


def _pct(v: float | None) -> str:
    return "–" if v is None else f"{v * 100:.1f}%".replace(".", ",")


def render(rows: list[dict], meta: list[dict], marks: dict[str, dict], dataset: str) -> str:
    sev = {(r["trust_shift"], r["offset"]): r for r in rows if r["level"] == "severe"}
    lines = [
        f"# Quét ngưỡng quyết định trên tập {dataset} ({len(meta)} seed gộp)",
        "",
        "Sinh bởi `backend/simulator/sweep_report.py`. Phương pháp: `backend/simulator/sweep.py` (phát lại quyết định "
        "với ngưỡng dời Δ và min_trust hạ s điểm, gọi lại đúng hàm `decide()`).",
        "",
        "## Các lần chạy dev đã gộp",
        "| Tập | Seed | Tài khoản | Quyết định | Phát lại khớp quyết định thật (Δ=0) |",
        "|---|---|---|---|---|",
        *[f"| {m['dataset']} | {m['seed']} | {m['accounts']} | {m['decisions']} | {_pct(m['replay_agreement'])} |"
          for m in meta],
        "",
        "## Hai định nghĩa FPR",
        "- **FPR (mọi can thiệp):** khách hợp lệ bị gỡ mã, ẩn COD, giữ đơn hoặc chặn ít nhất một lần. "
        "Đây là định nghĩa dùng từ trước đến nay trong KIEM_THU.",
        "- **FPR nặng:** khách hợp lệ bị giữ đơn chờ duyệt, bị chặn đơn hoặc bị khóa (không mua được ngay).",
        "",
        "## Điểm hoạt động ứng viên (tiêu chí viết trước khi chạy test)",
        "- **A, hiện tại:** Δ = 0, min_trust giữ nguyên.",
        f"- **B, cân bằng:** trong các điểm có recall ≥ recall hiện tại − {RECALL_DROP_MAX * 100:.0f} điểm %, "
        "chọn điểm có FPR nhóm dễ nhầm thấp nhất (hòa thì F1 cao hơn).",
        f"- **C, đạt FPR ≤ {FPR_TARGET * 100:.0f}%:** trong các điểm có FPR (mọi can thiệp) ≤ {FPR_TARGET * 100:.0f}%, "
        "chọn điểm có recall cao nhất.",
        "",
        "| Điểm | Δ | Hạ min_trust | Precision | Recall | F1 | FPR | FPR khách thường | FPR dễ nhầm | "
        "FPR nặng | Recall đã biết / chưa biết |",
        "|---|---|---|---|---|---|---|---|---|---|---|",
    ]
    for label, r in marks.items():
        s = sev[(r["trust_shift"], r["offset"])]
        lines.append(f"| {label} | {r['offset']:+d} | {r['trust_shift']} | {_pct(r['precision'])} | {_pct(r['recall'])} | "
                     f"{_pct(r['f1'])} | {_pct(r['fpr'])} | {_pct(r['fpr_normal'])} | {_pct(r['fpr_hard'])} | "
                     f"{_pct(s['fpr'])} | {_pct(r['recall_seen'])} / {_pct(r['recall_unseen'])} |")
    lines += ["", "Khách hợp lệ bị gắn cờ theo nhóm (mọi can thiệp):", ""]
    for label, r in marks.items():
        lines.append(f"- {label}: " + ", ".join(f"{k} {v}" for k, v in r["fp_by_persona"].items()))
    lines += ["", "![Đường precision–recall](duong_pr_" + dataset + ".svg)", "",
              "![FPR và recall theo Δ](fpr_theo_nguong_" + dataset + ".svg)", "",
              "## Bảng đầy đủ (mọi can thiệp)", "",
              "| Hạ min_trust | Δ | Precision | Recall | F1 | FPR | FPR dễ nhầm | FPR nặng |", "|---|---|---|---|---|---|---|---|"]
    for r in sorted((r for r in rows if r["level"] == "any"),
                    key=lambda r: (str(r["trust_shift"]), r["offset"])):
        s = sev[(r["trust_shift"], r["offset"])]
        lines.append(f"| {r['trust_shift']} | {r['offset']:+d} | {_pct(r['precision'])} | {_pct(r['recall'])} | "
                     f"{_pct(r['f1'])} | {_pct(r['fpr'])} | {_pct(r['fpr_hard'])} | {_pct(s['fpr'])} |")
    lines += ["", "Δ = +101: điểm luật không bao giờ đủ ngưỡng, chỉ còn lớp điểm tin cậy và các cơ chế khóa.",
              "", "## Giới hạn",
              "- Phát lại không mô phỏng việc kẻ gian / khách đổi hành vi khi ngưỡng đổi. Điểm chọn phải chạy thật lại trên dev.",
              "- Dữ liệu mô phỏng; ngưỡng chọn ở đây không phải ngưỡng tối ưu cho dữ liệu thật."]
    return "\n".join(lines) + "\n"


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    out_dir, dataset, files = Path(sys.argv[1]), sys.argv[2], [Path(f) for f in sys.argv[3:]]
    rows, meta = _pool(files)
    marks = candidates(rows)
    out_dir.mkdir(parents=True, exist_ok=True)
    with (out_dir / f"quet_nguong_{dataset}.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=[k for k in rows[0] if not k.endswith("_by_persona")],
                                extrasaction="ignore")
        writer.writeheader()
        writer.writerows(sorted(rows, key=lambda r: (r["level"], str(r["trust_shift"]), r["offset"])))
    (out_dir / f"duong_pr_{dataset}.svg").write_text(_svg_pr(rows, marks), encoding="utf-8")
    (out_dir / f"fpr_theo_nguong_{dataset}.svg").write_text(_svg_fpr(rows), encoding="utf-8")
    (out_dir / f"quet_nguong_{dataset}.md").write_text(render(rows, meta, marks, dataset), encoding="utf-8")
    for label, r in marks.items():
        print(label, "Δ", r["offset"], "min_trust -", r["trust_shift"], "P", r["precision"], "R", r["recall"],
              "F1", r["f1"], "FPR", r["fpr"], "dễ nhầm", r["fpr_hard"], r["fp_by_persona"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
