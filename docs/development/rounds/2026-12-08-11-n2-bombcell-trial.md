# N2 follow-up: official Bombcell trial and review comparison

Date: 2026-12-08. State: completed diagnostic trial, not scientific adoption. The user authorized committing the preceding N2 work and testing all 56 clusters before N3. N2 was committed as **d040b4d**; this request did not include pushing, so it remains local.

[Comparison report](../../../results/extra4_shank0/n2-bombcell02/comparison02/index.html) · [all-cluster comparison](../../reviews/2026-12-08-n2-bombcell-comparison.csv) · [trial provenance](../../../configs/extra4_shank0_n2_bombcell.v1.json).

## Execution and integration finding

Installed official Python **Bombcell 0.94** in `.venv-bombcell`, leaving the sorter, detector and Phy environments unchanged. The direct Kilosort API handled this trial; SpikeInterface was not required or installed. Python/package versions and installed source hashes are captured with each trial.

The first run, `n2-bombcell01`, used exported templates unchanged: **44 NOISE, 12 NON-SOMA**. Comparing its unwhitened templates with independently reconstructed, input-referred raw waveform averages showed opposite polarity in all **53 clusters with extractable snippets**. Three boundary-only clusters have no complete raw snippet. The nine candidate panels were visually checked.

The second run, `n2-bombcell02`, applies one global sign inversion to `templates.npy` **only in its disposable input copy**. All event IDs/times, template magnitudes, geometry and classifier thresholds remain otherwise the same between trials. This aligns template polarity with calibrated raw waveforms. The original sorter outputs remain untouched. This is an empirically checked representation adjustment, not a claim that the sorting is invalid. The underlying export/preprocessing sign mechanism still needs tracing before making this a reusable production integration.

## Comparison

| Our N2 proposal | Bombcell GOOD | MUA | NOISE | NON-SOMA |
| --- | ---: | ---: | ---: | ---: |
| 9 putative candidates | 4 | 3 | 1 | 1 |
| 39 holds | 1 | 29 | 9 | 0 |
| 8 withheld | 0 | 0 | 8 | 0 |
| All 56 | **5** | **32** | **18** | **1** |

Bombcell GOOD: **C7, C11, C30, C32, C33**. Four agree with our candidates. **C30 remains a hold**: passing aggregate metrics, including supplementary isolation metrics, does not resolve its within-cluster feature subpopulation.

- **C6, C38, C48:** MUA from uncertain refractory confidence, not established contamination. The method's confidence requirement is stronger than merely observing few short intervals.
- **C41:** NOISE from 1190.48-µs duration versus a 1150-µs maximum; the difference is less than one sample at 10,080 Hz. A one-sample threshold sensitivity changes it to MUA, with refractory uncertainty remaining.
- **C49:** NON-SOMA morphology, not noise. Enabling separate non-somatic purity labels gives NON-SOMA MUA because refractory evidence is uncertain. This does not establish an axonal/dendritic biological identity.
- **C1:** two-trough morphology fails the package noise rule; its earlier close-event ambiguity remains unresolved.
- **C18:** MUA; refractory confidence is uncertain. The combined population still requires event attribution.
- **C45:** MUA with evidence above the refractory limit, consistent with retaining the hold and considering a validated feature-defined split.

The package's refractory statuses are **5 pass, 29 uncertain, 10 fail**, with **12 uncomputed** because of low spike count. Its `fractionRPVs_estimatedTauR=1` in an uncertain case is not measured 100% contamination and is not Kilosort's R/Q.

## Important scope and implementation limits

All 56 clusters receive labels, but **12 clusters with fewer than 50 spikes have shape metrics skipped and fall back to NOISE**: C9, C10, C26, C27, C34–C37, C50, C53–C55. This accounts for 12 of the 18 NOISE labels; it is not independent proof of waveform artifacts. Counts in our comparison come from the original event arrays, because the package replaces low-count metrics, including its metric count field, with NaN.

The installed implementation automatically disables spatial-decay scoring for vertical pitches ≥30 µm; our pitch is exactly 30 µm. Drift and PC-distance criteria are off by default. Supplementary native-PC isolation calculations were run for all 44 eligible clusters and did not change labels when added, but some values are unavailable. NaN comparisons can leave a criterion unenforced, so absence of a failure is not verified isolation. C11 lacks both supplementary isolation values; C33 lacks isolation distance.

Acquisition overrides specify 10,080 Hz, 512 raw columns, zero sync channels and signed −0.6103515625 µV/count. Two non-somatic width thresholds expressed in samples were converted from their 30-kHz default durations. Actual export windows remain 61 samples with a 10-sample baseline. Raw extraction follows the package's `[spike−21, spike+40)` convention; shape metrics use unwhitened templates. Raw amplitude and SNR are sign-invariant; SNR uses MAD of the **averaged** baseline, not continuous noise, explaining its high values.

The 0.25-ms Kilosort censor default is retained, with no additional duplicate removal. Time metrics use first-to-last observed event, not an accepted analysis-exposure interval. No raw guard censoring, interpolation, time masking or scientific label adoption was applied. Original-source TSV writing was disabled, and each trial used a disposable sorter-input copy.

Sensitivity results are diagnostic, not tuning to recover a desired unit count:

- Allow uncertain refractory cases to pass: 15 labels change (listed in the report); no relaxation is adopted.
- Separate non-somatic purity labels: C49 changes to NON-SOMA MUA.
- Increase maximum duration by one sample: C25, C39 and C41 change from NOISE to MUA.
- Enable supplementary isolation criteria: no label changes, with missing-value caveats above.

## Validation and issues recorded

Verified original N2 output manifest and binary before execution and original output manifest after both runs. Independently reconstructed **53 raw peak-channel averages**, checked **44 computed SNR/amplitude metrics**, replayed all 56 classifications, checked all IDs/events and exclusion mapping, and verified installed package source bytes remained unchanged. The raw replay uses independently indexed original binary reads and SciPy detrending. Report charts were visually inspected and local links checked at freeze.

Installation required network permission; import required access to the dependency's user-profile `.cachecache` directory. No Windows protections were disabled. The first comparison validation correctly exposed that low-count SNR metrics are NaN; validation now distinguishes extracted waveforms from computed metrics. The empty `comparison` draft remains non-authoritative; use `comparison02`.

Official references: [Bombcell](https://github.com/Julie-Fabre/bombcell), [Python guide](https://github.com/Julie-Fabre/bombcell/tree/main/py_bombcell). Installed 0.94 source, rather than a moving documentation branch, owns the exact executed behavior.

## Recommendation before N3

Use Bombcell as a reproducible second assessment, but **do not replace our ledger with these labels**. It exposes specific disagreements and confidence limits; it does not justify automatically promoting holds or rejecting previously proposed candidates. Next reconcile polarity provenance and the small candidate-disagreement set, decide the refractory uncertainty policy explicitly, and then continue N3 with a documented, consistent assessment protocol. No subset or exposure policy has been accepted in this follow-up.
