# Published converter acceptance and extra_4 precision audit

Date: 2026-12-08. Scope: test PyPI distribution `cnea-v5-data-conversion==2.0.0` in a fresh Windows environment and compare raw, old float16 and new converted data. No Kilosort sorting, unit adoption or original-file changes are authorized by this diagnostic round.

The user identified a float16 precision problem and supplied Monday's published replacement. Read the detailed guide included in the installed wheel before using its APIs. Installed into root `.venv-conversion-v2` (Python 3.12.10), separate from existing detector/sorter environments. Network-sandbox installation initially failed DNS; the approved network-enabled retry succeeded. NumPy 2.5.5 and h5py 3.16.0; `pip check` passed.

[Comparison report](../../../results/extra4/conversion-v2-audit01/index.html), [local package feedback](../../reviews/2026-12-08-converter-v2-package-feedback.md), [provenance](../../../configs/extra4_conversion_v2_acceptance.v1.json).

## Calibration and output contract

Raw `extra_4.h5`: `signals`, uint16, (4096, 3,000,000), chunks (4096,1000). Historical `extra_4_signals.h5`: `signals`, float16, (2048, 3,000,000). The first 2048 raw acquisition channels are active in vivo; unused channels are not exported.

Explicit test settings: 12-bit ADC, **1 V** span, zero ADC-voltage offset, signed gain **−400**, input-referred float32. The arithmetic reference is `(float64(code) / 4096) / -400`. The zero-offset historical formula is checked numerically; this is not an independent hardware-offset calibration. Physical fs=10,080 Hz is metadata only: all original sample indices are retained with no resampling, baseline subtraction, filtering or masking.

New outputs live only in `data/conversion-v2-extra4-01/`: `extra_4_input_volts_float32.h5` and four `kilosort-int16/shank-N.bin` files with probes/export metadata. The voltage file is about 16.32 GB; each uncompressed int16 binary is 3.072 GB. Full float64 conversion is unnecessary for the test: all-code float64 calibration is tested synthetically, while the independent real-recording reference uses float64 arithmetic.

Int16 stores unchanged ADC counts, not input voltage. The package's defaults (3.3 V, ADC voltage for voltage conversion), public shanks 1–4, source-ID column ordering and retained global probe x coordinates must not be confused with our earlier conventions. All electrode coordinates match the prior mapping after subtracting global shank x origins. The [crosswalk](../../../results/extra4/conversion-v2-audit01/channel-order-crosswalk.csv) translates all 2048 source identities. Old exclusion columns 248 (shank0), 54/148 (shank2), and 259 (shank3) become 481, 216/81 and 509 respectively. This translation does not re-adopt those exclusions for new data.

## Validation and interpretation

27 synthetic checks cover all possible ADC levels, float32/float64, ADC/input-referred voltage, nonzero offsets, negative gain, source protection, structural/range/dtype rejection, completed/interrupted resume, corruption rejection, all four export modes and uncommitted-tail recovery. Kilosort 4.1.7's actual CPU reader/probe loader checks seven synthetic and four real bundles at three windows each. No GPU sorting was performed.

The full-recording comparison independently checks 6.144 billion active-channel values against raw-code calibration and checks every value in the four int16 binaries against the mapped raw codes. Error statistics, exact historical-formula mismatches and raw-changing adjacent samples hidden by float16 are recorded in [comparison-summary.json](../../../results/extra4/conversion-v2-audit01/comparison-summary.json); per-channel results are also saved. Full SHA-256 plus size/mtime before and after establish original raw and historical HDF5 preservation. New outputs have full hashes.

The input-referred ADC step is 0.6103515625 µV. Across all 4096 possible codes, float16 after this calibration retains 2911 distinct values; float32 retains all 4096. This confirms lost code distinctions, not a count of lost spikes or neurons. The effect on unit recovery requires a controlled rerun.

Measured across the actual recording: old float16 RMS error **0.272446 µV**, maximum absolute error **0.915527 µV**; float32 maximum error **0.000111759 µV** relative to the float64 reference. All old values exactly match the historical float16 formula. Of 5,730,553,599 changing adjacent raw sample pairs, **16,335,518 (0.285060%)** became identical float16 values. Raw input contains 3417 distinct codes, spanning 0–3628; the 2911-versus-4096 comparison above describes the full possible transfer function, not observed occupancy. Every new voltage value and mapped binary count passed independent comparison. Source SHA-256, size and mtime are unchanged.

The longest historical shank3 shared core (samples 994383–1011521 exclusive) remains flat in raw integer codes: about 91.687% channel-sample occupancy in runs of at least ten equal samples for both raw and old values; about 92.031% raw zero codes. No float16-only flat occupancy was found in that interval. This one-interval check neither recomputes all quality guards nor identifies the hardware cause. Correcting precision will not restore signal absent from raw data.

Voltage conversion took 180.6 s; four-shank export took 38.9 s with internal readback. Used source-aligned 2048×1000 voltage blocks and LZF; these are local timings, not a default-settings benchmark. The confirmed package issue is stale pre-publication wording in its installed README. No numerical conversion defect was found in the tested scope; feedback distinguishes integration hazards from defects.

## Current scientific status and next steps

Preserve W17's 41-unit release, held-cluster reviews and survey unchanged as historical evidence from float16-derived input. Their original acceptance records remain intact, but they are not the final validated interpretation of corrected raw data. Defer further old-input curation/adoption pending this conversion reassessment.

Next: re-audit quality on corrected data; define a controlled new sorting contract (binary ordering, int16 units/scale, negative-gain polarity, physical versus nominal fs, and fresh exclusion evidence); run a bounded corrected-input comparison before broader resorting/re-curation. Do not reuse old cluster IDs or import prior event decisions as new truth. This round does not establish that every prior candidate is invalid or that all old artifacts were conversion-induced.

Implementation: `scripts/audit_conversion_v2.py`, `scripts/check_conversion_kilosort_reader.py`, `scripts/report_conversion_v2.py`. Outputs and environment are ignored by Git. No commit/push or external bug report performed.
