"""Ablation: chạy các phiên bản bộ luật trên CÙNG một tập dữ liệu, CÙNG seed, để so được với nhau.

    .venv/Scripts/python -m simulator.ablation --dataset dev_v5 --seed 1
    .venv/Scripts/python -m simulator.ablation --dataset test_v5 --seed 14 --confirm-test

Các cấu hình CỘNG DỒN theo đúng thứ tự lịch sử (mỗi dòng = dòng trên + một mốc ADR), nên chênh lệch giữa hai dòng
liền nhau là đóng góp của mốc đó. Tham số luật là BẢN HIỆN TẠI (ví dụ bậc R07 đã đổi ở ADR-014): ablation đo đóng
góp của từng thành phần, không phục dựng nguyên trạng bộ luật cũ.

Tập test: mỗi cấu hình chạy một lần cho mỗi seed. Script từ chối chạy lại nếu kết quả của seed đó đã tồn tại.
"""

from __future__ import annotations

import argparse
import csv
import json
import logging
import sys
from dataclasses import dataclass

from sqlalchemy.orm import sessionmaker

from app.core.config import BACKEND_DIR, get_settings
from app.core.db import make_engine
from app.modules.risk.seed import RULES
from simulator.__main__ import report_dir
from simulator.personas import DATASETS
from simulator.report import render_markdown
from simulator.runner import run, wilson
from simulator.sweep import sweep

R1_10 = [r["code"] for r in RULES[:10]]
R11 = ["ADDR_VOUCHER_RING"]
R12_15 = ["PHONE_MULTI_ACCOUNTS", "ADDRESS_HOPPING", "VOUCHER_SUBSIDY_HIGH", "PROFITABLE_CUSTOMER"]
R16, R17, R18 = ["LINKED_TO_BANNED"], ["COD_OPEN_NEW_ACCOUNT"], ["CLUSTER_CHAIN"]
ALL = [r["code"] for r in RULES]
OUT_DIR = BACKEND_DIR.parent / "docs" / "thuc_nghiem" / "ablation"


@dataclass(frozen=True)
class Config:
    name: str
    label: str
    rules: tuple[str, ...]          # luật được BẬT; còn lại tắt
    trust: bool = False             # lớp điểm tin cậy (ADR-009)
    trust_all_rules: bool = False   # v3: mọi luật trừ điểm tin cậy (trước ADR-012)
    auto_lock: bool = False         # khóa vì cố đặt lặp (ADR-010)
    linked_lock: bool = False       # khóa kẻ né lệnh khóa (ADR-011/013/015)
    no_control: bool = False


CONFIGS = [
    Config("b0", "B0: không kiểm soát", (), no_control=True),
    Config("v1", "v1: R01–R10", tuple(R1_10)),
    Config("v2", "v2: + R11 cụm quanh địa chỉ (ADR-008)", tuple(R1_10 + R11)),
    Config("v3", "v3: + R12–R15, điểm tin cậy (mọi luật trừ), khóa vì cố đặt lặp (ADR-009, 010)",
           tuple(R1_10 + R11 + R12_15), trust=True, trust_all_rules=True, auto_lock=True),
    Config("v3.1", "v3.1: luật về đơn không trừ điểm tài khoản (ADR-012)",
           tuple(R1_10 + R11 + R12_15), trust=True, auto_lock=True),
    Config("v3.2", "v3.2: + R16 và khóa kẻ né lệnh khóa (ADR-011, 013, 015)",
           tuple(R1_10 + R11 + R12_15 + R16), trust=True, auto_lock=True, linked_lock=True),
    Config("v4", "v4: + R17 treo đơn COD (ADR-014)",
           tuple(R1_10 + R11 + R12_15 + R16 + R17), trust=True, auto_lock=True, linked_lock=True),
    Config("v5", "v5: + R18 cụm nối chuỗi (ADR-016) = bộ luật hiện tại",
           tuple(ALL), trust=True, auto_lock=True, linked_lock=True),
]
assert set(CONFIGS[-1].rules) == set(ALL)


