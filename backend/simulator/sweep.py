"""Quét ngưỡng quyết định trên một lần chạy mô phỏng (đường precision–recall, FPR theo ngưỡng).

Câu hỏi: "Nếu dời mọi ngưỡng của ma trận quyết định lên / xuống Δ điểm thì bắt được bao nhiêu kẻ gian,
chặn nhầm bao nhiêu khách hợp lệ?" Dùng để CHỌN NGƯỠNG TRÊN TẬP DEV, rồi mới chạy tập test một lần.

Cách làm (phát lại, không chạy lại hành vi):
1. Lấy mọi quyết định của lần chạy (điểm từng chính sách, luật mạnh đã khớp, điểm tin cậy lúc chấm).
2. Cộng Δ vào mọi ngưỡng điểm (restrict / open_case / review / block) của ma trận, và hạ min_trust của mã
   giảm giá đi s điểm (s = None: tắt lớp điểm tin cậy), gọi lại đúng hàm decide().
3. Lượt đã có khóa tài khoản (khóa liên kết, khóa vì cố đặt lặp) giữ nguyên kết quả đã ghi: khóa không do ngưỡng điểm.
4. Mỗi tài khoản lấy mức nặng nhất; so với nhãn thật (sim_labels).

Hai định nghĩa "gắn cờ" (báo cả hai, vì chúng khác nhau về hậu quả với khách):
- any: có ít nhất một can thiệp (gỡ mã, ẩn COD, giữ đơn, chặn) — định nghĩa FPR từ trước đến nay.
- severe: đơn bị GIỮ chờ duyệt hoặc CHẶN, hoặc tài khoản bị khóa — khách thật sự không mua được ngay.

Giới hạn: phát lại không biết kẻ gian / khách sẽ đổi hành vi khi ngưỡng đổi (ví dụ farm bị gỡ mã thì bỏ đơn,
nên ngưỡng lỏng hơn có thể sinh thêm lượt chấm điểm). Vì vậy điểm hoạt động chọn xong phải CHẠY THẬT lại trên dev
(--threshold-offset) để đối chiếu với số phát lại.
"""

from __future__ import annotations

from collections import defaultdict

from sqlalchemy import select, text
from sqlalchemy.orm import Session

from app.modules.risk.models import SEVERITY, DecisionPolicy, RiskDecision, Rule, RuleHit
from app.modules.risk.service import COD, VOUCHER, decide

OFFSETS = list(range(-20, 65, 5)) + [101]  # 101: điểm luật không bao giờ đủ ngưỡng (chỉ còn điểm tin cậy và khóa)
# Núm thứ hai: hạ mức tin cậy tối thiểu để dùng mã (min_trust của voucher) đi bao nhiêu điểm. None = tắt hẳn lớp tin cậy.
TRUST_SHIFTS: list[int | None] = [0, 10, 20, 30, None]
SCORE_KEYS = ("restrict", "open_case", "review", "block")


def shift_thresholds(thresholds: dict, offset: int) -> dict:
    """Cộng `offset` vào mọi ngưỡng điểm của chính sách voucher và COD; phần điểm tin cậy giữ nguyên."""
    out = dict(thresholds)
    for policy in (VOUCHER, COD):
        if policy in thresholds:
            out[policy] = {k: (min(101, max(0, v + offset)) if k in SCORE_KEYS else v)
                           for k, v in thresholds[policy].items()}
    return out


def _rate(k: int, n: int) -> float | None:
    return round(k / n, 4) if n else None


def _metrics(labels: dict[int, dict], level: dict[int, int], min_sev: int) -> dict:
    flagged = {u for u, s in level.items() if s >= min_sev}
    abuse = [u for u, lab in labels.items() if lab["is_abuse"]]
    legit = [u for u, lab in labels.items() if not lab["is_abuse"]]
    hard = [u for u in legit if labels[u]["hard_negative"]]
    normal = [u for u in legit if not labels[u]["hard_negative"]]
    seen = [u for u in abuse if not labels[u]["unseen"]]
    unseen = [u for u in abuse if labels[u]["unseen"]]
    tp = sum(u in flagged for u in abuse)
    fp = sum(u in flagged for u in legit)
    fn = len(abuse) - tp
    return {
        "TP": tp, "FP": fp, "FN": fn, "TN": len(legit) - fp,
        "precision": _rate(tp, tp + fp), "recall": _rate(tp, len(abuse)),
        "f1": round(2 * tp / (2 * tp + fp + fn), 4) if tp + fp + fn else None,
        "fpr": _rate(fp, len(legit)),
        "fpr_normal": _rate(sum(u in flagged for u in normal), len(normal)),
        "fpr_hard": _rate(sum(u in flagged for u in hard), len(hard)),
        "recall_seen": _rate(sum(u in flagged for u in seen), len(seen)),
        "recall_unseen": _rate(sum(u in flagged for u in unseen), len(unseen)),
        "fp_by_persona": _count_by_persona(labels, flagged, legit),
        "tp_by_persona": _count_by_persona(labels, flagged, abuse),
        "n_by_persona": _count_by_persona(labels, set(labels), list(labels)),
        # đếm thô để gộp nhiều seed (cộng tử và mẫu, không lấy trung bình các tỷ lệ)
        "counts": {"hard_fp": sum(u in flagged for u in hard), "hard_n": len(hard),
                   "normal_fp": sum(u in flagged for u in normal), "normal_n": len(normal),
                   "seen_tp": sum(u in flagged for u in seen), "seen_n": len(seen),
                   "unseen_tp": sum(u in flagged for u in unseen), "unseen_n": len(unseen)},
    }


