"""Collect results/*/metrics.json into results/comparison.md and summary figures."""
from __future__ import annotations

import json
import shutil
from pathlib import Path

import matplotlib
import yaml

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
RES = ROOT / "results"
ORDER = ["B0_reconstructed_baseline", "E1_enhanced_input", "E2_night_aug", "E3_hires_640", "E4_enhanced_night_aug", "R1_improved"]


def f(x, d=3):
    return "n/a" if x is None or x != x else f"{x:.{d}f}"


def main() -> None:
    runs = {n: json.loads((RES / n / "metrics.json").read_text()) for n in ORDER if (RES / n / "metrics.json").exists()}
    cfgs = {n: yaml.safe_load((ROOT / "configs" / f"{n}.yaml").read_text()) for n in runs}
    L = ["# Results", "",
         "All numbers below are from the **reconstructed** dataset (see docs/DATASET_CARD.md) and are",
         "**not comparable like-for-like** with the 2025 paper's precision of 0.81, which used a",
         "different, unrecoverable dataset and an unreported protocol.", "",
         "Test split only. Confidence threshold chosen on the validation split (max pooled F1) and",
         "applied unchanged to test. P/R/F1 are pooled (micro) over all labelled rears; mAP is the mean",
         "of the two per-class APs. Brackets: 95% bootstrap CI over test images (500 resamples).", "",
         "| Model | Status | Input | Precision | Recall | F1 | mAP@0.5 | mAP@0.5:0.95 | thr | val mAP@0.5 |",
         "|---|---|---|---|---|---|---|---|---|---|"]
    def ci(r, k):
        a, b = r["ci95"][k]
        return f"{f(r[k], 2)} [{f(a, 2)}, {f(b, 2)}]"
    for n, r in runs.items():
        c = cfgs[n]
        st = c["status"].split(" (")[0]
        L.append(f"| `{n}` | {st} | {c['imgsz']} | {ci(r, 'precision')} | {ci(r, 'recall')} | "
                 f"{ci(r, 'f1')} | {ci(r, 'mAP50')} | {f(r['mAP50_95'], 2)} | {r['conf_thr']:.2f} | {f(r['val_mAP50'], 2)} |")
    L += ["", "`E3_hires_640` (640 px input) was not run to completion: about 4.5 min per epoch on the CPU used.", ""]
    sel = RES / "R1_improved" / "SELECTED_FROM.txt"
    if sel.exists():
        L += [f"`R1_improved` is `{sel.read_text().strip()}`, selected by validation mAP@0.5 (test not used for selection).", ""]
    L += ["## Rear-profile detection with classes merged (test)", "",
          "Measures whether vehicle rears are found at all, ignoring reflector status.", "",
          "| Model | Precision | Recall | F1 | mAP@0.5 | mAP@0.5:0.95 |", "|---|---|---|---|---|---|"]
    for n, r in runs.items():
        a = r["rear_profile_agnostic"]
        L.append(f"| `{n}` | {f(a['precision'])} | {f(a['recall'])} | {f(a['f1'])} | {f(a['mAP50'])} | {f(a['mAP50_95'])} |")
    pc_path = RES / "paired_comparison.json"
    if pc_path.exists():
        pc = json.loads(pc_path.read_text())
        L += ["", f"## Paired bootstrap difference vs `{pc['baseline']}` (test, 1,000 resamples)", "",
              "| Model | dF1 [95% CI] | P(dF1 <= 0) | dmAP@0.5 [95% CI] | P(dmAP <= 0) |", "|---|---|---|---|---|"]
        for n, d in pc["comparisons"].items():
            L.append(f"| `{n}` | {d['delta_f1']:+.3f} [{d['delta_f1_ci95'][0]:+.3f}, {d['delta_f1_ci95'][1]:+.3f}] | {d['p_f1_not_better']:.3f} | "
                     f"{d['delta_mAP50']:+.3f} [{d['delta_mAP50_ci95'][0]:+.3f}, {d['delta_mAP50_ci95'][1]:+.3f}] | {d['p_mAP50_not_better']:.3f} |")
    any_r = next(iter(runs.values()), None)
    if any_r:
        L += ["", f"Test split: {any_r['n_test_images']} images, {any_r['n_test_boxes']} labelled rear profiles.", ""]
    L += ["## Per class (test)", "", "| Model | Class | P | R | F1 | AP@0.5 | TP | FP | FN |", "|---|---|---|---|---|---|---|---|---|"]
    for n, r in runs.items():
        for cname, pc in r["per_class"].items():
            L.append(f"| `{n}` | {cname} | {f(pc['precision'])} | {f(pc['recall'])} | {f(pc['f1'])} | {f(pc['AP50'])} | {pc['TP']} | {pc['FP']} | {pc['FN']} |")
    for key, title in (("light", "lighting (mean image luma)"), ("vehicle", "vehicle type"), ("source", "source dataset")):
        L += ["", f"## Recall by {title} (test, class-aware)", ""]
        groups = sorted({g for r in runs.values() for g in r[f"recall_by_{key}"]})
        L.append("| Model | " + " | ".join(f"{g}" for g in groups) + " |")
        L.append("|---|" + "---|" * len(groups))
        for n, r in runs.items():
            d = r[f"recall_by_{key}"]
            L.append(f"| `{n}` | " + " | ".join(f"{f(d[g]['recall'], 2)} (n={d[g]['n']})" if g in d else "-" for g in groups) + " |")
    L += ["", "## False positives per test image at the chosen threshold, by lighting", ""]
    groups = sorted({g for r in runs.values() for g in r["false_pos_per_image_by_light"]})
    L.append("| Model | " + " | ".join(groups) + " |")
    L.append("|---|" + "---|" * len(groups))
    for n, r in runs.items():
        d = r["false_pos_per_image_by_light"]
        L.append(f"| `{n}` | " + " | ".join(f(d.get(g), 2) for g in groups) + " |")
    lf = ROOT / "audit" / "leakage_free_eval.json"
    if lf.exists():
        d = json.loads(lf.read_text())
        L += ["", "## Leak-filtered test results (audit correction)", "",
              f"{len(d['leaky_test_images'])} of 41 test images contain a vehicle that also appears in training "
              "(same vehicle in another frame or photo; see docs/TECHNICAL_REVIEW.md). These rows drop them. "
              "Thresholds are unchanged. **These are the figures to quote.**", "",
              "| Model | Subset | Images | Rears | Precision | Recall | F1 [95% CI] | mAP@0.5 |", "|---|---|---|---|---|---|---|---|"]
        for n, subs in d["results"].items():
            for sname in ("full_test", "leak_filtered", "no_dashcam"):
                r = subs[sname]
                L.append(f"| `{n}` | {sname} | {r['images']} | {r['rears']} | {f(r['precision'], 2)} | {f(r['recall'], 2)} | "
                         f"{f(r['f1'], 2)} [{f(r['ci95']['f1'][0], 2)}, {f(r['ci95']['f1'][1], 2)}] | {f(r['mAP50'], 2)} |")
        lp = ROOT / "audit" / "leakage_free_paired.json"
        if lp.exists():
            q = json.loads(lp.read_text())
            L += ["", f"Paired bootstrap vs `{q['baseline']}` on the leak-filtered subset ({q['n_images']} images):", "",
                  "| Model | dF1 [95% CI] | P(dF1 <= 0) |", "|---|---|---|"]
            for n, c in q["comparisons"].items():
                L.append(f"| `{n}` | {c['delta_f1']:+.3f} [{c['ci95'][0]:+.3f}, {c['ci95'][1]:+.3f}] | {c['p_not_better']:.3f} |")
    cp = ROOT / "audit" / "cue_probe.json"
    if cp.exists():
        d = json.loads(cp.read_text())
        L += ["", "## Does the model use the reflector / lamp cue? (counterfactual edits, val + test rears)", "",
              f"{sum(next(iter(d.values()))['original'].get(k, 0) for k in ('P->pred_present', 'P->pred_absent', 'P->missed'))} rears "
              f"labelled `present` and {sum(next(iter(d.values()))['original'].get(k, 0) for k in ('A->pred_present', 'A->pred_absent', 'A->missed'))} "
              "labelled `absent`. Each cell: predicted present / predicted absent / missed.", "",
              "| Model | present, original | present, lamps erased | present, random pixels erased (control) | present, grayscale | absent, original | absent, red lamps added | red lamps on empty background |",
              "|---|---|---|---|---|---|---|---|"]
        def cell(t, c):
            return f"{t.get(c + '->pred_present', 0)} / {t.get(c + '->pred_absent', 0)} / {t.get(c + '->missed', 0)}"
        for n, t in d.items():
            bg = t["red_blobs_on_background"]
            L.append(f"| `{n}` | {cell(t['original'], 'P')} | {cell(t['lamps_erased'], 'P')} | {cell(t['random_erased'], 'P')} | "
                     f"{cell(t['grayscale'], 'P')} | {cell(t['original'], 'A')} | {cell(t['lamps_added'], 'A')} | "
                     f"{sum(v for k, v in bg.items() if k != 'nothing')} of {t['n_background_patches']} |")
    sweep = RES / "darkness_sweep.json"
    if sweep.exists():
        s = json.loads(sweep.read_text())
        L += ["", "## Synthetic darkening sweep (re-run of the paper's Table 3)", "",
              "Exposure is a linear-light scaling of the test images with added sensor noise. It is **not** lux. "
              "This is the same transform used in E2/E4 training augmentation, so it favours those models; "
              "see the held-out degradation table below.", "",
              "| Model | exposure | stops darker | P | R | F1 | mAP@0.5 | mean conf of TPs |", "|---|---|---|---|---|---|---|---|"]
        for n, rows in s.items():
            for r in rows:
                L.append(f"| `{n}` | {r['exposure']:.4g} | {r['stops']:.0f} | {f(r['precision'])} | {f(r['recall'])} | {f(r['f1'])} | {f(r['mAP50'])} | {f(r['mean_tp_conf'])} |")
    hs = RES / "darkness_sweep_heldout.json"
    if hs.exists():
        s2 = json.loads(hs.read_text())
        L += ["", "## Darkening sweep with a held-out degradation (audit correction)", "",
              "Gamma-space scaling + Poisson shot noise + JPEG q60; not used in any training augmentation.", "",
              "| Model | " + " | ".join(f"{k} stops" for k in range(6)) + " |", "|---|" + "---|" * 6]
        for n, rows in s2.items():
            L.append(f"| `{n}` F1 | " + " | ".join(f(r["f1"], 2) for r in rows) + " |")
    (RES / "comparison.md").write_text("\n".join(L) + "\n", encoding="utf-8")

    # figures
    figs = RES / "figures"
    figs.mkdir(parents=True, exist_ok=True)
    for n in runs:
        for k in ("confusion_matrix", "pr_curve"):
            src = RES / n / f"{k}.png"
            if src.exists():
                shutil.copy(src, figs / f"{n}__{k}.png")
    if runs:
        fig, ax = plt.subplots(figsize=(7.5, 3.4))
        metrics = ["precision", "recall", "f1", "mAP50", "mAP50_95"]
        w = 0.8 / len(runs)
        for i, (n, r) in enumerate(runs.items()):
            ax.bar([j + i * w for j in range(len(metrics))], [r[m] for m in metrics], w, label=n)
        ax.set_xticks([j + 0.4 - w / 2 for j in range(len(metrics))], ["precision", "recall", "F1", "mAP@0.5", "mAP@0.5:0.95"])
        ax.set_ylim(0, 1)
        ax.legend(fontsize=7, ncol=2)
        ax.set_title("Test-split metrics, reconstructed dataset", fontsize=10)
        ax.grid(axis="y", alpha=0.3)
        fig.tight_layout()
        fig.savefig(figs / "model_comparison.png", dpi=150)
    print("wrote", RES / "comparison.md")


