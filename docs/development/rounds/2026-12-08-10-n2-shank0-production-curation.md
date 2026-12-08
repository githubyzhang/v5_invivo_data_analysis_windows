# N2: fresh shank0 production sorting and full-cluster proposals

Date: 2026-12-08. State: sorting and evidence validation complete; curation and exposure policy proposed, not adopted. The user authorized committing/pushing N1 and proceeding with N2. N1 is pushed as **52e2ef9** (`N1 Native int16 production setup at 10080 Hz`).

[Full report](../../../results/extra4_shank0/n2-curation02/index.html) · [56-cluster proposal ledger](../../reviews/2026-12-08-n2-shank0-proposals.csv) · [review provenance](../../../configs/extra4_shank0_n2_review.v1.json) · [proposed subset/policy](../../../configs/extra4_shank0_n2_curation.proposed.json).

## Production result

The new `n2-native-10080-01` run uses the verified native-int16 shank0 export, ascending source-channel order, **10,080 Hz** for both sorting and physical time, and the full 3,000,000-sample axis (297.619047619 seconds). Source1921 remains excluded as native binary481, leaving 511 active channels without changing binary width. Scale and sign are explicit: +0.6103515625 microvolts/count with sign inversion. No temporal masking, interpolation or zero filling was applied to the sorting input.

Kilosort4.1.7 completed in 72.12 seconds: **39,325 events, 56 clusters, 18 automated good and 38 mua**. Its mean absolute drift estimate was 0.1 micrometres. A Torch sparse-invariant warning did not stop execution; no installed package was patched. The authorized configuration is [n2_native.json](../../../configs/extra4_shank0_n2_native.json), and the output manifest remains under the fresh run directory. Historical and CP2 runs remain unchanged.

## Full-cluster proposals

| Proposal | Count | Production cluster IDs |
| --- | --- | --- |
| Putative single-unit candidates | 9 | 6, 7, 11, 32, 33, 38, 41, 48, 49 |
| Hold | 39 | 0, 1, 2, 3, 4, 5, 8, 9, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 39, 40, 42, 43, 44, 45, 46, 47, 51, 52, 54 |
| Withhold from the subset | 8 | 10, 34, 35, 36, 37, 50, 53, 55 |

All 56 clusters have an explicit reason, next action and waveform evidence. All ten inventory sheets were visually reviewed, covering all clusters; targeted pair, internal-feature, lineage and raw/preprocessed exception panels supplement that screen. The report provides 59 within-run pair panels selected by waveform similarity and spatial proximity, not an exhaustive proof of isolation. Generated exception panels are available beyond the selected episodes manually examined.

The nine candidates have localized waveforms, passing automated refractory evidence and supporting stability/isolation evidence. Remaining holds include potentially recoverable neurons, mixed populations, ambiguous close events and insufficient evidence. Withhold is a subset decision, not proof that every event is non-neuronal. Automated good alone is insufficient: internal feature structure supports holds on C13, C29, C30, C40 and C46, among others.

CP4 questions were rematched by sample events and source electrodes rather than reused cluster numbers:

- Production **C1** corresponds to CP2 C3. Q=0.252 and an unresolved 18-sample event pair support retaining the hold.
- Production **C18** already combines the former CP2 C18/C20 populations. It has 946 events and R=0.330, with two close episodes requiring attribution. There is no remaining two-cluster merge to apply.
- Production **C45** corresponds to CP2 C47 and retains two amplitude/feature populations, with R=0.356. A native-feature-defined split remains an investigation; historical membership is not a valid automatic split rule.

No merges, splits, original-label edits or scientific subset adoption occurred.

## Proposed analysis policy

For the nine candidates, propose complete-context interval **[100, 2999900)** in original samples. It provides 2,999,800 samples / **297.599206349 seconds** and retains **18,121 of 18,122 events**, omitting one boundary event only from derived analysis. Raw guard, shared-core and short-ISI warnings otherwise remain annotations; no additional time or event censoring is proposed. Flagged events are not guaranteed neuronal, and the generic detector coincidence result is unavailable for this production input.

Subset and policy require explicit acceptance before derived adoption. This is a complete proposal ledger, not a claim that all uncertainty or every held population has been resolved.

## Methods and validation

The new native adapter uses source-aligned int16 counts converted to input-referred microvolts, physical 10,080-Hz axes and original sample indices. Raw waveform snippets span ±100 samples with the first 70 samples used for baseline subtraction. Means use up to 128 rank-selected complete events, with up to 32 per chronological quarter. Saved-preprocessing excerpts are diagnostic scaled sorter units, not calibrated microvolts. Common-channel PC plots use actual native feature channels. At this rate, 20 samples is below 2 ms; the historical `<20 samples` approximation is not reused.

[Numerical validation](../../../results/extra4_shank0/n2-curation02/validation.json) passed: all 56 labels/R/physical-ISI results replayed, **105 independent raw-HDF5 windows** checked, **59 cross-pair counts** independently reconstructed, all peak-guard/shared-core memberships checked, and native binary plus historical/CP2/new output manifests verified unchanged. [Report validation](../../../results/extra4_shank0/n2-curation02/report-validation.json) accounts for all 39,325 events, verifies subset/exposure totals, all 56 anchors and 317 local HTML links. The report manifest pins 227 files.

The empty draft `n2-curation01` is non-authoritative: its first validation attempted to compare unrounded contamination percentages against the sorter's rounded TSV. The adapter was corrected to match that output precision. `n2-curation02` is the validated report; prior artifacts were preserved.

Reproduction entry points are `scripts/review_n2_native.py`, `scripts/review_n2_exceptions.py`, `scripts/validate_n2_native.py` and `scripts/report_n2_native.py`; the review provenance pins these scripts and their outputs. Use fresh destinations for future revisions rather than rewriting this frozen report.

## Next

User review of the nine-candidate subset and boundary/annotation policy is pending. **N3: fresh shank1 production sorting and full-cluster proposals** is the next agreed work round. Holds and split questions remain recorded; acceptance of shank0 is not silently inferred from approval to continue sorting other shanks.
