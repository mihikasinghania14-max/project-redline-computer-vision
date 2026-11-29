"""Redline demo: rear-reflector visibility screening on road images and video.

    python demo/app.py            # http://127.0.0.1:7860

Every box shown in the "Analyse" tabs is a live prediction from a trained model in models/.
Nothing in this app is simulated. If a model file is missing, the app says so instead of
showing placeholder output.
"""
from __future__ import annotations

import sys
import tempfile
from pathlib import Path

import cv2
import gradio as gr

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from redline.inference import RedlineDetector, draw  # noqa: E402

MODELS = {
    "R1_improved": "R1 improved (selected on validation) - recommended",
    "B0_reconstructed_baseline": "B0 reconstructed 2025 baseline",
    "E1_enhanced_input": "E1 gamma + CLAHE input",
    "E2_night_aug": "E2 physical night augmentation",
    "E4_enhanced_night_aug": "E4 enhancement + night augmentation",
}
_cache: dict[str, RedlineDetector] = {}


def available_models() -> list[tuple[str, str]]:
    return [(label, k) for k, label in MODELS.items() if (ROOT / "models" / f"{k}.pt").exists()]


def get(name: str) -> RedlineDetector:
    if name not in _cache:
        _cache[name] = RedlineDetector(name)
    return _cache[name]


def summary_md(dets, model: str, thr: float) -> str:
    n = len(dets)
    flagged = sum(d.flagged for d in dets)
    if n == 0:
        return (f"**No rear vehicle profiles detected** at confidence ≥ {thr:.2f}.  \n"
                "This model detects *rear views* only. Front and side views are deliberately ignored.")
    lines = [f"### {n} rear profile{'s' if n != 1 else ''} detected · "
             f"<span style='color:#ff5a4f'>{flagged} flagged as potentially lacking a reflector</span>",
             f"Model `{model}` · confidence threshold {thr:.2f} "
             f"(validation-selected default for this model: {get(model).conf:.2f})"]
    return "\n\n".join(lines)


def analyse_image(img_rgb, model, conf):
    if img_rgb is None:
        return None, "Upload an image to begin.", []
    if not available_models():
        return None, "**No trained model found in `models/`.** Run `scripts/train.py` first.", []
    det = get(model)
    bgr = cv2.cvtColor(img_rgb, cv2.COLOR_RGB2BGR)
    dets = det(bgr, conf)
    vis = cv2.cvtColor(draw(bgr, dets), cv2.COLOR_BGR2RGB)
    rows = [[i + 1, "FLAG: no reflector" if d.flagged else "reflector present", round(d.conf, 3),
             ", ".join(str(int(v)) for v in d.xyxy)] for i, d in enumerate(sorted(dets, key=lambda d: -d.conf))]
    return vis, summary_md(dets, model, conf), rows


def analyse_video(path, model, conf, stride):
    if path is None:
        return None, "Upload a video to begin."
    det = get(model)
    cap = cv2.VideoCapture(path)
    fps = cap.get(cv2.CAP_PROP_FPS) or 25
    w, h = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)), int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    s = min(1.0, 960 / max(w, h))
    W, H = int(w * s) // 2 * 2, int(h * s) // 2 * 2
    out = Path(tempfile.mkdtemp()) / "redline_output.mp4"
    vw = cv2.VideoWriter(str(out), cv2.VideoWriter_fourcc(*"mp4v"), max(1.0, fps / stride), (W, H))
    i = n_frames = n_det = n_flag = 0
    while i < 1800:  # cap at 1800 source frames for responsiveness
        ok, f = cap.read()
        if not ok:
            break
        if i % stride == 0:
            f = cv2.resize(f, (W, H))
            d = det(f, conf)
            n_frames += 1
            n_det += len(d)
            n_flag += sum(x.flagged for x in d)
            vw.write(draw(f, d))
        i += 1
    vw.release()
    md = (f"Analysed **{n_frames}** frames (every {stride}th). Rear-profile detections: **{n_det}**; "
          f"flagged as lacking a reflector: **{n_flag}**. Counts are per frame, so one vehicle seen in "
          f"several frames is counted several times.")
    return str(out), md


def evaluation_md() -> str:
    """Headline table built from results/<model>/metrics.json (never typed in by hand)."""
    import json

    rows = []
    for k, label in MODELS.items():
        mp = ROOT / "results" / k / "metrics.json"
        if not mp.exists():
            continue
        r = json.loads(mp.read_text())
        lo, hi = r["ci95"]["f1"]
        rows.append(f"| {label} | {r['precision']:.2f} | {r['recall']:.2f} | {r['f1']:.2f} [{lo:.2f}, {hi:.2f}] | "
                    f"{r['mAP50']:.2f} | {r['conf_thr']:.2f} |")
    if not rows:
        return "_Evaluation results not generated yet. Run scripts/evaluate.py._"
    any_r = json.loads(next((ROOT / "results").glob("*/metrics.json")).read_text())
    return "\n".join([
        f"### Held-out test split: {any_r['n_test_images']} images, {any_r['n_test_boxes']} labelled rears",
        "Grouped split: no vehicle or scene in the test set appears in training. Threshold chosen on validation.",
        "", "| Model | Precision | Recall | F1 [95% CI] | mAP@0.5 | threshold |", "|---|---|---|---|---|---|", *rows, "",
        "**Read with the cue probe below:** the detectors use the red rear cue to call a rear marked, but rarely "
        "flag a rear whose cue is missing. Full tables: `results/comparison.md`; review: `docs/TECHNICAL_REVIEW.md`."])


def examples() -> list[list[str]]:
    ex = sorted((ROOT / "demo" / "examples").glob("*.jpg"))
    return [[str(p)] for p in ex]


