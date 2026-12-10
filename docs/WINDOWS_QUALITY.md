# Windows quality and calibration reference

Scope: native-int16 extra_4 production, independent shanks at **10,080 Hz**. [Strategy](CURATION_WORKFLOW.md), [frozen manual protocol](CURATION_PROTOCOL_V1.md) and [runner](CURATION_RUNNER.md) own their separate responsibilities. Current acceptance is recorded only in the [roadmap](development/roadmap.md) and named acceptance registries.

## Polarity and channel identity

Native exports preserve ADC counts. Input-referred calibration is **-0.6103515625 microvolts/count** for the 12-bit, 1 V ADC and gain -400. Kilosort 4.1.7 drops `invert_sign` in its post-drift reader; production therefore uses negative `scale`, `invert_sign=False`, and runtime checks of all reader constructions. The [N2P correction record](development/rounds/2026-12-08-13-n2p-corrected-polarity-sort.md) owns the validation. This is a project integration fix, not an upstream package repair or a guarantee for arbitrary GUI launches.

Original sample indices and source-electrode IDs are authoritative. Binary columns and cluster IDs are run-local. Use the run's mapping/probe and source identities for cross-format comparison; do not transfer cluster labels by number. Selected electrode exclusions preserve binary width and sample timing. Whitening/template feature amplitudes are not calibrated raw voltages.

## Recording quality and exposure

- The exact-flat guard identifies repeated stored values for at least 10 samples, padded by 500 samples per side. It does not establish a hardware clipping rail. [Raw-code quality review](development/rounds/2026-12-08-02-corrected-recording-quality.md) and [plateau audit](development/rounds/2026-11-30-01-extra4-rail-audit.md) distinguish acquisition behavior from conversion precision.
- Shared signal-loss core is a descriptive simultaneous-flat criterion, not a neuron classifier. Its intervals and any shoulders belong to the named review/analysis policy.
- Quality warnings are annotations unless the user has adopted a specific event/time policy. Event exclusions and duration exclusions must match. Unassessed time is not clean time.
- Historical boundary/shared-loss exclusions were applied **after sorting** to derived events and durations, not as temporal preprocessing of the binary. They do not transfer automatically to native runs or other shanks.
- The Mac detector's full-population coincidence warnings require the original 2,048-channel population and observable-channel quorum. Do not recalculate them from one 512-channel shank or from sorter clusters; [detector guide](CUSTOM_PIPELINE_WINDOWS.md).

## Numerical and manual curation

The [frozen protocol](CURATION_PROTOCOL_V1.md) owns gates and decisions. The [runner](CURATION_RUNNER.md) reads approved thresholds, computes evidence and renders separate manual ledgers. Kilosort labels, Bombcell labels, manual proposals and accepted subsets remain distinct. Agreement does not establish biological ground truth. No universal clipping-fraction threshold or automatic pair-merging rule is adopted.

## Archived round-specific contracts

The long pilot/W7-W17 contracts have been moved to the [historical quality reference](../archive/docs/pre-cleanup-2026-12-09/WINDOWS_QUALITY.md). Their rates, output schemas, proposals and acceptance statements apply to those rounds only. The links below preserve earlier section targets; they are not alternate current methods.

