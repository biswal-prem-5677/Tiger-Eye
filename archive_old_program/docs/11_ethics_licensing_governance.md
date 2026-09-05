# 11 — Ethics, Licensing, Governance, Data Card

This document exists because the single most likely way this project fails is not a bad model — it is an unusable dataset.

---

## 1. Licensing decision table (enforced in code by `tigereye.acquisition.provenance.licence_gate`)

| Licence of source figure | Read / analyze internally | Include in released dataset | Notes |
|---|---|---|---|
| CC0 / public domain | ✅ | ✅ | best case |
| CC BY (any version) | ✅ | ✅ | attribution string mandatory |
| CC BY-SA | ✅ | ✅ | release must be share-alike compatible |
| CC BY-NC | ✅ | ✅ (non-commercial release) | forces NC on the whole release |
| CC BY-NC-SA | ✅ | ✅ (NC + SA) | Radiopaedia's usual licence → **the release inherits CC BY-NC-SA** |
| CC BY-ND / CC BY-NC-ND | ✅ | ❌ | **No derivatives** — cropping/resizing/inpainting is a derivative. Ship URL + hash only |
| "All rights reserved" / publisher copyright | ✅ under fair-dealing/research exception (jurisdiction-dependent) | ❌ unless written permission | request via RightsLink; record the permission ID |
| PMC Author Manuscript Collection | ✅ | ❌ | not reuse-licensed |
| Restricted DUA (ADNI, OASIS-3/4, PPMI, 4RTNI, fastMRI, UKB) | ✅ under the DUA | ❌ **never** | manifest-only; each user obtains their own access |
| Clinical partner data | ✅ under IRB + DTA | ❌ | stays at site or in the sealed external set |

**Consequence for the release**: because Radiopaedia (CC BY-NC-SA) is a major positive source, **TigerEye-Bench Tier A is released under CC BY-NC-SA 4.0** with a per-image attribution manifest. If a fully-CC-BY subset is large enough, release it additionally as a permissive tier — worth checking, since it materially widens reuse.

**Code**: MIT or Apache-2.0 (Apache-2.0 recommended — patent grant, and compatible with most medical-AI ecosystems). **Note the AGPL trap**: Ultralytics YOLO is AGPL-3.0; if it appears anywhere in the released pipeline, the pipeline inherits AGPL. Excluded from the benchmark baseline set for this reason.

## 2. Radiopaedia specifically

* Content licence: most cases **CC BY-NC-SA 3.0** (per-case; some are different — check each case page).
* Site Terms of Use: **automated scraping / bulk downloading is prohibited** regardless of content licence. The content licence governs *reuse of the work*; the ToS govern *how you may access the site*. Both must be satisfied.
* Therefore: (a) request API access or written permission stating research purpose, volume, and the NC/SA-compliant release plan; (b) meanwhile use manual, per-case curation at low volume with full attribution; (c) `src/tigereye/acquisition/radiopaedia.py` deliberately implements **no HTML crawler** — it ingests manually-saved files and validates their provenance record, and offers an authenticated API client path that is disabled unless a token and a `permission_reference` are configured.

This is not legal advice; confirm with your institution's library/legal office and keep the correspondence in `docs/permissions/`.

## 3. PMC Open Access — correct usage

* Identify OA membership and licence through the **OA Web Service** / article metadata, not by assumption.
* Respect NCBI usage guidelines: identify your tool and email, ≤ 3 requests/second without an API key (≤ 10 with), no parallel hammering, prefer bulk packages for large volumes, cache aggressively.
* Store licence + attribution per figure; propagate to `metadata/licences.csv`.
* Note that ~30–40 % of "free full text" articles are *not* in the OA subset — those are read-only for us.

## 4. Human-subjects ethics

| Data | Requirement |
|---|---|
| Published figures | No new consent needed (already published); still de-identified; still attributed |
| Public cohorts | Their own DUA; cite as required; no re-identification attempts |
| Clinical partner data | **IRB/REC approval at each site** (retrospective, anonymized, waiver of consent typical), Data Transfer Agreement, defacing + tag scrubbing before transfer, date shifting, pseudonymous site/patient IDs |
| Reader study | Ethics approval for human participants (readers), informed consent from readers, no patient contact |
| Publication of images | Only images already published (with attribution) or images explicitly covered by consent/IRB permitting publication |

