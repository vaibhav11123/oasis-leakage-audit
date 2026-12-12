SHA-256 (body): 4d5bb3acf60a73b6ec229ec8d109a8678a4d67713ca095e49fd747cddcacec77
# Pre-registration: does retrieval follow swapped framing and head placement?

## 1. What this is and is not

This fixes the cue-swap experiment before scoring. It asks whether moving a specific cue makes the readout follow its donor and whether putting the cue back reverses that movement. It is not a fourth attempt to predict which people flip. No dataset was accessed, no panel was reserved and no scoring was run in preparing this document.

## 2. Position and evidence

Geometry can carry identity in the existing work. Framing and head placement can in principle be changed while keeping the person's brain image, so they come first. A wrong match alone does not show cue use: the edit could damage the image. The key evidence is movement toward a specific donor followed by recovery when the original framing is restored. A clean null narrows the next search; it does not establish that internal shape explains the match.

## 3. Lock 1: model and gallery

Freeze one existing readout, its preprocessing and similarity metric, and one gallery for the entire experiment, including references for the participant and the assigned donor. No refit, no recalibration and no gallery changes across query versions. Record the exact readout and repository commit in the execution addendum before scoring. The independent PIN check uses the same readout and metric, with its own fixed gallery.

## 4. Lock 2: error metric

For each query version record donor similarity, own-person similarity and rank-1 outcome. Let M = donor similarity minus own-person similarity, oriented so larger similarity means a closer match. The primary contrast is paired, M(donor framing) minus M(sham). Also report the donor score itself so a fall in own-person similarity alone cannot masquerade as donor attraction, and M(restored) minus M(sham) to assess recovery. Report participant-level intervals, resampling people, not images or versions. Rank 1 is a check, not a replacement endpoint.

## 5. Lock 3: comparison baseline and cue intervention

| Version | What changes | What it tests |
| --- | --- | --- |
| Own framing, sham | Own head placement, with matched resampling, crop and padding operations | Baseline under the edit pipeline |
| Donor framing and head placement | Impose the assigned donor's framing and rigid pose; keep the participant's anatomy and intensities | Does the query move toward this donor? |
| Own framing restored | Restore the participant's original geometry, without substituting an untouched image | Does the donor-directed movement reverse? |

Keep the transform rigid, with no donor voxels, nonrigid warp or intensity transfer. A sham that skips interpolation or a restored version that starts from an untouched original cannot identify the cue. Freeze the source grid, interpolation, padding, handling of clipping, and a matched round-trip sham before scoring. Demonstrate that the image retains its brain support and that the round trip can restore the prescribed framing. Do not choose among transform variants using retrieval results.

## 6. Lock 4: fresh panel and donor assignment

Reserve a fresh panel of people with usable repeats, untouched by model selection or prior outcome inspection. Freeze its manifest, query/reference assignment, existing quality gate, and donor assignment before scoring. Donors must be different people with usable gallery references; rule out known related participants if the metadata allow. Use a seeded derangement with a fixed participant order. Settle unusable records before freezing the manifest; loss after freezing is reported as attrition, never corrected by score-driven rematching. Report whether relatedness can actually be checked.

## 7. Decision rule: donor-directed and reversible, or no cue claim

- **Pass:** the paired margin moves toward the donor beyond the frozen sham-repeat tolerance; its interval supports the movement, the donor score itself rises, and the entire recovery contrast interval falls inside the frozen sham-repeat equivalence band. Report all three versions and the paired intervals.
- **Fail:** own-match deterioration without donor attraction is consistent with input damage; a donor-directed shift without demonstrated recovery does not isolate the cue. If there is no detectable shift under a valid edit, report the null with the same table and intervals as a pass. If precision is inadequate, report inconclusive, not a negligible cue effect. No result licenses a claim about who is susceptible.
- **Sufficiency before scoring:** the proposed floor is 20 eligible participants, not a demonstrated power threshold. Below the frozen floor report the flow table only. Above it, failure to reach the frozen precision requirement is inconclusive. No minimum or tolerance may be set from swapped outcomes.

### Independent check: PIN real pose, not the primary experiment

Use A3 (neutral repositioning) and A4 (instructed 10° forward tilt) against the same A1 baseline gallery. A2 (ordinary repeat) is a noise check. Start with counts of usable complete participants, checking date, device and sequence in headers. The release documents 24 consenting participants, not the usable A1/A3/A4 intersection. The proposed descriptive/inferential boundary is 15 complete participants; it is not a basis for claiming exact power. Report paired rank-1 differences symmetrically. If A3/A4 do not match on session and sequence, omit the isolated pose claim. A B1 three-week comparator is a separately labelled, time-confounded check, not a rescue of the original contrast.

## 8. Undecided at this freeze

- **Fresh panel and readout, Vaibhav's call.** Identify the existing readout and independent repeat source before reserving a manifest. Choose whether to keep the proposed floor of 20 or set a floor from an external/sham-only precision plan; neither route uses swap results.
- **Transform and tolerance, execution addendum:** define the donor pose from rigid geometry or from fixed anatomical landmarks; choose while blinded to similarity. Freeze the seed, exact transforms, positive margin threshold, recovery equivalence band, participant interval method and precision target. If a tolerance is calibrated from sham repeats, lock the calibration rule and separate it from any swapped outcomes. No swap scoring until the addendum is hashed.
- **Unverified:** fresh panel size and independence, donor relatedness metadata, geometry/landmark completeness after defacing, achievable edit quality and sham variation. For PIN, usable counts, same-session/same-sequence header match and achieved tilt remain unverified. **Design-changing check:** if donor pose/framing cannot be transferred and restored without clipping or otherwise changing brain support, abandon this manipulation for the release; a proxy needs its own registration.

## Freeze record

Protocol draft sealed 2026-12-12 20:40:05 IST (+0530), before any eligibility check or scoring. SHA-256 of the untouched body is recorded in the first line and the accompanying HASHES.md. No repository commit or registration is claimed. Fill outstanding execution locks in a separately dated and hashed addendum; do not edit the sealed body.

**Source record for §2 and the corresponding checks above**

- [PIN release, protocol and consent count](https://sites.google.com/view/pinstudy).
- [Hedges et al., PIN reliability analysis](https://pmc.ncbi.nlm.nih.gov/articles/PMC8784825/).