# ---------------------------------------------------------------------------------------------
# Generated blocks in README.md and docs/MODEL_CARD.md (between <!-- results:start/end --> markers)

def results_block() -> str:
    rows = ["| Model | Status | Precision | Recall | F1 [95% CI] | mAP@0.5 | mAP@0.5:0.95 |",
            "|---|---|---|---|---|---|---|",
            "| 2025 paper, RVCE subset | ORIGINAL, UNVERIFIED | 0.81 | not reported | not reported | not reported | not reported |"]
    n = None
    for m in ["B0_reconstructed_baseline", "E1_enhanced_input", "E2_night_aug", "E4_enhanced_night_aug"]:
        p = RES / m / "metrics.json"
        if not p.exists():
            continue
        r = json.loads(p.read_text())
        n = r
        st = yaml.safe_load((ROOT / "configs" / f"{m}.yaml").read_text())["status"].split(" (")[0]
        sel = (RES / "R1_improved" / "SELECTED_FROM.txt")
        tag = " (= `R1_improved`)" if sel.exists() and sel.read_text().strip() == m else ""
        lo, hi = r["ci95"]["f1"]
        rows.append(f"| `{m}`{tag} | {st} | {r['precision']:.2f} | {r['recall']:.2f} | {r['f1']:.2f} [{lo:.2f}, {hi:.2f}] | "
                    f"{r['mAP50']:.2f} | {r['mAP50_95']:.2f} |")
    if n:
        rows += ["", f"Held-out test split: {n['n_test_images']} images, {n['n_test_boxes']} labelled rears, grouped so that no "
                 "vehicle or scene in it appears in training. Thresholds and the choice of `R1_improved` use the validation "
                 "split only. The 2025 row comes from different, unrecoverable data and protocol."]
    return "\n".join(rows)


def fill(path: Path, block: str) -> None:
    s = path.read_text(encoding="utf-8")
    a, b = "<!-- results:start -->", "<!-- results:end -->"
    if a in s and b in s:
        s = s[: s.index(a) + len(a)] + "\n" + block + "\n" + s[s.index(b):]
        path.write_text(s, encoding="utf-8")
        print("filled", path)


if __name__ == "__main__":
    main()
    blk = results_block()
    fill(ROOT / "README.md", blk)
    fill(ROOT / "docs" / "MODEL_CARD.md", blk)
