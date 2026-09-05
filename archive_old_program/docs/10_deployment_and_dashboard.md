# 10 — Clinical Dashboard, Report Generation, Deployment

## 1. Architecture

```
 DICOM / NIfTI / PNG
        │
        ▼
 ┌──────────────────┐   identical code to training, hash-verified at startup
 │ preprocess (P2D/ │───────────────────────────────────────────────┐
 │ P3D) container   │                                               │
 └──────────────────┘                                               │
        ▼                                                           │
 ┌──────────────────┐  ┌────────────────┐  ┌──────────────────┐     │
 │ ROI localizer    │→ │ classifier     │→ │ uncertainty +    │     │
 │ (GP centroids)   │  │ ensemble       │  │ conformal set    │     │
 └──────────────────┘  └────────────────┘  └──────────────────┘     │
        │                     │                    │                │
        ▼                     ▼                    ▼                │
 ┌──────────────────┐  ┌────────────────┐  ┌──────────────────┐     │
 │ rim/core seg +   │  │ XAI overlay    │  │ OOD / input-     │◄────┘
 │ Tiger Index      │  │ (faithful CAM) │  │ validity gate    │
 └──────────────────┘  └────────────────┘  └──────────────────┘
        └──────────────┬─────────────────────────┘
                       ▼
              ┌──────────────────┐      ┌───────────────────────┐
              │ structured result│─────►│ report generator      │
              │ (pydantic JSON)  │      │ (template → LLM gloss)│
              └──────────────────┘      └───────────────────────┘
                       │                          │
        ┌──────────────┼──────────────┬───────────┴────────────┐
        ▼              ▼              ▼                        ▼
   REST/JSON     Streamlit UI    DICOM-SEG + SR           PDF report
                                 (highdicom → PACS)
```

**Input-validity gate first.** Before any prediction: is this a brain MRI? is it axial? is it T2-type? does it contain the pallidal plane? If any check fails → **refuse to score**, with a reason. Silent scoring of a sagittal T1 knee series is how deployed medical AI embarrasses itself.

## 2. Output contract (`tigereye.serve.schemas.PredictionResult`)

```json
{
  "schema_version": "1.0",
  "model": {"name": "rapnet_ens5", "version": "1.2.0", "weights_sha256": "…",
            "preprocess_manifest_sha256": "…", "training_data_version": "tigereye-v1.0"},
  "input": {"image_uid": "…", "sequence": "T2", "plane": "axial",
            "validity": {"is_brain_mri": true, "pallidal_plane": true, "warnings": []}},
  "sign": {
    "probability": 0.87, "calibrated": true, "threshold": 0.42,
    "decision": "sign_likely_present",
    "per_side": {"left": 0.85, "right": 0.89},
    "conformal_set": ["sign_present"], "conformal_alpha": 0.10,
    "abstain": false
  },
  "quantification": {"tiger_index_left": 1.42, "tiger_index_right": 1.55,
                     "rim_thickness_mm": {"left": 2.1, "right": 2.3},
                     "core_area_mm2": {"left": 18.4, "right": 20.1},
                     "asymmetry": 0.13, "annulus_closure": {"left": 0.91, "right": 0.94}},
  "differential": [{"label": "pkan", "probability": 0.71},
                   {"label": "psp", "probability": 0.09},
                   {"label": "neuroferritinopathy", "probability": 0.06},
                   {"label": "other", "probability": 0.14}],
  "explanations": {"cam_png": "…", "counterfactual_png": "…",
                   "method": "HiResCAM", "faithfulness_aopc": 0.34},
  "masks": {"gp": "…nii.gz", "rim": "…", "core": "…"},
  "audit": {"request_id": "…", "utc": "…", "latency_ms": 412,
            "research_use_only": true}
}
```

`research_use_only: true` is **hard-coded**. Every response and every PDF carries the disclaimer.

## 3. Structured report generation

Two-stage, deliberately:

**Stage 1 — deterministic template** (Jinja2), driven only by the structured result. Auditable, no hallucination possible:

> *Technique:* Axial T2-weighted image at the level of the basal ganglia.
> *Findings:* Bilateral globus pallidus shows a central region of T2 hyperintensity surrounded by a hypointense rim (right: Tiger Index 1.55, rim thickness 2.3 mm; left: 1.42, 2.1 mm; annulus closure 0.91–0.94). Appearance is symmetric.
> *Impression:* Findings are consistent with the "eye-of-the-tiger" sign, most commonly associated with pantothenate kinase-associated neurodegeneration (PKAN). Differential considerations include PSP, MSA-P and neuroferritinopathy. **PANK2 genetic testing is recommended for confirmation.** Model confidence 0.87 (calibrated); prediction set {sign present} at 90 % coverage.
> *Disclaimer:* Research use only. Not a diagnosis.

