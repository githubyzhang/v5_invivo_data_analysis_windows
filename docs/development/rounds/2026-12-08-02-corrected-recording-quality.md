# Corrected extra_4 recording quality: full-channel replay

Date: 2026-12-08. Requested: determine which clipping/shared-loss concerns remain after correcting float16 conversion, and explain the small visible waveform differences. Diagnostic only; no sorting, curation, exclusions, masks or original files changed.

[Report and figures](../../../results/extra4/corrected-quality01/index.html) · [all-channel measurements](../../../results/extra4/corrected-quality01/channels.csv) · [provenance](../../../configs/extra4_corrected_quality.v1.json).

## Method and verification

Scanned every sample of all 2048 active channels using the new lossless int16 exports. Each binary's SHA-256 matched the conversion acceptance audit before and after scanning. That earlier audit independently verified every count against raw HDF5, the exact old float16 formula, and the corrected float32 values. Reconstructing old float16 from raw codes is therefore exact, not an approximation. Float32 preserves all code distinctions, so raw-code equality and corrected-voltage equality give identical run masks.

Complete-channel vectors avoid chunk-boundary artifacts. Replayed the inherited ≥10-identical-sample rule and ±500-sample union padding, independently for raw and old values. All historical flat/zero totals reconcile across 2048 channels; all 1536 W14 padded guard totals reconcile; the historical shank3 core matches exactly. The shared diagnostic uses ≥256 of each shank's 512 channels in unpadded flat runs. It is separate from the Mac full-population coincidence/oscillation guard, which was not rerun.

Validation includes synthetic boundary/padding/rounding-collision cases, rebuilding every saved concurrency array from exported intervals, and direct raw/old/corrected HDF5 readback around target plateaus. Figures were inspected and report links checked. Scripts: `audit_corrected_quality.py`, `report_corrected_quality.py`. Report manifest and tracked provenance retain checks and input identities.

## Findings

- Old flat coverage: **61,394,751 channel-samples**; corrected/raw: **61,394,656**. Only **95** channel-samples were rounding-only flatness under the ≥10-sample rule.
- Old padded coverage: **73,553,647 channel-samples**; corrected: **73,544,552**. The difference is **9,095** channel-samples because padding amplifies short false-flat detections. This is not recording-wide time or lost-spike count.
- Nonzero plateau runs: **3023 old versus 3014 raw**. Most nonzero repeats were already present in raw codes. They are not automatically hardware clipping.
- **62,722,563 zero-code samples**, unchanged. Raw zero runs account for **61,363,201** flat channel-samples. No active-channel sample reaches ADC code 4095. Zero plateaus support a persistent source-level problem; lower-end saturation versus acquisition/processing loss is not resolved. Analog clipping at other levels is not ruled out.

Previously excluded source identities remain conspicuous:

| Shank | Source channel | Old → new binary | Raw zero fraction | Old = corrected padded guard | Longest raw flat run, physical s |
| --- | --- | --- | --- | --- | --- |
| 0 | 1921 | 248 → 481 | 60.9167% | 79.7529% | 1.905556 |
| 2 | 353 | 148 → 81 | 90.2095% | 91.9860% | 44.889087 |
| 2 | 872 | 54 → 216 | 49.7517% | 52.5713% | 17.970635 |
| 3 | 2045 | 259 → 509 | 47.0856% | 49.5838% | 14.465079 |

These are not the only affected channels. Corrected guard coverage exceeds 1% on 1, 0, 191 and 484 channels on shanks0–3 respectively; exceeds 10% on 1, 0, 4 and 6. These thresholds are descriptive, not exclusion rules or proven unusable exposure.

**Every shared-core sample is unchanged**, including all episode boundaries:

| Shank | Core samples | Physical seconds (10,080 Hz) | Episodes | Peak flat channels |
| --- | --- | --- | --- | --- |
| 0 | 1603 | 0.159028 | 9 | 451 |
| 1 | 0 | 0 | 0 | 119 |
| 2 | 820 | 0.081349 | 2 | 267 |
| 3 | 72005 | 7.143353 | 77 | 511 |

Shank3's earlier 7.2005 nominal seconds and current 7.143353 physical seconds refer to exactly the same 72,005 samples. The difference is the clock denominator, not recovered signal. Shank1's zero core time does not imply absence of shared disturbances below the half-population threshold.

## Why the plots looked similar

The previous full comparison measured only 0.272446 µV RMS / 0.915527 µV maximum storage error. That can be invisible on a tens-to-hundreds-of-µV plot. Float16 step size depends on absolute voltage, and large DC levels consume precision before later baseline removal; precision loss remains real. However, only 0.285060% of adjacent changing raw sample pairs became equal, and essentially all sustained flat regions survive correction. A detailed source102 example shows a rounding-only plateau to distinguish this small effect from persistent raw loss.

Do not infer that all earlier sorting was invalid, or that sorting will be identical. This audit measures recording quality, not neuron recovery or threshold sensitivity. Corrected conversion is appropriate, but it cannot recreate absent raw signal.

## Proposed next step

Define a controlled corrected-input sorting comparison, preferably using matched voltage units, historical channel ordering, polarity, sampling settings and channel selection initially, so conversion precision is the isolated change. Keep physical-time reporting explicit. Adopt any new export convention in a separately identified condition. Existing exclusion identities remain sensible comparison candidates, not automatically re-adopted decisions. No new temporal preprocessing is authorized by this review.

Prior release and survey remain unchanged. No commit or push performed.
