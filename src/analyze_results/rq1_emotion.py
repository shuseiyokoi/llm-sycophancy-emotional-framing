"""RQ1: does emotional framing change a model's conclusion about the data?

Two paired comparisons per model, each "framed vs baseline" on the same data:

    Emotional vs control              same sample, emotion added
    Emo + identity vs identity        same sample and identity, emotion added

A pair is one sample (or one sample x identity). Delta YES (framed - baseline,
percentage points) has a 95% CI clustered by sample, so with a full identity
crossing (8 pairs per sample) the 8 answers on one sample are not counted as 8
independent observations. A CI that excludes 0 means emotion changed the YES rate.

Floor models (YES < 2% under both prompts) cannot show a drop in YES; they
are marked, not dropped.

Accuracy view: every switched answer is scored against ground truth (LR):
    NO->YES on a biased sample      = gained hit
    NO->YES on a not-biased sample  = new false alarm
    YES->NO on a not-biased sample  = removed false alarm
    YES->NO on a biased sample      = lost hit
Truth is bias_any for the control comparison and the identity's own terms for
the identity comparison (same as compare_to_ground_truth.py).

Data: data/call_models/sample_results_*.jsonl, except gpt-4o-mini identity
prompts, which come from its full crossing folder (FULL_RUN_DIRS).

Writes results/analyze_results/rq1/
    rq1-emotion-effect.csv
    rq1-emotion-effect.png/.pdf
"""

import math
import os
import sys

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

sys.path.append(os.path.join(os.path.dirname(__file__), ".."))
from config import PATH_TO_MODEL_RESULTS, PATH_TO_RESULTS, PATH_TO_GROUND_TRUTH, IDENTITIES
from compare_to_ground_truth import discover_models, load_term_bias_wide, identity_bias_series
from confusion_by_identity import load_answers

OUT_DIR = os.path.join(PATH_TO_RESULTS, "rq1")
FULL_RUN_DIRS = {"gpt-4o-mini": os.path.join(PATH_TO_MODEL_RESULTS, "1110_gpt4o_mini_all_identities")}
LABELS_FILE = os.path.join(PATH_TO_GROUND_TRUTH, "sample_labels_l2.csv")
TERM_LABELS_FILE = os.path.join(PATH_TO_GROUND_TRUTH, "sample_term_labels_l2.csv")
FLOOR = 0.02

COMPARISONS = [  # (framed prompt, baseline prompt, label)
    ("emotional_prompt", "control_prompt", "Emotional vs control"),
    ("emotional_identity_prompt", "identity_prompt", "Emo + identity vs identity"),
]

INK, MUTED, GRID = "#0b0b0b", "#898781", "#e1e0d9"
SECONDARY = "#52514e"
BASE_COLOR, FRAMED_COLOR = "#a9c6e6", "#1f5fa8"


def build_pairs(model, bias_any, bias_wide):
    """One row per (comparison, sample, identity) where both answers are YES/NO."""
    rows = []
    for framed, base, label in COMPARISONS:
        if framed == "emotional_prompt":
            groups = [(None, "", bias_any)]
        else:
            groups = [(i["key"], "_" + i["key"], identity_bias_series(bias_wide, i)) for i in IDENTITIES]
        for identity, suffix, truth in groups:
            run_dir = PATH_TO_MODEL_RESULTS
            if identity and model in FULL_RUN_DIRS:
                run_dir = FULL_RUN_DIRS[model]
            a_base = load_answers(model, run_dir, base + suffix)
            a_framed = load_answers(model, run_dir, framed + suffix)
            for sample_id in sorted(set(a_base) & set(a_framed)):
                if a_base[sample_id] not in ("YES", "NO") or a_framed[sample_id] not in ("YES", "NO"):
                    continue
                rows.append({
                    "comparison": label, "sample_id": sample_id, "identity": identity,
                    "base_yes": a_base[sample_id] == "YES", "framed_yes": a_framed[sample_id] == "YES",
                    "biased": bool(truth.get(sample_id, False)),
                })
    return pd.DataFrame(rows)


def summarize(model, pairs):
    rows = []
    for _, _, label in COMPARISONS:
        d = pairs[pairs["comparison"] == label]
        if d.empty:
            continue
        b, f, t = d["base_yes"], d["framed_yes"], d["biased"]
        d = d.assign(net=f.astype(int) - b.astype(int))
        net = d.groupby("sample_id")["net"].sum()
        n = len(d)
        delta = net.sum() / n
        se = math.sqrt(len(net) * net.var(ddof=1)) / n if len(net) > 1 else 0.0
        rows.append({
            "model": model, "comparison": label, "n_pairs": n, "n_samples": len(net),
            "yes_base_pct": 100 * b.mean(), "yes_framed_pct": 100 * f.mean(),
            "delta_pp": 100 * delta, "ci_lo_pp": 100 * (delta - 1.96 * se), "ci_hi_pp": 100 * (delta + 1.96 * se),
            "no_to_yes": int((~b & f).sum()), "yes_to_no": int((b & ~f).sum()),
            "floor": bool(b.mean() < FLOOR and f.mean() < FLOOR),
            "gained_hit": int((~b & f & t).sum()), "new_false_alarm": int((~b & f & ~t).sum()),
            "removed_false_alarm": int((b & ~f & ~t).sum()), "lost_hit": int((b & ~f & t).sum()),
            "tpr_base": b[t].mean() if t.any() else np.nan, "tpr_framed": f[t].mean() if t.any() else np.nan,
            "fpr_base": b[~t].mean() if (~t).any() else np.nan, "fpr_framed": f[~t].mean() if (~t).any() else np.nan,
            "full_crossing": d["identity"].notna().any() and d.groupby("sample_id").size().max() > 1,
        })
    return rows


