# CP1: native int16 export and Kilosort integration

Date: 2026-12-08. The approved comparison plan was committed and pushed as `8780ef0` before this work. User authorized CP1 validation; CP2 sorting has not been launched.

[Preflight report](../../../results/extra4_shank0/cp1-native-preflight01/index.html) · [proposed run configuration](../../../configs/extra4_shank0_cp2_native.proposed.json) · [validation evidence](../../../results/extra4_shank0/cp1-native-preflight01/summary.json).

## Result and exact contract

The existing package 2.0.0 native shank1 bundle (project shank0) passes integration preflight. Reused the binary and probe unchanged, verifying their hashes and export metadata against the full-recording conversion audit. No float32 sorter input or historical-order binary was created.

| Property | Validated value |
| --- | --- |
| Binary | `data/conversion-v2-extra4-01/kilosort-int16/shank-1.bin`, 3,000,000 × 512 little-endian int16 ADC counts |
| Ordering / probe | Package ascending source IDs and matching probe, independently reconciled with historical electrode geometry |
| Exclusion | Source1921 → binary481; 511 active channels, 512-column input preserved |
| Reader scale | +0.6103515625 input-referred µV/count |
| Sign | `invert_sign=True`, applied once; effective signed calibration −0.6103515625 µV/count |
| Shift | None; no additional ADC offset or centering written into the binary |
| Sorter clock | 10,000 Hz, intentionally retained for this comparison |
| Physical clock | 10,080 Hz, from package metadata and used for physical-time reporting |
| Runtime | Root .venv, Kilosort4.1.7 and historical pinned dependencies/source; RTX 5090 matches historical GPU |
| Output | Proposed fresh `results/extra4_shank0/cp2-native-int16-01`; not created |

Installed Kilosort `BinaryRWFile` multiplies by scale before conversion to float32 tensors in the padded reader; `BinaryFiltered` selects active channels, applies sign inversion, subtracts each channel mean, then applies CAR/highpass. `uint16` has special midpoint handling, but our declared **int16** input does not. The package's gain metadata is not automatically applied by Kilosort.

Only resolved setting `scale` differs from the historical settings. Invocation changes include dtype and sign inversion; probe order and excluded column are translated by identity. The new configuration requests a saved preprocessed copy for later review. No thresholds, CAR, filtering, whitening, drift, seed policy or time masks were changed. Stored counts remain lossless integers; reader-side float arithmetic is normal sorter processing.

## Implementation and validation

`scripts/run_sorting.py` now explicitly supports native int16 plus package source ordering, while retaining the default historical float32/spatial-order path. Geometry remains checked against the independent retained routing map; the native calibration, export completion, sample count, physical clock, probe bundle and excluded source identity are checked. Binary byte counts use the declared dtype. Input/runtime/source pins remain enforced.

`scripts/validate_cp1_native.py` prepared the source-identity mapping and proposed config, then verified:

- Binary, probe and export metadata match the prior full-recording audit; pins unchanged after testing.
- Five actual recording windows, including beginning, a batch boundary, shared-loss region, middle and end: scaled counts equal raw-HDF5 calibration; signed values agree with corrected voltage within 0.0002 µV rounding tolerance.
- First, middle/shared-loss and final padded batches on both CPU and CUDA: exact agreement with independently calculated sign/centering/CAR; highpass output exactly matches an alternative signed-scale/no-inversion reader. All six outputs finite and shape 511 × 60,122. Direct slice reads also agree.
- Root runtime dependencies and sorter source hash match the historical contract, and GPU identity matches.
- Four runner tests pass, covering historical geometry on all shanks, package geometry on all shanks, swapped identities/coordinates, wrong exclusion, wrong scale/shift/sign and retention of the original shank1 contract.
- `preflight_only` config is accepted for validation but rejected by the launch path. This is a CP1 deliverable, not an authorized CP2 launch record.

These are real-input reader/CAR/highpass checks, not a full whitening/drift/clustering acceptance test. The earlier audit owns exhaustive 1.536-billion-value verification for this shank; CP1 reuses its verified hashes rather than claiming a new exhaustive source scan. No new package defect found.

## Next

CP2: after the user's instruction to proceed, record sorting authorization and revalidate pins, then run the one proposed native-int16 sort. CP3 compares it with the frozen historical result using source identities and original sample indices. Do not automatically transfer accepted cluster IDs, combine runs or infer that differences isolate float16 precision.

The comparison plan is committed/pushed; CP1 implementation, tests and documentation remain uncommitted for review. Original recordings, native exports and historical outputs are unchanged.