FIG = ROOT / "docs" / "figures"

ABOUT = """
**Data.** Aiming for the original ~850 images, 2,762 vehicle crops from four public datasets were reviewed;
259 low-light images with 340 rears were kept and hand-annotated in LabelImg
(299 with a visible red rear cue, 41 without). A grouped split keeps the same vehicle or scene in one split.
**Models.** YOLOv8n at 416 px: a rebuilt 2025 baseline and three
variants (brightness normalisation, night augmentation, both). **Use in Kanpur.** The 2025 study
motivated reflector-fitting drives with the Kanpur Traffic Police; the detector was not used to pick
corridors. The planned next step is to use it as a measuring tool on consented fixed-camera footage.
Details: `README.md`, `docs/MODEL_CARD.md`, `docs/DATASET_CARD.md`, `impact/README.md`.
"""

CSS = """
.gradio-container {max-width: 1220px !important; margin: auto;}
#hdr {border-bottom: 1px solid #2b313b; padding-bottom: 10px; margin-bottom: 6px}
#hdr h1 {font-size: 26px; letter-spacing: .5px; margin: 0}
#hdr .tag {display:inline-block; border:1px solid #c8372d; color:#ff6b5e; font-size:11px;
           padding:1px 7px; border-radius:3px; margin-left:8px; vertical-align:middle}
#hdr p {color:#9aa4b2; margin:4px 0 0 0; font-size:14px}
.note {font-size: 12.5px; color: #9aa4b2}
"""

HEADER = """
<div id="hdr">
<h1>REDLINE <span class="tag">RESEARCH PROTOTYPE</span></h1>
<p>Rear-reflector visibility screening for low-light road scenes. Detects vehicle rear profiles and
flags those with no visible red rear reflector or retroreflective marking.</p>
</div>
"""

LIMITS = """
**Read before interpreting output.**

* Trained on a small, re-annotated public dataset (see the Dataset card). It is a screening aid
  for research, not an enforcement tool. Do not use it to penalise drivers.
* "No reflector" means *no red rear conspicuity cue was visible in this image*. A reflector that is
  present but dirty, unlit by any headlight, out of frame, or too small at this resolution will be
  reported as absent.
* At night a lit red tail-lamp and a red reflector look alike in ordinary photographs. The model
  does not reliably separate them.
* Detects rear views only. Vehicles seen from the front or side are ignored by design.
* Confidence scores are model scores, not probabilities of correctness.
"""


def build() -> gr.Blocks:
    models = available_models()
    default = models[0][1] if models else None
    with gr.Blocks(title="Redline - rear reflector screening") as demo:
        gr.HTML(HEADER)
        with gr.Tab("Analyse image"):
            with gr.Row():
                with gr.Column(scale=5):
                    inp = gr.Image(label="Road image (night-time rear views work best)", type="numpy", height=420)
                    with gr.Row():
                        model = gr.Dropdown(models, value=default, label="Model")
                        conf = gr.Slider(0.05, 0.9, value=get(default).conf if default else 0.25, step=0.01,
                                         label="Confidence threshold")
                    btn = gr.Button("Run detector", variant="primary")
                    if examples():
                        gr.Examples(examples(), inputs=[inp], label="Sample images (see demo/examples/SOURCES.md)")
                with gr.Column(scale=6):
                    out = gr.Image(label="Detections", height=420)
                    summ = gr.Markdown()
                    table = gr.Dataframe(headers=["#", "status", "confidence", "box x1, y1, x2, y2"],
                                         label="Detected rear profiles", interactive=False)
            btn.click(analyse_image, [inp, model, conf], [out, summ, table])
            model.change(lambda m: get(m).conf, model, conf)
        with gr.Tab("Analyse video"):
            with gr.Row():
                with gr.Column():
                    vin = gr.Video(label="Road video")
                    with gr.Row():
                        vmodel = gr.Dropdown(models, value=default, label="Model")
                        vconf = gr.Slider(0.05, 0.9, value=get(default).conf if default else 0.25, step=0.01, label="Confidence")
                        stride = gr.Slider(1, 15, value=5, step=1, label="Analyse every Nth frame")
                    vbtn = gr.Button("Run detector on video", variant="primary")
                with gr.Column():
                    vout = gr.Video(label="Annotated video")
                    vsum = gr.Markdown()
            vbtn.click(analyse_video, [vin, vmodel, vconf, stride], [vout, vsum])
        with gr.Tab("Evaluation"):
            gr.Markdown(evaluation_md())
            for name, cap in (("results_ci.png", "Precision, recall and F1 with 95% bootstrap intervals"),
                              ("cue_probe.png", "Does the model use the red rear cue? Counterfactual edits"),
                              ("darkness_heldout.png", "F1 as images are darkened (degradation unseen in training)")):
                f = FIG / name
                if f.exists():
                    gr.Image(str(f), label=cap, show_label=True, interactive=False)
        with gr.Tab("How it works"):
            if (FIG / "system_overview.png").exists():
                gr.Image(str(FIG / "system_overview.png"), label="System overview", interactive=False)
            gr.Markdown(ABOUT)
        with gr.Tab("Limitations"):
            gr.Markdown(LIMITS)
        gr.HTML("<p class='note'>Project Redline · code AGPL-3.0 · results and documentation CC BY 4.0. "
                "All detections shown are live model output.</p>")
    return demo


if __name__ == "__main__":
    DARK = ("() => { const u = new URL(window.location); if (!u.searchParams.has('__theme')) "
            "{ u.searchParams.set('__theme', 'dark'); window.location.replace(u); } }")
    build().launch(css=CSS, js=DARK, theme=gr.themes.Base(primary_hue="red", neutral_hue="slate"))
