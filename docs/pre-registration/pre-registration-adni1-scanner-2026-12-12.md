SHA-256 (body): 408694040df8b85e6bdd3d6ca33ebe2714ad5d4d9163e7d184972858c69fce39
# Pre-registration: ADNI1 scanner penalty

## 1. What this is and is not

This fixes the reportable comparison before eligibility or retrieval outcomes are seen. It estimates a change in rank-1 identity retrieval when a query moves from the reference scanner to a different scanner. It is not a test of how well a subject-level model predicts that change. It neither requests ADNI access nor claims that an eligibility count or result exists.

## 2. Position and evidence

The same person supplies both queries. Cover et al. (2016), §2.1, report that 111 of the 562 participants with 1.5 T back-to-back MPRAGE at baseline and year one also had exactly two 3 T MPRAGE acquisitions at each visit. This establishes the historical cohort of 111, not the number with usable scans close enough in time.

Liu et al. separately report 44 ADNI1 participants scanned at both fields within 30 days. Their overlap with the 111 and their availability of a qualifying same-scanner repeat are unverified. The unrelated report of 43 repeats on the same device is not a correction to the 44.

## 3. Lock 1: model and gallery

Use one existing frozen readout and its similarity metric. Record the exact repository commit, readout and preprocessing settings in a separate hashed addendum before retrieval. No fit, threshold tuning or per-person calibration. Use one fixed reference gallery for both query conditions. It must contain the evaluated person's reference as well as the distractors; neither query may appear in the gallery. Freeze the distractors and tie rule before scoring.

## 4. Lock 2: error metric

Let b count people recovered at rank 1 only with the same-scanner query; let c count people recovered only with the different-scanner query. Also report both concordant cell counts. For n eligible people, the penalty is 100 × (b − c)/n percentage points. Resample whole paired people, never individual scans or conditions, for a 95% interval. A positive value means the different-scanner query recovered fewer people. Do not test two independent rates.

## 5. Lock 3: comparison baseline

One reference acquisition, a separate same-device repeat and a separate different-device acquisition per eligible person. The same reference and time anchor serve both comparisons; baseline and year one never enter as two independent people. Document acquisition dates, device identity/model/field, site and protocol for every acquisition. If protocol and device change together, call the estimand a **combined device-and-protocol penalty**, not a hardware-only or field-strength effect. If site and device are inseparable, report the contrast as description only, without a scanner claim.

## 6. Lock 4: panel and eligibility audit

Start with the 111 from Cover et al.; do not add the 44 or count them twice. Before retrieval, produce a metadata eligibility table with one row per person: candidate reference and query IDs, dates and elapsed days to each query, device/site/protocol, usable status and reason for exclusion. Select one triplet per person by a locked date and tie rule, without scores. Preserve the quality gate. Publish only permitted summaries, not participant-level metadata or images.

## 7. Decision rule: precision comes first

For planning, take d = (b + c)/n, the fraction discordant. The paired contribution takes values +1, −1 or 0, so its variance is d minus the squared true penalty on the proportion scale, bounded above by d. The near-zero planning half-width in percentage points is therefore 100 × 1.96 × sqrt(d/n). The required sample is ceil(1.96² × d / 0.10²):

| Planning discordance | Calculation | Required n | Half-width at n = 111 |
| --- | --- | ---: | ---: |
| 25% | ceil(3.8416 × 0.25 / 0.01) | 97 | 9.3 points |
| 50% | ceil(3.8416 × 0.50 / 0.01) | 193 | 13.2 points |

At n = 111 the approximation reaches 10 points at about 28.9% discordance. Realised discordance is unknown before retrieval; do not use it to waive the pre-outcome 97-person minimum.

- **Fewer than 97 eligible:** no percentage-point penalty. The historical n = 30 threshold was a detectability heuristic for a half-SD continuous contrast; it grants no power guarantee for binary discordance. Below 30, an eligible subset is too small for more than an eligibility/count record. At 30–96, any paired outcome audit is descriptive only: four paired counts and observed direction, no magnitude or inferential direction claim. If no outcomes have been scored, report only eligibility and why retrieval did not proceed.
- **At least 97 eligible:** the 25% planning scenario passes. Report a percentage-point estimate only if the realised 95% interval fits the target, with neither endpoint more than 10 points from the estimate. Otherwise show the paired counts, say the estimate was too imprecise to report, and make no small-effect claim. Do not treat a degenerate zero-discordance bootstrap as proof of zero uncertainty; freeze the sparse-case interval rule before retrieval.
- **If the interval meets the target:** report the same estimate, interval and four counts whether the interval excludes zero or includes it. An interval spanning zero means no penalty detected at this precision, not equivalence. A negative interval means an advantage for the different-scanner query under the stated conditions. Site confounding overrides these tiers for attribution.

## 8. Undecided at this freeze

- **Maximum cross-field lag and visit priority, Vaibhav's call.** A ≤30-day window uses Liu's precedent. A longer window may preserve more participants but admits more time-related change. Lock the window and deterministic triplet-selection rule, including which field anchors the gallery and how ties are resolved, before inspecting the eligibility count. Do not widen the window to reach 97.
- **Execution addendum:** exact readout/commit, quality-gate identifier, bootstrap specification and sparse-case interval. Freeze these without retrieval results; no execution until recorded.
- **Verification without holding the data, Vaibhav's route.** An approved ADNI holder running this frozen audit in their own environment, returning permitted aggregate outputs and a run log, could verify the sixteen OASIS-1 figures the repository reports without this project holding participant data. The caveat travels with the route: a substitute cohort can test the mechanism but cannot verify those exact numbers, so a holder-run result is reported as a mechanism check and never as verification of the sixteen.
- **Unverified:** the release-level intersection of the 111 and 44, actual cross-field lags, complete device/site/protocol metadata and usable triplet count. **Design-changing check:** if site tracks scanner condition perfectly, the scanner attribution collapses to description. If protocol tracks device but site does not, the combined-change claim is the limit.

## Freeze record

Protocol draft sealed 2026-12-12 20:49:05 IST (+0530), before any eligibility check or scoring. SHA-256 of the untouched body is recorded in the first line and the accompanying HASHES.md. No repository commit or registration is claimed. Fill outstanding execution locks in a separately dated and hashed addendum; do not edit the sealed body.

**Source record for §2 and the corresponding checks above**

- [Cover et al. (2016), §2.1: 562 with 1.5 T repeat scans; 111 of those also had 3 T repeat scans at both visits](https://adni.loni.usc.edu/adni-publications/Reproducibility%20of%20hippocampal%20atrophy%20rates%20m.pdf).
- [Liu et al., independent 44-person cross-field cohort within 30 days](https://adni.loni.usc.edu/adni-publications/Liu_2023_Style%20transfer%20generative%20adversarial.pdf).
- [Separate report of 43 same-device repeats, not cross-field](https://pmc.ncbi.nlm.nih.gov/articles/PMC2951115/).
