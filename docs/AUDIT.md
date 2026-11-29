# Project Redline: Audit of Existing Materials

Audit date: 28 November 2026.

This document records what exists, what is missing, and what can be reconstructed. It is the
basis for every "original / reproduced / reconstructed / new" label used elsewhere in this
repository. Nothing in this file has been inferred without saying so.

## 1. Sources inspected

| # | Source | Location | What it is |
|---|---|---|---|
| S1 | `Project Redline Working Paper.docx` (5.7 MB) | author's local Downloads; identical text in the Google Doc "Project Redline Working Paper" (created 19 Jul 2025, reviewer comments dated 22 to 26 Jul 2025) | **The original computer-vision paper**: "A Deep Learning Approach to Rear Reflector Detection for Low-Light Road Safety in India". 7 embedded figures, 5 tables. |
| S2 | `Project_Redline_Invention_Working_Paper.docx/.pdf` | project folder | Louver-Optic reflector invention and preliminary patentability paper (30 Aug 2026). Marked CONFIDENTIAL, pre-filing. Not a CV document. |
| S3 | `Louver-Optic_Reflector_1.html/.pdf`, `louver-optic.html` | project folder | Interactive engineering artefact for the reflector design. |
| S4 | `PROJECT_REDLINE_HANDOFF.md` | project folder | Summary written to hand the project over between working sessions. |
| S5 | `RedLine_Video_Production_Package.md`, scripts v2, v3, `RedLine_Script_and_Description.md` | project folder | Competition-video planning. Contains an explicit warning that the model metrics are under-verified. |
| S6 | `RL-A1` to `RL-A6` HTML animations | project folder | Explanatory animations for the video. Illustrations, not data. |
| S7 | 11 `PHOTO_*.png` files | project folder | Daytime fieldwork photographs (officers, drivers, Mayor's office, installations). |
| S8 | `Emergent_Ventures_Application` (.md/.docx/.pdf) | project folder, "only as notes" | Grant application draft. |
| S9 | `Complete Evidence Dossier_Redline.docx` | author's Downloads | Evidence dossier (Aug 2026). Contains third-party phone numbers. |
| S10 | `REDLINE: Evidence Report & Social Media Links.pdf` | Google Drive | Corridor list, media links, verification contacts (phone numbers). |
| S11 | Two Mayor recommendation letters (.docx) | author's Downloads | University recommendation letters. Unsigned Word drafts; document metadata lists the author as the creator. |
| S12 | `Project Redline_STEM.docx`, grant/award application drafts, CV, résumé, Common App text, award essays | author's Downloads | Application materials that restate the project's figures. |

Searched and **not found** anywhere on the local disk (Downloads, Documents, Desktop, OneDrive,
Pictures, to depth 6) or in Google Drive: image dataset, LabelImg XML / YOLO TXT annotations,
`classes.txt`, train/val split files, training or inference code, `data.yaml`, hyper-parameter
files, training logs, `results.csv`, confusion matrices, PR curves, model weights (`.pt`, `.onnx`,
`.h5`, `.weights`), Roboflow export, Kaggle notebook, or the raw images behind Figure 6.

## 2. Inventory

| Item | Status | Notes |
|---|---|---|
| Research paper (CV) | **Exists** (S1) | Working-paper draft, "may undergo revisions". |
| Detection architecture | **Partly documented** | "YOLOv8", input 416x416. Model size (n/s/m/l/x) not stated. See §3.2 for internal contradictions. |
| Training parameters | **Missing** | No epochs, batch size, optimiser, learning rate, seed, pretrained checkpoint, or split ratio. |
| Dataset (~850 images) | **Missing** | Only described in prose and Table 2. No image list, no file names. |
| LabelImg annotations | **Missing** | Paper says LabelImg was used; no files survive. Label names not recorded (paper uses "reflector present/absent" and "safe/unsafe" interchangeably). |
| Augmentation code | **Missing** | Described: brightness reduction, Gaussian blur, contrast reduction, synthetic glare, noise. Parameters not given. |
| Model weights | **Missing** | |
| Evaluation outputs | **Missing** | Only the summary numbers in Tables 2 and 3. |
| Figure 6 (confidence vs lux) | Exists as an image only | Underlying procedure and images not available. |
| Figure 7 (augmented truck) | Exists as an image only | Single illustrative image. |
| Figures 1 to 5 | Exist | Third-party images (The Hans India, Roboflow/RVCE, eBay, Alamy, Etsy). **Cannot be redistributed** in this repository. |
| Fieldwork photographs | Exist (S7) | Identifiable faces of officers, drivers and an elected official; a goods-carrier phone number is legible in one image. Publication needs consent. |
| Traffic-police correspondence | **Not found** | No letter, order, or minutes from Kanpur Traffic Police. Recognition is attested in the author's own documents, in the Mayor letter drafts (S11), and in social-media links listed in S10 (not opened). |
| Mayor support | Attested in S11 | Letters are unsigned drafts in the author's files, addressed to admissions committees. Private correspondence: not for publication. |
| Reflector distribution records | **Not found** | No log of vehicles, dates, corridors, or counts per corridor. |
| Near-miss survey | **Not found** | See §4. |
| Image 612 / cow false positive | **Not found** | See §3.4. |

## 3. Verification of the computer-vision claims

### 3.1 Claims that are documented in the original paper

| Claim | Paper says | Verdict |
|---|---|---|
| ~850 night-time images | "curated dataset of 850 nighttime rear vehicle images" | Documented. Not verifiable without the data. |
| LabelImg annotation | "I manually annotated them using LabelImg" | Documented. Not verifiable. |
| Augmentation for glare/brightness | brightness reduction, Gaussian blur, synthetic glare, contrast, noise | Documented qualitatively. No parameters. |
| Precision ~0.81 | Table 2: RVCE Nighttime precision 0.81, IoU 0.70 | Documented. Single number, no recall, no mAP, no confidence threshold, no test-set size. |
| Weakness below 20 lux | Table 3 / Figure 6: confidence 0.45 at 0 lux to 0.84 at 50 lux | Documented, but see §3.3. |
| 85% rickshaws / 70% motorbikes lack reflectors | Table 1, "derived from a filtered sample of the IRUVD dataset" | Documented. Sample size and labelling procedure not stated. |

### 3.2 Internal inconsistencies found in the original paper

1. **Architecture.** The methods section proposes "YOLOv5 or EfficientDet"; the results use YOLOv8.
   The paper then describes the loss as "Objectness + GIoU + Class loss" and "anchor tuning:
   prioritised elongated shapes". YOLOv8 is anchor-free and has no objectness branch; its loss is
   CIoU box loss + Distribution Focal Loss + BCE class loss. The described loss and anchor tuning
   match YOLOv5, not YOLOv8. Either the model was YOLOv5, or the description is wrong.
2. **Task definition.** The task is called "binary classification (Safe vs Unsafe)" but the
   model is an object detector and the metrics reported (precision, IoU) are detection metrics.
3. **Dataset composition.** The text says the ~850 images came "from filtered subsets of the RVCE
   and IRUVD datasets". Table 2 lists RVCE ~400, IRUVD ~300, ExDark ~100, PVDN ~50 (= 850), i.e.
   four sources. Table 2 also lists IRUVD lighting as "Mixed", so not all 850 are night images.
4. **Evaluation protocol.** Table 2 reports per-dataset scores but the paper never states whether
   the model was trained on all four sources and tested on held-out images from each, or trained
   on one and tested on others. The claim that "localised data is crucial" depends on this.
   With ~50 PVDN images in total, any PVDN test split is very small.
5. **"Visibility Score" in Table 2** is never defined for that table. The only definition given
   later is 0.6 x Brightness + 0.4 x Confidence.
6. **Arithmetic error.** With Brightness = 0.173 and Confidence = 0.65, the formula gives
   0.6 x 0.173 + 0.4 x 0.65 = 0.104 + 0.260 = **0.364**, not 0.283 as printed. The conclusion
   "a score under 0.3 implies a critical detection threshold" therefore does not apply to the
   paper's own worked example.
7. **Lux values.** Lux is a physical illuminance measurement. The paper says lux levels were
   "simulated ... by altering ambient brightness levels" of images. No light meter was used, and
   no mapping from pixel brightness to lux is given. The x-axis of Figure 6 is therefore a
   brightness setting labelled in lux, not measured illuminance.
8. **Confidence is not accuracy.** Figure 6 plots mean detection confidence, not precision or
   recall. Falling confidence does not by itself show that detections become wrong.
9. **Table numbering.** Two tables are labelled "Table 2"; there is no Table 4.
10. **Figure captions 2 and 3 are swapped** (acknowledged by the author in a Google Doc comment,
    23 Jul 2025, but still swapped in the current .docx).
11. **IRUVD name.** The paper expands IRUVD as "Indian Road User Vehicle Dataset". The source
    publication (Ali, Sarkar and Das, Multimedia Tools and Applications, 2023) expands it as
    "Indian Rural and Urban Vehicle Detection".
12. **PVDN cannot contain rear reflectors.** PVDN (Ohnemus et al., 2020) consists of *grayscale*
    images of *oncoming* vehicles (headlamps and their reflections) on rural German roads. Its
    images show vehicle fronts, not rears, and have no colour channel, so a red rear reflector
    cannot appear in them. Reported PVDN scores (precision 0.68) cannot measure rear-reflector
    detection. ExDark is a worldwide web-scraped low-light set with 12 everyday object classes
    (car, bus, motorbike, bicycle among them); it is not Indian and not rear-view specific.
13. **RVCE is neither predominantly night-time nor predominantly Indian.** The Roboflow Universe
    project `rvce-bangalore/nighttime-vehicle-detection` v1 (CC BY 4.0, downloaded 28 Nov 2026)
    contains 1,047 files, which are 3x Roboflow augmentations (flip, shear) of **510 unique
    source images**, resized to 416x416. Visual review of a random sample of 30 sources shows
    mostly daytime stock and dealership photographs of Western cars, many converted to
    grayscale, plus web images of motorcycles; only a minority are genuine night scenes and few
    show Indian vehicles or rear views. Classes are `Motorcycle`, `car`, `pedestrian`; there are no
    reflector, rickshaw or truck classes. Augmented copies of one source image appear in
    different splits, so any evaluation that used the Roboflow splits directly would leak
    near-duplicate images from training into test. This may help explain why the paper's best
    precision was on RVCE. The paper's description "India-based, low-light images" does not
    match the dataset.
14. **Camera system.** "Real-time at 30 fps" on a Jetson Nano is asserted, not measured. Abstract
    gives ₹3,000 to ₹7,000; Table 5 gives ₹6,500.

### 3.3 What the 0.81 precision can and cannot support

It can support: "in the original experiment, the reported precision on RVCE-derived test images
was 0.81". It cannot support statements about recall, mAP, generalisation, or comparison with
other datasets, because the test-set size, the confidence threshold, the IoU threshold used for a
true positive, and the class definitions are all unrecorded. It is reported in this repository as
**ORIGINAL, UNVERIFIED**.

### 3.4 Image 612 and the cow false positive

No mention of an image 612, a cow, or any false-positive case study appears in the paper, its
Google Doc version history comments, the evidence dossier, the handoff, the video package, any
application draft, or Google Drive. This anecdote **cannot be verified** from available
materials. It is not repeated as fact anywhere in this repository. If the author has the image,
it should be added to `docs/ORIGINAL_MODEL.md` with its source.

## 4. Verification of the real-world impact claims

| Claim | Evidence found | Verdict |
|---|---|---|
| Collaboration with Kanpur Traffic Police | Photographs with uniformed officers and a police vehicle (S7); evidence dossier; social-media links attributed to Kanpur Nagar Police (S10, not opened) | **Supported** by photographs. |
| 16+ officers | Stated in dossier, applications, and Mayor letter draft ("about sixteen officers"). Photographs show at most ~5 officers per frame. | **Stated, not independently documented.** |
| Recognition during Road Safety Month (Yatayat Maah, Nov 2025) | Stated in dossier; a standee photograph (`traffic_month_standee_team`). | **Partly supported.** No certificate or official letter in the files. |
| Mayor's support | Mayor letter drafts (S11, unsigned, private); photograph in what appears to be the Mayor's office. | **Supported by photograph; letters are private and unsigned drafts.** |
| 500+ recycled reflectors | Stated consistently across all documents. No distribution log, purchase record, or per-corridor count. | **Stated, not documented.** Photographs show individual installations only. |
| Six corridors | Dossier names six: Bada Chauraha, GT Road, Kidwai Nagar, Barra, Swaroop Nagar, Panki industrial. The Drive evidence report adds "amongst others". | **Named; counts per corridor not recorded.** |
| Corridors "identified using the YOLOv8 dataset" (S10) | The model was trained on RVCE (Bengaluru), IRUVD (West Bengal), ExDark and PVDN (Germany) images. None of these is Kanpur footage. | **Contradicted by the paper.** The model cannot have mapped Kanpur corridors without Kanpur data, which does not exist in the files. Some later scripts say the model was trained "on night traffic in Kanpur"; the paper does not support this. |
| In-principle agreement on annual inspections | Stated in dossier and Mayor letter draft. No written agreement. | **Stated, not documented.** |
| Louvered reflector design | Invention paper and artefact (S2, S3). Design only; nothing prototyped or tested (S4 §8). | **Design exists; performance untested.** |
| ~30% reduction in near-miss incidents | Appears only in application and CV text: "post-implementation observation noted a ~30% reduction in near-miss incidents in surveyed zones". **No survey instrument, raw data, sample size, measurement period, baseline, comparison group, or definition of "near miss" was found** in any file or in Drive. It does not appear in the paper, the dossier, the Drive evidence report, or the handoff. | **Unverified. Cannot be reported as a finding.** See `impact/NEAR_MISS_ANALYSIS.md`. |

## 5. What can be reconstructed

| Component | Reconstructable? | How |
|---|---|---|
| Annotation schema | Yes, as a documented reconstruction | Two classes as described; LabelImg-compatible Pascal VOC + YOLO TXT. |
| Preprocessing and augmentation | Yes, as a documented reconstruction | Implement each named augmentation with explicit, logged parameters. |
| Training / validation / inference scripts | Yes | Ultralytics YOLOv8 (the named architecture). |
| Evaluation metrics | Yes | Precision, recall, F1, mAP@0.5, mAP@0.5:0.95, confusion matrix, per-brightness breakdown. |
| The 850-image dataset | **No** (images and labels lost) | A *substitute* dataset can be built from the same public sources, with new labels, clearly marked as reconstructed. Requires downloading third-party datasets. |
| Original weights | **No** | |
| Original numbers (0.81 etc.) | **No** | Can only be compared against, not reproduced. |
| Lux experiment | Partly | Repeat as a controlled *synthetic darkening* sweep with honest axis labels (gain factor, not lux). |
| Near-miss figure | **No** | Requires the original survey records. A protocol for a proper follow-up study can be written. |