<a id="historical-pilot-baseline"></a>
[Historical pilot baseline](../archive/docs/pre-cleanup-2026-12-09/WINDOWS_QUALITY.md#historical-pilot-baseline).

<a id="targeted-round-1-raw-review"></a>
[Targeted Round 1 raw review](../archive/docs/pre-cleanup-2026-12-09/WINDOWS_QUALITY.md#targeted-round-1-raw-review).

<a id="round-2-pair-disturbance-and-guard-review"></a>
[Round 2 pair, disturbance and guard review](../archive/docs/pre-cleanup-2026-12-09/WINDOWS_QUALITY.md#round-2-pair-disturbance-and-guard-review).

<a id="external-current-detector-annotations"></a>
[External current-detector annotations](../archive/docs/pre-cleanup-2026-12-09/WINDOWS_QUALITY.md#external-current-detector-annotations).

<a id="w7a-all-channel-guard-and-saved-preprocessing-review"></a>
[W7A all-channel guard and saved-preprocessing review](../archive/docs/pre-cleanup-2026-12-09/WINDOWS_QUALITY.md#w7a-all-channel-guard-and-saved-preprocessing-review).

<a id="w7b-matched-channel-exclusion-experiment"></a>
[W7B matched channel-exclusion experiment](../archive/docs/pre-cleanup-2026-12-09/WINDOWS_QUALITY.md#w7b-matched-channel-exclusion-experiment).

<a id="w8-focused-curation-checkpoint"></a>
[W8 focused curation checkpoint](../archive/docs/pre-cleanup-2026-12-09/WINDOWS_QUALITY.md#w8-focused-curation-checkpoint).

<a id="w9-broader-good-cluster-review"></a>
[W9 broader good-cluster review](../archive/docs/pre-cleanup-2026-12-09/WINDOWS_QUALITY.md#w9-broader-good-cluster-review).

<a id="w10-all-mua-and-population-review"></a>
[W10 all-mua and population review](../archive/docs/pre-cleanup-2026-12-09/WINDOWS_QUALITY.md#w10-all-mua-and-population-review).

<a id="w11-quality-and-exposure-sensitivity"></a>
[W11 quality and exposure sensitivity](../archive/docs/pre-cleanup-2026-12-09/WINDOWS_QUALITY.md#w11-quality-and-exposure-sensitivity).

<a id="w12-adopted-derived-subset"></a>
[W12 adopted derived subset](../archive/docs/pre-cleanup-2026-12-09/WINDOWS_QUALITY.md#w12-adopted-derived-subset).

<a id="w13-release-and-expansion-gate"></a>
[W13 release and expansion gate](../archive/docs/pre-cleanup-2026-12-09/WINDOWS_QUALITY.md#w13-release-and-expansion-gate).

<a id="w14-remaining-shank-input-and-quality-contract"></a>
[W14 remaining-shank input and quality contract](../archive/docs/pre-cleanup-2026-12-09/WINDOWS_QUALITY.md#w14-remaining-shank-input-and-quality-contract).

<a id="w15-configuration-driven-sorting-and-baseline-contract"></a>
[W15 configuration-driven sorting and baseline contract](../archive/docs/pre-cleanup-2026-12-09/WINDOWS_QUALITY.md#w15-configuration-driven-sorting-and-baseline-contract).

<a id="matched-condition-comparison-contract-w15b"></a>
[Matched-condition comparison contract (W15B)](../archive/docs/pre-cleanup-2026-12-09/WINDOWS_QUALITY.md#matched-condition-comparison-contract-w15b).

<a id="w15c-shared-episode-and-away-stability-contract"></a>
[W15C shared-episode and away-stability contract](../archive/docs/pre-cleanup-2026-12-09/WINDOWS_QUALITY.md#w15c-shared-episode-and-away-stability-contract).

<a id="w15d-run-selection-checkpoint-contract"></a>
[W15D run-selection checkpoint contract](../archive/docs/pre-cleanup-2026-12-09/WINDOWS_QUALITY.md#w15d-run-selection-checkpoint-contract).

<a id="w16a-generalized-curation-evidence-contract"></a>
[W16A generalized curation evidence contract](../archive/docs/pre-cleanup-2026-12-09/WINDOWS_QUALITY.md#w16a-generalized-curation-evidence-contract).

<a id="w16b-raw-exception-review"></a>
[W16B raw exception review](../archive/docs/pre-cleanup-2026-12-09/WINDOWS_QUALITY.md#w16b-raw-exception-review).

<a id="w16c-shared-exposure-sensitivity"></a>
[W16C shared-exposure sensitivity](../archive/docs/pre-cleanup-2026-12-09/WINDOWS_QUALITY.md#w16c-shared-exposure-sensitivity).

<a id="w16d-subset-and-policy-proposal-preview"></a>
[W16D subset and policy proposal preview](../archive/docs/pre-cleanup-2026-12-09/WINDOWS_QUALITY.md#w16d-subset-and-policy-proposal-preview).

<a id="w16d-accepted-derived-revision-v1"></a>
[W16D accepted derived revision v1](../archive/docs/pre-cleanup-2026-12-09/WINDOWS_QUALITY.md#w16d-accepted-derived-revision-v1).

<a id="w17-four-shank-release-contract"></a>
[W17 four-shank release contract](../archive/docs/pre-cleanup-2026-12-09/WINDOWS_QUALITY.md#w17-four-shank-release-contract).