def _count_by_persona(labels: dict[int, dict], flagged: set[int], users: list[int]) -> dict[str, int]:
    out: dict[str, int] = defaultdict(int)
    for u in users:
        if u in flagged:
            out[labels[u]["persona"]] += 1
    return dict(sorted(out.items()))


def _lower(value: int | None, shift: int | None) -> int | None:
    if value is None or shift is None:
        return None
    return max(0, value - shift)


def sweep(db: Session, run_id: int, offsets: list[int] = OFFSETS,
          trust_shifts: list[int | None] = TRUST_SHIFTS) -> dict:
    labels = {int(r.user_id): {"persona": r.persona, "is_abuse": bool(r.is_abuse),
                               "hard_negative": bool(r.hard_negative), "unseen": bool(r.unseen_variant)}
              for r in db.execute(text("""SELECT user_id, persona, is_abuse, hard_negative, unseen_variant
                                          FROM sim_labels WHERE run_id = :run"""), {"run": run_id}).all()}
    policies_of = dict(db.execute(select(Rule.code, Rule.policies)).all())
    thresholds_of = dict(db.execute(select(DecisionPolicy.id, DecisionPolicy.thresholds)).all())
    from app.modules.promotion.models import Voucher  # tránh import vòng khi nạp module

    min_trust = dict(db.execute(select(Voucher.code, Voucher.min_trust)).all())
    decisions = list(db.scalars(select(RiskDecision).where(
        RiskDecision.user_id.in_(list(labels)), RiskDecision.error.is_(None),
        RiskDecision.overrides_decision_id.is_(None))))
    strong_of: dict[int, dict[str, int]] = defaultdict(lambda: defaultdict(int))
    for h in db.scalars(select(RuleHit).where(RuleHit.decision_id.in_([d.id for d in decisions]))):
        if h.strength == "strong":
            for p in policies_of.get(h.rule_code, ()):
                strong_of[h.decision_id][p] += 1

    def replay(offset: int, trust_shift: int | None) -> tuple[dict[int, int], int]:
        trust_on = trust_shift is not None
        level: dict[int, int] = {u: 0 for u in labels}
        agree = 0
        for d in decisions:
            snap = d.features_snapshot or {}
            if snap.get("account_restriction") or snap.get("linked_lock") or d.policy_id is None:
                sev = 3 if (snap.get("account_restriction") or snap.get("linked_lock")) else SEVERITY[d.decision]
            else:
                base = thresholds_of.get(d.policy_id) or {}
                th = shift_thresholds(base, offset)
                if not trust_on:
                    th.pop("trust", None)
                decision, _ = decide(d.context, d.policy_scores or {}, dict(strong_of[d.id]), th,
                                     frozenset(snap.get("exempt_policies") or ()),
                                     trust=snap.get("trust_score") if trust_on else None,
                                     voucher_min_trust=_lower(min_trust.get(snap.get("voucher_code") or ""),
                                                              trust_shift))
                sev = SEVERITY[decision]
                if offset == 0 and trust_shift == 0:
                    agree += decision == d.decision
            level[d.user_id] = max(level[d.user_id], sev)
        return level, agree

    rows = []
    agreement = None
    for shift in trust_shifts:
        for off in offsets:
            level, agree = replay(off, shift)
            if off == 0 and shift == 0:
                replayable = sum(1 for d in decisions if not ((d.features_snapshot or {}).get("account_restriction")
                                                              or (d.features_snapshot or {}).get("linked_lock")
                                                              or d.policy_id is None))
                agreement = _rate(agree, replayable)
            rows.append({"offset": off, "trust_shift": shift,
                         "any": _metrics(labels, level, 1), "severe": _metrics(labels, level, 2)})
    return {"run_id": run_id, "decisions": len(decisions), "accounts": len(labels),
            "replay_agreement": agreement, "rows": rows}


if __name__ == "__main__":  # tính lại bảng quét cho lần chạy mới nhất còn trong CSDL mô phỏng
    import json
    import sys

    from sqlalchemy.orm import sessionmaker

    from app.core.config import get_settings
    from app.core.db import make_engine
    from app.modules.simulation.models import SimRun

    out = sys.argv[1]
    with sessionmaker(bind=make_engine(get_settings().sim_database_url))() as db:
        run = db.scalars(select(SimRun).order_by(SimRun.id.desc())).first()
        if run.dataset.startswith("test"):
            raise SystemExit("Lần chạy mới nhất là tập test: không quét ngưỡng trên test.")
        data = {"dataset": run.dataset, "seed": run.seed, "rules_fingerprint": run.rules_fingerprint,
                **sweep(db, run.id)}
    with open(out, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    print(out, data["dataset"], data["seed"], "khớp", data["replay_agreement"])
