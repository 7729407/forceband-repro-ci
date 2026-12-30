#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Compare the GitHub Actions CPU re-run with (E1) the official reference CSV
shipped in the ForceBand repo and (E2) the numbers observed in the local GPU
reproduction of this project."""
import csv
import math
import sys
from pathlib import Path

REF = Path("forceband/results/reference/teacher_forced/overall_metrics.csv")
VAL = Path("results/eval_val/teacher_forced/overall_metrics.csv")
DEMO = Path("results/eval_demo_zeroshot/teacher_forced/overall_metrics.csv")

FINGERS = ["Thumb", "Index", "Middle", "Ring", "Pinky", "Mean"]
METRICS = [("mae", "MAE"), ("rmse", "RMSE"), ("r2", "R²"), ("pearson_r", "Pearson r")]

# Zero-shot demo_val observed in the local GPU reproduction (this project).
LOCAL_DEMO_ZEROSHOT = {
    "Thumb":  {"mae": 92.410767, "rmse": 108.424118, "r2": -1.805341, "pearson_r": 0.658582},
    "Index":  {"mae": 55.705372, "rmse": 70.857140, "r2": -2.533603, "pearson_r": 0.451078},
    "Middle": {"mae": 64.164322, "rmse": 87.848236, "r2": -10.490132, "pearson_r": 0.656938},
    "Ring":   {"mae": 17.714233, "rmse": 29.104313, "r2": float("nan"), "pearson_r": float("nan")},
    "Pinky":  {"mae": 0.119529, "rmse": 0.194621, "r2": -59.039696, "pearson_r": -0.013854},
    "Mean":   {"mae": 46.022842, "rmse": 59.285683, "r2": -18.467194, "pearson_r": 0.438186},
}


def load(path):
    with open(path, newline="", encoding="utf-8") as fh:
        return {row["finger"]: row for row in csv.DictReader(fh)}


def fnum(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return float("nan")


def fmt(x):
    return "nan" if math.isnan(x) else f"{x:.4f}"


def compare(name, rerun_rows, ref_rows, tol_abs, tol_rel):
    print(f"### {name}\n")
    header = "| finger | " + " | ".join(f"{label} re-run | {label} ref" for _, label in METRICS) + " | pass |"
    print(header)
    print("|---|" + "---|" * (2 * len(METRICS) + 1))
    ok_all = True
    worst = {k: 0.0 for k, _ in METRICS}
    for fg in FINGERS:
        cells, ok_row = [], True
        for key, _ in METRICS:
            a = fnum(rerun_rows[fg][key])
            b = fnum(ref_rows[fg][key])
            if math.isnan(a) and math.isnan(b):
                cells += [fmt(a), fmt(b)]
                continue
            if math.isnan(a) or math.isnan(b):
                ok_row = False
                cells += [fmt(a), fmt(b)]
                continue
            d = abs(a - b)
            worst[key] = max(worst[key], d)
            tol = tol_abs if key in ("mae", "rmse") else tol_rel
            if d > tol:
                ok_row = False
            cells += [fmt(a), fmt(b)]
        ok_all = ok_all and ok_row
        print("| " + fg + " | " + " | ".join(cells) + " | " + ("PASS" if ok_row else "FAIL") + " |")
    print()
    print("max |diff|: " + ", ".join(f"{label} {worst[k]:.5f}" for k, label in METRICS) + " → " + ("PASS" if ok_all else "FAIL"))
    print()
    return ok_all


def main():
    ok1 = compare("E1 · validation split (teacher-forced) — GitHub CPU re-run vs official reference CSV",
                  load(VAL), load(REF), tol_abs=0.02, tol_rel=0.001)
    ok2 = compare("E2 · held-out demo split (zero-shot) — GitHub CPU re-run vs local GPU reproduction",
                  load(DEMO), LOCAL_DEMO_ZEROSHOT, tol_abs=0.05, tol_rel=0.005)
    # README's published zero-shot numbers (46.0 / 59.3 / r 0.59 / R² -4.94) refer to the
    # driven-finger mean; compute it here for convenience.
    demo = load(DEMO)
    driven = ["Thumb", "Index", "Middle"]
    mae = sum(fnum(demo[f]["mae"]) for f in driven) / 3.0
    rmse = sum(fnum(demo[f]["rmse"]) for f in driven) / 3.0
    r = sum(fnum(demo[f]["pearson_r"]) for f in driven) / 3.0
    r2 = sum(fnum(demo[f]["r2"]) for f in driven) / 3.0
    print(f"E2 driven-finger mean (Thumb/Index/Middle): MAE {mae:.2f}, RMSE {rmse:.2f}, Pearson r {r:.3f}, R² {r2:.2f}")
    print("README published zero-shot row: MAE 46.0, RMSE 59.3 (five-finger mean); r 0.59, R² −4.94 (driven-finger mean)")
    print()
    print("ALL CHECKS PASSED" if (ok1 and ok2) else "SOME CHECKS FAILED")
    sys.exit(0 if (ok1 and ok2) else 1)


if __name__ == "__main__":
    main()