def _stem(dataset: str, seed: int, cfg: Config) -> str:
    return f"{dataset}_seed{seed}_scale1_abl-{cfg.name}"


def run_all(dataset: str, seed: int) -> list[dict]:
    factory = sessionmaker(bind=make_engine(get_settings().sim_database_url), autoflush=False, expire_on_commit=False)
    out_dir = report_dir(dataset)
    out_dir.mkdir(parents=True, exist_ok=True)
    results = []
    for cfg in CONFIGS:
        print(f"== {cfg.label}", flush=True)
        result = run(factory, dataset, seed, 1.0, progress=lambda m: None,
                     disable_rules=tuple(c for c in ALL if c not in cfg.rules) if not cfg.no_control else tuple(ALL),
                     no_trust=not cfg.trust, trust_all_rules=cfg.trust_all_rules, no_control=cfg.no_control,
                     no_linked_lock=not cfg.linked_lock, no_auto_lock=not cfg.auto_lock)
        with factory() as db:
            measured = sweep(db, result["run_id"], offsets=[0], trust_shifts=[0] if cfg.trust else [None])
        row = measured["rows"][0]
        result["ablation"] = {"config": cfg.__dict__ | {"rules": list(cfg.rules)}, "any": row["any"],
                              "severe": row["severe"], "replay_agreement": measured["replay_agreement"]}
        stem = _stem(dataset, seed, cfg)
        (out_dir / f"{stem}.json").write_text(json.dumps(result, ensure_ascii=False, indent=2, default=str),
                                              encoding="utf-8")
        (out_dir / f"{stem}.md").write_text(render_markdown(result), encoding="utf-8")
        a = row["any"]
        print(f"   P {a['precision']} R {a['recall']} F1 {a['f1']} FPR {a['fpr']} nặng {row['severe']['fpr']} "
              f"(phát lại khớp {measured['replay_agreement']})", flush=True)
        results.append(result)
    return results


def _pct(v) -> str:
    return "–" if v is None else f"{v * 100:.1f}%".replace(".", ",")


