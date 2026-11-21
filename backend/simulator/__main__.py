"""Chạy mô phỏng và ghi báo cáo thực nghiệm.

    .venv/Scripts/python -m simulator --dataset dev --seed 1
    .venv/Scripts/python -m simulator --dataset test --seed 2 --confirm-test

Quy tắc chống "học thuộc" (bản tư vấn mục 7.3):
- Tinh chỉnh luật CHỈ dựa trên tập dev, chạy bao nhiêu lần cũng được.
- Tập test chỉ chạy SAU KHI đã khóa luật, và chỉ chạy một lần cho mỗi phiên bản luật
  (báo cáo ghi dấu vân tay của bộ luật để kiểm chứng điều này).
"""

import argparse
import logging
import json
import sys
from pathlib import Path

from sqlalchemy.orm import sessionmaker

from app.core.config import BACKEND_DIR, get_settings
from app.core.db import make_engine
from simulator.personas import DATASETS
from simulator.report import render_markdown
from simulator.runner import run

# Kết quả ghi vào docs/thuc_nghiem/mo_phong/v<phiên bản bộ dữ liệu>/ ("dev", "test" là v1; "dev_v3" là v3...)
REPORT_DIR = BACKEND_DIR.parent / "docs" / "thuc_nghiem" / "mo_phong"


def report_dir(dataset: str) -> Path:
    version = dataset.split("_v", 1)[1] if "_v" in dataset else "1"
    return REPORT_DIR / f"v{version}"


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    logging.getLogger("httpx").setLevel(logging.WARNING)  # bỏ log từng request
    parser = argparse.ArgumentParser(description="Bộ mô phỏng đánh giá Risk Engine")
    parser.add_argument("--dataset", choices=sorted(DATASETS), default="dev")
    parser.add_argument("--seed", type=int, default=1)
    parser.add_argument("--scale", type=float, default=1.0, help="nhân số lượng persona (ví dụ 0.3 để chạy nhanh)")
    parser.add_argument("--confirm-test", action="store_true", help="xác nhận đã khóa luật trước khi chạy tập test")
    parser.add_argument("--disable-rule", action="append", default=[], metavar="CODE",
                        help="tắt một luật theo mã (lặp lại được), ví dụ để chạy bộ luật v1 trên tập test_v2")
    parser.add_argument("--no-trust", action="store_true",
                        help="tắt lớp điểm tin cậy (bậc Trust và min_trust của mã), để so với bộ luật v3")
    parser.add_argument("--trust-all-rules", action="store_true",
                        help="mọi luật đều trừ điểm tin cậy (bộ luật v3, bỏ danh sách loại trừ của v3.1)")
    parser.add_argument("--no-control", action="store_true",
                        help="baseline B0 chạy thật: tắt mọi luật và lớp điểm tin cậy, đo thiệt hại khi không kiểm soát")
    parser.add_argument("--threshold-offset", type=int, default=0, metavar="DELTA",
                        help="dời mọi ngưỡng điểm của ma trận quyết định DELTA điểm (chạy thật điểm hoạt động)")
    parser.add_argument("--sweep", action="store_true",
                        help="sau khi chạy, phát lại quyết định với nhiều mức dời ngưỡng (đường PR, chỉ dùng trên dev)")
    args = parser.parse_args()
    if args.sweep and args.dataset.startswith("test"):
        print("Quét ngưỡng chỉ làm trên tập dev: chọn ngưỡng bằng tập test là học thuộc tập test.", file=sys.stderr)
        return 1
    if args.no_control:
        from app.modules.risk.seed import RULES
        args.disable_rule = [r["code"] for r in RULES]
        args.no_trust = True

    url = get_settings().sim_database_url
    if not url or "sim" not in url:
        print("Thiếu SIM_DATABASE_URL (phải trỏ tới CSDL riêng có chữ 'sim', vì mô phỏng sẽ XÓA dữ liệu).",
              file=sys.stderr)
        return 1
    if args.dataset.startswith("test") and not args.confirm_test:
        print("Tập test chỉ chạy sau khi đã khóa luật. Chạy lại kèm --confirm-test nếu chắc chắn.", file=sys.stderr)
        return 1

    session_factory = sessionmaker(bind=make_engine(url), autoflush=False, expire_on_commit=False)
    result = run(session_factory, args.dataset, args.seed, args.scale, disable_rules=tuple(args.disable_rule),
                 no_trust=args.no_trust, trust_all_rules=args.trust_all_rules,
                 no_control=args.no_control, threshold_offset=args.threshold_offset)

    out_dir = report_dir(args.dataset)
    out_dir.mkdir(parents=True, exist_ok=True)
    stem = f"{args.dataset}_seed{args.seed}_scale{args.scale:g}"
    if args.no_control:
        stem += "_no-control"
    elif args.disable_rule:
        stem += "_without-" + "-".join(sorted(args.disable_rule))
    if args.no_trust and not args.no_control:
        stem += "_no-trust"
    if args.trust_all_rules:
        stem += "_trust-all-rules"
    if args.threshold_offset:
        stem += f"_offset{args.threshold_offset:+d}"
    (out_dir / f"{stem}.json").write_text(json.dumps(result, ensure_ascii=False, indent=2, default=str),
                                             encoding="utf-8")
    (out_dir / f"{stem}.md").write_text(render_markdown(result), encoding="utf-8")
    if args.sweep:
        from simulator.sweep import sweep
        with session_factory() as db:
            sw = {"dataset": args.dataset, "seed": args.seed, "rules_fingerprint": result["rules_fingerprint"],
                  **sweep(db, result["run_id"])}
        (out_dir / f"{stem}_sweep.json").write_text(json.dumps(sw, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"Quét ngưỡng: {len(sw['rows'])} điểm, phát lại khớp {sw['replay_agreement']} quyết định thật")
    m = result
    print(f"Precision {m['precision']['value']} · Recall {m['recall']['value']} · F1 {m['f1']} · "
          f"FPR {m['fpr']['value']} · Accuracy {m['accuracy']}")
    print(f"Báo cáo: {out_dir.relative_to(BACKEND_DIR.parent).as_posix()}/{stem}.md")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
