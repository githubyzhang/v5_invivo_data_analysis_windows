# N1: native-int16 production setup at 10,080 Hz

Date: 2026-12-08. User authorized committing/pushing CP4 and the documentation cleanup, then N1 setup. The preceding work is pushed as **d5fd1d1** (`CP4 focused native review and production roadmap cleanup`). N1 prepares inputs/configurations and validates readers; it does not run Kilosort sorting or adopt units/exposure policies.

[Preflight report](../../../results/extra4/n1-production-preflight01/index.html) · [setup provenance](../../../configs/extra4_n1_production_setup.v1.json) · [exclusion evidence](../../../results/extra4/n1-production-preflight01/exclusions.csv).

## Production contract

Use the existing verified package native-int16 binaries, ascending source-channel order, separate matching global-coordinate probes, and the original 3,000,000-sample axis. Both sorter and physical rates are **10,080 Hz**, giving 297.619047619 seconds. `nominal_fs_hz` remains the runner's legacy field name but now equals the physical rate. Historical and CP2 configurations remain unchanged at 10,000 Hz.

| Project shank | Package bundle | Excluded source IDs | Native binary columns | Active channels | Prepared configuration |
| --- | --- | --- | --- | --- | --- |
| 0 | shank-1 | 1921 | 481 | 511 | [N2](../../../configs/extra4_shank0_n2_native.proposed.json) |
| 1 | shank-2 | none | none | 512 | [N3](../../../configs/extra4_shank1_n3_native.proposed.json) |
| 2 | shank-3 | 872, 353 | 216, 81 | 510 | [N4](../../../configs/extra4_shank2_n4_native.proposed.json) |
| 3 | shank-4 | 2045 | 509 | 511 | [N5](../../../configs/extra4_shank3_n5_native.proposed.json) |

These retain the selected historical source exclusions because the corrected raw audit confirms persistent impairment, not because old binary numbers carry across. Corresponding padded raw-guard coverage is about 79.75%, 52.57%, 91.99% and 49.58% for sources 1921, 872, 353 and 2045 respectively. These are diagnostic guard fractions, not measured neuronal recording availability or a universal exclusion threshold. Shank1 remains all-channel; shared episodes require separate review.

Each configuration is **preflight_only**: it passes preparation but is rejected by the sorting entry point. Subsequent N2–N5 authorization should create a separate authorized configuration, retaining the preflight artifact and using the specified fresh destination. No production result directory is created in N1.

Reader calibration is positive 0.6103515625 microvolts per ADC count with one sign inversion, no shift: effective input-referred voltage is -0.6103515625 microvolts/count. This preserves the signed -400 gain convention. Counts must not be treated as volts or scaled again as historical float32 data.

Scientific settings are inherited from each corresponding historical selected run, with only `fs` and `scale` changed. Native dtype/sign invocation changes are explicit; saved preprocessing is enabled for diagnostics on every shank. `batch_size=60000`, `nt=61`, `nt0min=20`, seed policy, thresholds and drift settings remain as recorded. These fixed sample counts now represent 5.95238 seconds, 6.05159 ms and 1.98413 ms respectively. The 300-Hz highpass and 0.25-ms duplicate-spike setting retain their physical definitions; installed Kilosort applies its own sample rounding. No extra filtering, interpolation, zero filling or time censoring is introduced.

## Downstream audit and preparation

| Component | Finding / production handling |
| --- | --- |
| `run_sorting.py` | Supports native-int16 per-shank inputs and explicit fs override. Existing file remains unchanged; all configurations pin it and source/runtime dependencies. Joint input remains J1 work. |
| `review_sorting_baseline.py`, `validate_sorting_baseline.py`, `curation_review.py` | Historical raw reader assumes float32 and x1e6; baseline also requires old detector nominal fs and historical channel-order guards. Do not run these unchanged on production data. N2 must validate its native report adapter. |
| `review_cp4_native.py` | R/Q uses 10,000 Hz and the descriptive <20-sample short-ISI rule for CP2. Do not reuse those constants as production physical-time thresholds. |
| `build_w12_curated.py`, `build_w16d_curated.py` | Historical float32, 10,000-Hz nominal time/rate/bin assumptions. Preserve for historical reproduction; new derived outputs require a production-aware path at N6. |
| `native_production.py` | New tested primitives enforce clock/calibration, extract calibrated complete-event waveforms, compute physical seconds/rates, include the partial final second bin, apply physical ISI thresholds and merge sample-based guard intervals. |

At 10,080 Hz, a 20-sample gap is **below** 2 ms; 21 samples is not. The new helper uses the physical threshold rather than silently reusing `<20`. One-second bins contain 10,080 samples, with a 6,240-sample final bin (0.619047619 seconds); rates divide by actual exposure. Original integer sample indices remain authoritative.

Native quality packets are rebuilt from the already verified corrected-raw interval audit and keyed by **source electrode**, with per-channel guard coverage checked against all 2,048 audit rows. The audited definition remains exact flat runs of at least 10 samples, padded by 500 samples per side, clipped and merged. Padding is therefore 49.60317 ms per side; it is not silently redefined as exactly 50 ms. Shared-core arrays use at least 256 of the original 512 channels, independent of exclusions. These are annotations only. Complete 201-sample waveform context uses [100,N-100); no event deletion is adopted by that extraction limit.

The historical full-2,048-channel detector coincidence warnings came from float16-derived data and its old nominal clock. They are **unavailable as native-production annotations**, not silently retimed or marked clean. Recomputing that detector feature would be a separate validated step; clipping/shared-core diagnostics remain available from the corrected raw audit. Shank3 core/shoulder exclusion remains a future explicit subset-policy decision.

## Validation and limits

Eight focused tests pass: four production helper tests and four existing runner tests, including rejection of wrong clocks/calibration, physical ISI boundaries, final-bin exposure, source geometry and exclusion mapping. Real-input preparation verifies pinned binary/probe/export/reference hashes, runtime versions and sorter source. Reader/preprocessing checks cover all four shanks on CPU and CUDA at 10,080 Hz. Detailed counts and results are in the setup provenance and report.

This validates configurations, calibration, mapping, raw waveform extraction, corrected guard projection and reader/CAR/highpass behavior. It does not claim full whitening/drift/clustering validation or a native curation report that has not yet been generated. N2 must inspect actual saved settings/outputs after sorting and validate its native evidence adapter before scientific review. Historical artifacts are preserved; no environment or installed Kilosort changes are made.

Next: N2 fresh shank0 production sort and full-cluster curation, rematching CP4 populations by source-aligned waveform/event evidence. N1 changes remain uncommitted for review.