De-identification stack: `pydicom` tag scrub (whitelist approach, not blacklist), burned-in-annotation removal (**the same arrow/text detector serves a privacy purpose here — figure and DICOM overlays sometimes contain names/MRNs**), defacing for 3D T1, date shifting, and a manual visual audit of a random 10 % sample.

## 5. Dual-use and misuse considerations

Low risk, but state it: a rare-disease detector cannot easily be weaponized; the realistic harms are (a) **over-trust** leading to missed alternative diagnoses, (b) **false positives** causing unnecessary genetic testing and family anxiety in a paediatric population, (c) **re-identification** of a patient with an ultra-rare disease — which is a real concern: with prevalence ~1e-6, "a 9-year-old with PKAN at hospital X" may be uniquely identifying. Mitigations: no images released beyond those already published; no site-identifying metadata in the release beyond coarse categories; k-anonymity review of the metadata release (age binned to 5-year bands in the public tier, sex retained, site pseudonymized, scan dates removed entirely from the public tier).

## 6. Governance

* **Roles**: PI (scientific direction, pre-registration), data steward (provenance, licences, DUAs — a *named person*), clinical lead (reference standard, ethics), ML lead (code, benchmark), plus 2–3 raters.
* **Decision log** — `docs/decisions/ADR-###.md` (architecture-decision-record style) for every irreversible choice: label definition freeze, split seed, external-set sealing, licence interpretation, protocol amendments.
* **External-set sealing** — the manifest is hashed and the hash committed; opening it requires a logged, dated entry in `docs/decisions/` and freezes the model config. This is the project's equivalent of a clinical-trial database lock.
* **Authorship** — agreed in advance per paper (ICMJE criteria), including the raters and clinical collaborators; contributions recorded with CRediT taxonomy.
* **Conflicts of interest** — declared per paper.

## 7. Data Card (skeleton — fill and release with the dataset)

```markdown
# TigerEye-Bench v1.0 — Data Card
Motivation: why (no public EoT dataset), who funded, who assembled.
Composition: n images / patients / positives / masks / boxes per source, per sequence,
  per regime; class balance; known duplicates; age/sex distribution; missingness table.
Collection: search queries + dates, licence determination procedure, dedup procedure,
  inclusion/exclusion criteria, who annotated, protocol version, IRR statistics.
Preprocessing: exact pipeline + manifest hash; what was inpainted and why;
  what the arrow masks contain.
Uses: intended (benchmarking sign detection, GP localization, low-data methods);
  NOT intended (clinical diagnosis, commercial use under NC terms, training
  generative models that could re-identify patients).
Distribution: Zenodo DOI, CC BY-NC-SA 4.0, per-image attribution manifest,
  Tier-B rebuild manifest, Tier-C hidden set policy.
Maintenance: maintainer, versioning policy, takedown policy (see §8), issue tracker.
Limitations: figure-regime bias, small external set, mimic classes underpowered,
  no true QSM subset, reference standard reliability, potential PMC contamination
  of foundation models.
Ethics: IRB references, de-identification, re-identification risk assessment.
```

## 8. Takedown and correction policy

A published, machine-readable takedown route: if an author, publisher or patient objects to inclusion of a specific image, it is removed within 30 days, the version is bumped, a `REMOVED.md` record notes the `image_uid` and date (not the reason, if sensitive), and the affected results are re-run at the next release. Say this explicitly in the data card — it is what makes a scraped-from-literature dataset defensible.

## 9. Reproducibility and openness commitments

Released: code (Apache-2.0), Tier-A data + Tier-B manifests (CC BY-NC-SA 4.0), all masks/boxes/arrow masks, splits, configs, per-image predictions, trained weights, SSL checkpoints, notebooks, completed CLAIM/TRIPOD+AI checklists, pre-registration, and the exact statistical code. Not released: Tier-C clinical images, DUA-restricted cohorts, anything ND-licensed.

## Priority

**P0.** The licence gate, provenance log and external-set sealing must exist *before* data collection begins. Ethics/DTA paperwork for §4 row 3 starts on day one because it takes months.