def summarize(dataset: str, seed: int, results: list[dict]) -> str:
    rows = []
    for cfg, res in zip(CONFIGS, results):
        a, s = res["ablation"]["any"], res["ablation"]["severe"]
        n_legit = a["FP"] + a["TN"]
        rows.append({
            "config": cfg.name, "label": cfg.label, "precision": a["precision"], "recall": a["recall"],
            "recall_seen": a["recall_seen"], "recall_unseen": a["recall_unseen"], "f1": a["f1"], "fpr": a["fpr"],
            "fpr_ci95": wilson(a["FP"], n_legit), "fpr_normal": a["fpr_normal"], "fpr_hard": a["fpr_hard"],
            "fpr_severe": s["fpr"], "vouchers_abuse": res["business"]["vouchers_redeemed_by_abuse"],
            "vouchers_legit": res["business"]["vouchers_redeemed_by_legit"], "p95_ms": res["risk_latency_ms"]["p95"],
            "fingerprint": res["rules_fingerprint"][:8], "tp_by_persona": a["tp_by_persona"],
            "fp_by_persona": a["fp_by_persona"], "n_by_persona": a["n_by_persona"],
        })
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    base = f"ablation_{dataset}_seed{seed}"
    with (OUT_DIR / f"{base}.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=[k for k in rows[0] if not k.endswith("_persona")], extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)
    first = results[0]["ablation"]["any"]
    lines = [
        f"# Ablation bộ luật trên {dataset} seed {seed}",
        "",
        f"Cùng một tập dữ liệu, cùng seed ({first['TP'] + first['FN']} tài khoản lạm dụng, "
        f"{first['FP'] + first['TN']} hợp lệ). Mỗi dòng = dòng trên + một mốc ADR. Sinh bởi `backend/simulator/ablation.py`.",
        "Tham số luật là bản hiện tại; bảng đo đóng góp của từng thành phần, không phục dựng nguyên trạng bộ luật cũ.",
        "FPR = mọi can thiệp (gỡ mã, ẩn COD, giữ, chặn); FPR nặng = giữ / chặn / khóa.",
        "",
        "| Cấu hình | Precision | Recall | Đã biết / chưa biết | F1 | FPR (KTC 95%) | FPR dễ nhầm | FPR nặng | "
        "Mã người mới bị gom | p95 (ms) |",
        "|---|---|---|---|---|---|---|---|---|---|",
    ]
    for r in rows:
        ci = r["fpr_ci95"]
        ci_txt = f" ({_pct(ci[0])}–{_pct(ci[1])})" if ci else ""
        lines.append(f"| {r['label']} | {_pct(r['precision'])} | {_pct(r['recall'])} | {_pct(r['recall_seen'])} / "
                     f"{_pct(r['recall_unseen'])} | {_pct(r['f1'])} | {_pct(r['fpr'])}{ci_txt} | {_pct(r['fpr_hard'])} | "
                     f"{_pct(r['fpr_severe'])} | {r['vouchers_abuse']} | {r['p95_ms']} |")
    personas = sorted(rows[0]["n_by_persona"])
    abuse = [p for p in personas if _is_abuse(results[0], p)]
    legit = [p for p in personas if p not in abuse]
    names = [r["config"] for r in rows]
    lines += ["", "## Kẻ gian bị gắn cờ theo nhóm (số bị bắt / tổng)", "",
              "| Nhóm | " + " | ".join(names) + " |", "|---|" + "---|" * len(names)]
    for p in abuse:
        n = rows[0]["n_by_persona"][p]
        lines.append(f"| {p} | " + " | ".join(f"{r['tp_by_persona'].get(p, 0)}/{n}" for r in rows) + " |")
    lines += ["", "## Khách hợp lệ bị gắn cờ theo nhóm (mọi can thiệp)", "",
              "| Nhóm | " + " | ".join(names) + " |", "|---|" + "---|" * len(names)]
    for p in legit:
        n = rows[0]["n_by_persona"][p]
        lines.append(f"| {p} | " + " | ".join(f"{r['fp_by_persona'].get(p, 0)}/{n}" for r in rows) + " |")
    lines += ["", "Dấu vân tay bộ luật từng cấu hình: " + ", ".join(f"{r['config']} `{r['fingerprint']}`" for r in rows)
              + ". Chi tiết từng lần chạy: `docs/thuc_nghiem/mo_phong/v" + dataset.split("_v")[-1]
              + f"/{dataset}_seed{seed}_scale1_abl-*.md`."]
    md = "\n".join(lines) + "\n"
    (OUT_DIR / f"{base}.md").write_text(md, encoding="utf-8")
    return md


def _is_abuse(result: dict, persona: str) -> bool:
    return bool(result["per_persona"].get(persona, {}).get("is_abuse"))


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    logging.getLogger("httpx").setLevel(logging.WARNING)
    p = argparse.ArgumentParser(description="Ablation bộ luật trên cùng seed")
    p.add_argument("--dataset", choices=sorted(DATASETS), required=True)
    p.add_argument("--seed", type=int, required=True)
    p.add_argument("--confirm-test", action="store_true")
    args = p.parse_args()
    url = get_settings().sim_database_url
    if not url or "sim" not in url:
        print("Thiếu SIM_DATABASE_URL trỏ tới CSDL mô phỏng.", file=sys.stderr)
        return 1
    if args.dataset.startswith("test"):
        if not args.confirm_test:
            print("Tập test: thêm --confirm-test sau khi đã khóa luật.", file=sys.stderr)
            return 1
        existing = list(report_dir(args.dataset).glob(f"{args.dataset}_seed{args.seed}_scale1*"))
        if existing:
            print(f"Seed {args.seed} của {args.dataset} đã chạy ({existing[0].name}). Mỗi seed test chỉ chạy một lần: "
                  "chọn seed khác.", file=sys.stderr)
            return 1
    results = run_all(args.dataset, args.seed)
    print(summarize(args.dataset, args.seed, results))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
