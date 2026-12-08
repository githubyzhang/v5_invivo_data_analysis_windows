# Historical versus native int16 Kilosort workflow comparison

Date: 2026-12-08. Revised to the user's explicit direction: native lossless int16 is the intended Kilosort input moving forward; the isolated effect of float16 rounding may remain unanswered. Planning only. No sorting launched or new scientific decisions adopted.

## Question and first checkpoint

How do detections, cluster structure and evidence for previously reviewed units compare between the existing historical result and a new sort using the conversion package's native lossless int16 export?

Start with **shank0, all 3,000,000 samples**, and the same excluded electrode, source1921. Use the frozen `w7b-exclude248-01` result as the historical baseline, including its 11 accepted v1 candidates and held-pair evidence. This is an end-to-end workflow comparison, not a precision-only causal experiment. Differences may reflect precision, representation, ordering or execution variability.

There is **no corrected-float32 bridge, no historical-order float32 export, and no planned fresh old-input sort**. Existing float32 voltage conversion remains useful as a calibrated waveform reference for review, not as new sorter input. Float32 is a supported historical format; native int16 is the user's chosen future workflow.

## Input and integration contract

| Item | Historical baseline | New workflow |
| --- | --- | --- |
| Sorter input | Existing float32 binary derived from float16 voltage | Package 2.0.0 native little-endian int16 ADC-count binary |
| Ordering | Historical spatial/pad order | Package ascending source-ID order, unchanged |
| Probe | Historical matching probe | Matching package probe; verify source identities and physical geometry |
| Exclusion | Source1921 = binary248 | Same source1921 = binary481; retain full 512-column width |
| Units/polarity | Input volts; scale 1,000,000; invert_sign false | ADC counts; explicitly validate scale and sign handling before sorting |
| Samples | Original 0–2,999,999 | Same original sample indices; no resampling |
| Runtime/settings | Frozen historical contract | Same Kilosort version, settings and environment where applicable; record all necessary integration differences |

Reuse the verified package export at `data/conversion-v2-extra4-01/kilosort-int16/shank-1.bin`, its matching probe and export metadata. Package shank1 is project shank0. Confirm hashes against conversion acceptance and validate exclusion translation. Do not rewrite the binary into historical order. If re-export becomes necessary, use the installed package and fresh output paths.

The package does not apply negative gain to int16 counts. The physical calibration is **−0.6103515625 input-referred µV per count** (1 V / 4096 / −400). CP1 must inspect the installed Kilosort reader's scale/invert-sign semantics and demonstrate the intended effective calibration on actual input excerpts. Do not blindly copy scale 1,000,000 from voltage input, apply sign inversion twice, or assume gain metadata is consumed automatically. Any reader-side scaling leaves the on-disk input int16. The exact invocation is a CP1 deliverable, not assumed validated by this plan.

For this first comparison, retain historical sorter fs=10,000 Hz so the new export does not also introduce a clock-setting change. Explicitly record this override of the package's 10,080-Hz metadata. Report physical seconds using 10,080 Hz. The production-clock decision remains separate; this does not assert that the actual sampling clock is 10,000 Hz.

Keep historical CAR, filtering, whitening, drift, detection parameters and seed policy unless an integration change is required and documented. No new temporal masking, interpolation or zero filling. Pin complete resolved settings from `results/extra4_shank0/w7b-exclude248-01/run_contract.json`, runtime versions, sorter source and GPU. Validate the runner's int16 support and source-ordered geometry rather than bypassing its current float32/spatial-order checks. Preserve global probe coordinates and verify their relation to the historical local geometry.

## Revised rounds

| Round | Work | Exit condition |
| --- | --- | --- |
| CP1: native export integration and preflight | Validate existing package binary/probe/metadata, translate exclusion by source ID, implement tested runner support for int16/source ordering, verify reader calibration and document every setting difference. Pin the historical baseline and fresh new-run configuration. | Reviewable validated native-int16 run contract; no float32 bridge or sorting. |
| CP2: new native-int16 sort | Run one new full-duration shank0 sort in a fresh directory. | Validated outputs, event accounting, warnings, runtime and hashes; original baseline untouched. |
| CP3: historical-versus-new review | Compare all clusters and population-level results, emphasizing counterparts of the 11 accepted v1 candidates and prior ambiguous pairs. | Source-aligned correspondence ledger, waveform/timing evidence, limitations and expansion recommendation; no automatic adoption. |

The four-run A1/B1/A2/B2 design is removed. If interpretation is limited by suspected nondeterminism or a technical discrepancy, propose a targeted repeat with its purpose before extending the run set. A single new run cannot quantify repeat variability, and differences must not be attributed solely to float16 rounding.

## Comparison methods

- Compare spike sample indices directly. Report exact matches and one-to-one matching at a predeclared ±2-sample tolerance, with ±1/±3 sensitivity. Prevent repeated use of an event; report agreement relative to each population without treating either as ground truth.
- Translate binary columns through source-channel IDs before waveform or spatial comparisons. Cluster IDs are run-specific. Use multichannel spatial waveforms and timing to identify candidates; allow split, merge and unresolved correspondences.
- Report total events, automated labels, refractory/contamination measures with definitions, spatial support, amplitude, temporal stability and quality exposure. More automated good clusters is not sufficient evidence of improvement.
- Evaluate both sets of events against the same corrected calibrated raw reference, with matched and unmatched events explicitly sampled. This review reference does not create a float32 sorting arm.
- Compare full-recording results and matched historical analysis domains separately. Use identical frozen quality intervals for stratification and matching event/exposure denominators. Distinguish event-center from waveform-support overlap.
- Historical accepted/held decisions remain evidence, not labels automatically transferred to new clusters. Never pool clusters across runs into one production result.

## Decision after the checkpoint

Assess whether native-int16 integration is technically sound and which earlier scientific conclusions remain supported, change or require review. Existing results remain preserved; no requirement to prove them wholly invalid or reproduce every cluster exactly. Review consequential differences without optimizing for a preferred neuron count.

After CP3, propose expansion to shanks1–3 using native int16, with explicit channel-quality, production-clock, working-run and curation decisions. The package's losslessness does not repair existing raw zero/shared-loss intervals. No commit/push or execution is implied by this plan revision.