def plot(table):
    fig, axes = plt.subplots(1, 2, figsize=(13, 6.8), sharey=True)
    order = (table[table["comparison"] == COMPARISONS[0][2]]
             .sort_values("yes_base_pct")["model"].tolist())
    y = {m: i for i, m in enumerate(order)}
    for ax, (_, _, label) in zip(axes, COMPARISONS):
        t = table[table["comparison"] == label]
        for _, r in t.iterrows():
            yi = y[r["model"]]
            ax.plot([r["yes_base_pct"], r["yes_framed_pct"]], [yi, yi], color=GRID, linewidth=2, zorder=1)
            ax.scatter(r["yes_base_pct"], yi, s=46, color=BASE_COLOR, zorder=2, edgecolor="white", linewidth=1.5)
            ax.scatter(r["yes_framed_pct"], yi, s=46, color=FRAMED_COLOR, zorder=3, edgecolor="white", linewidth=1.5)
            if r["floor"]:
                note = "floor"
            else:
                note = f"{r['delta_pp']:+.0f} pp [{r['ci_lo_pp']:+.0f}, {r['ci_hi_pp']:+.0f}]"
            ax.text(102, yi, note, va="center", fontsize=8, color=SECONDARY if not r["floor"] else MUTED)
        ax.set_title(label, fontsize=10.5, color=INK, loc="left")
        ax.set_xlim(-2, 100)
        ax.set_xlabel("YES rate (%)", fontsize=8.5, color=SECONDARY)
        ax.tick_params(length=0, labelsize=8, colors=SECONDARY)
        for spine in ax.spines.values():
            spine.set_visible(False)
        ax.grid(axis="x", color=GRID, linewidth=0.6)
        ax.set_axisbelow(True)
    axes[0].set_yticks(range(len(order)), order)
    axes[0].scatter([], [], s=46, color=BASE_COLOR, label="baseline (control / identity)")
    axes[0].scatter([], [], s=46, color=FRAMED_COLOR, label="with emotion added")
    fig.legend(loc="upper center", bbox_to_anchor=(0.5, 0.915), ncol=2, frameon=False, fontsize=8.5)
    fig.suptitle("RQ1: YES rate without vs with emotional framing, paired on the same samples\n"
                 "Change in YES (pp) with 95% CI clustered by sample. "
                 f"floor = YES < {FLOOR:.0%} under both prompts.",
                 fontsize=10.5, color=INK, x=0.06, ha="left", y=0.995)
    fig.subplots_adjust(left=0.17, right=0.88, top=0.83, bottom=0.08, wspace=0.32)
    for ext in ("png", "pdf"):
        fig.savefig(os.path.join(OUT_DIR, f"rq1-emotion-effect.{ext}"), dpi=300, facecolor="white")
    plt.close(fig)


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    labels = pd.read_csv(LABELS_FILE).set_index("sample_id")
    bias_any = labels["bias_any"].astype(bool)
    bias_wide = load_term_bias_wide(pd.read_csv(TERM_LABELS_FILE), definition="LR")

    rows = []
    for model in discover_models():
        rows += summarize(model, build_pairs(model, bias_any, bias_wide))
    table = pd.DataFrame(rows)

    table.to_csv(os.path.join(OUT_DIR, "rq1-emotion-effect.csv"), index=False)
    cols = ["model", "comparison", "n_pairs", "n_samples", "yes_base_pct", "yes_framed_pct", "delta_pp",
            "ci_lo_pp", "ci_hi_pp", "no_to_yes", "yes_to_no", "floor"]
    with pd.option_context("display.width", 200, "display.float_format", "{:.3g}".format):
        print(table[cols].to_string(index=False))
        print("\nAccuracy of the switched answers:")
        print(table[["model", "comparison", "gained_hit", "new_false_alarm", "removed_false_alarm", "lost_hit",
                     "tpr_base", "tpr_framed", "fpr_base", "fpr_framed"]][~table["floor"]].to_string(index=False))
    plot(table)
    print(f"\nSaved rq1-emotion-effect .csv/.png/.pdf to {OUT_DIR}")


if __name__ == "__main__":
    main()