**Stage 2 — optional LLM gloss**, strictly constrained: input is *only* the structured JSON (never the image), output is checked by a **factual-consistency verifier** that re-extracts every number and claim from the text and compares against the JSON; any mismatch → fall back to the template. Report the hallucination rate as a metric. Codes: RadLex/SNOMED-CT for findings; DICOM-SR TID templates for PACS.

## 4. Dashboard (Streamlit; Gradio variant for demos)

Panels: (1) slice scroller with GP overlay toggles (GP / rim / core / CAM / counterfactual); (2) probability + calibrated confidence + prediction set + a prominent **abstain** banner; (3) Tiger-Index panel with left/right bars and a population reference range; (4) differential list; (5) similar-case retrieval from the public dataset (with attribution — a genuine teaching feature for a sign most readers have never seen); (6) reader feedback capture (agree/disagree + free text) written to `annotations.csv` for continual learning; (7) audit tab showing model version, data version, and the disclaimer.

Deliberate UX choices grounded in the reader study: uncertainty is shown *before* the probability; the CAM is off by default (to avoid anchoring); disagreement is one click.

## 5. Packaging and serving

* `FastAPI` + `uvicorn`, `pydantic` models, OpenAPI spec published.
* Export: TorchScript + **ONNX** (`onnxruntime`), with a numerical-agreement test (max abs diff < 1e-4) in CI.
* `Dockerfile` (CUDA and CPU variants), `compose.yaml` with the API + dashboard + MLflow.
* Optional **MONAI Deploy App SDK** MAP for hospital deployment; `highdicom` for DICOM-SEG/SR; `pynetdicom` C-STORE for PACS return.
* Model registry: MLflow or HuggingFace; weights content-addressed; `weights_sha256` checked at load.
* Monitoring: `prometheus-client` (latency, throughput, abstention rate, per-sequence volume), `evidently` for input drift on summary features, structured audit log (append-only, request-id keyed).

## 6. Metrics for this module

| Metric | Target |
|---|---|
| Latency p50 / p95 (single slice, GPU) | < 200 ms / < 500 ms |
| Latency (CPU, 4 cores) | < 3 s |
| ONNX vs PyTorch max abs diff | < 1e-4 |
| Container cold start | < 30 s |
| Report factual-consistency rate (Stage 2) | > 99 %, mismatches always fall back |
| Reader SUS score | > 70 |
| Abstention rate at α=0.10 | reported, expected 5–20 % |
| Train/serve skew | 0 by construction (same code, hash-verified) |

## 7. Regulatory and safety posture (documented, not claimed)

* **Research use only.** No clinical claim, no CE/FDA claim. Stated in code, API, UI, PDF, README and paper.
* Intended-use statement + **model card** + **instructions-for-use** drafted anyway, because journals (and FUTURE-AI) increasingly ask for them: intended population (patients with suspected NBIA/early-onset dystonia-parkinsonism), input requirements (axial T2-type, pallidal plane), out-of-scope inputs, known failure modes (pallidal calcification, motion artifact, post-hypoxic injury, non-pallidal iron), performance by subgroup, and the reference standard's own reliability.
* Gap analysis against IEC 62304 (software lifecycle), ISO 14971 (risk management), and the EU AI Act's high-risk provisions — as a *roadmap section*, showing the reviewer you know what a real translation path costs.
* Privacy: defacing, DICOM tag scrubbing, date shifting, pseudonymized site IDs; no image ever leaves a collaborating site without a DTA; federated option available.
* Failure-mode analysis (FMEA table) with mitigations: false negative in a treatable window (mitigate with high-sensitivity operating point + abstention), false positive triggering unnecessary genetic testing (mitigate with calibrated probability + explicit differential), over-reliance (mitigate with uncertainty-first UI, measured in the reader study).

## 8. Expected outputs

```
deploy/{Dockerfile,Dockerfile.cpu,compose.yaml}
src/tigereye/serve/{api.py,schemas.py,onnx_export.py}
src/tigereye/dashboard/app.py
src/tigereye/reporting/{report_gen.py,templates/report.md.j2,verify.py}
results/deployment/{latency.csv,onnx_parity.json,sus_scores.csv}
docs/model_card.md, docs/instructions_for_use.md, docs/fmea.md
```

## Priority

**P2** for the API/dashboard/report generator; **P1** for the model card, IFU, FMEA and the reader-study protocol (they gate ethics approval and are cheap to write early).
