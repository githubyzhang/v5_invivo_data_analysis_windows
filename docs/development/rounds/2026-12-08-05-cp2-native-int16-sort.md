# CP2: completed native-int16 shank0 sort

Date: 2026-12-08. User explicitly requested committing/pushing CP1 and proceeding with CP2. CP1 was committed and pushed as `8c649c4` before launch. One native-int16 sort completed; no curation or working-run replacement adopted.

[CP2 report](../../../results/extra4_shank0/cp2-validation01/index.html) · [new cluster inventory](../../../results/extra4_shank0/cp2-validation01/clusters.csv) · [result provenance](../../../configs/extra4_cp2_native_result.v1.json) · [authorized run configuration](../../../configs/extra4_shank0_cp2_native.json).

## Run and results

Fresh result: `results/extra4_shank0/cp2-native-int16-01/kilosort4`. Reused the package's unchanged shank1 binary/probe (project shank0), int16 ADC counts, package source ordering, all 3,000,000 samples and 512 input columns. Source1921 excluded as binary481, leaving 511 active channels. Scale 0.6103515625 and one sign inversion preserve input-referred negative-gain polarity. Sorter fs=10,000 Hz remains the explicit comparison setting; physical timing is 10,080 Hz. No temporal preprocessing or new quality mask.

The CP1 proposed configuration remains unchanged and preflight-only. A separate authorized CP2 configuration records the user's instruction. Fresh preflight passed before launch. The same root environment, source/version pins, RTX 5090, historical scientific settings except the necessary count-to-voltage scale, and historical seed policy were retained.

| Run | Events | Clusters | Automated good | Automated mua |
| --- | --- | --- | --- | --- |
| Historical `w7b-exclude248-01` | 38,687 | 58 | 19 | 39 |
| Native `cp2-native-int16-01` | 39,556 | 59 | 20 | 39 |

Kilosort reports 76.52 seconds runtime. These are final saved-event counts, not intermediate detection counts. The extra 869 events and one automated-good label do not establish an additional neuron or improved sorting. Cluster IDs are independent between runs. No correspondence or new candidate acceptance is claimed by CP2.

## Validation

The runner validated final sample indices, event/amplitude accounting, cluster labels, active-channel map, positions and resolved settings, then rechecked input pins and wrote the output manifest. `scripts/validate_cp2_native.py` independently verified:

- New output manifest and every payload hash; all historical baseline manifest payload hashes also match the frozen selection.
- Actual saved ops retain int16, CAR, sign inversion, scale 0.6103515625 and sorter clock 10,000 Hz.
- Source1921 is absent from the active mapping; the other 511 channels retain source-aligned geometry.
- Templates, amplitudes, positions and whitening matrices are finite. Per-cluster counts sum to all 39,556 saved events; all event indices stay within the original recording.
- Saved preprocessing has 3,000,000 samples × 512 int16 columns. Excluded column481 is zero throughout. This saved filtered/whitened representation is distinct from the original lossless count input and is not raw calibrated voltage.
- All pinned input files remain unchanged after sorting. No warning/error/traceback lines were found in the captured launch log; the optional GPU-utilization telemetry message does not affect computation.

The original source recordings were not opened for writing. Historical labels/results, CP1 evidence, native exports and accepted v1 release remain unchanged. The new cluster inventory explicitly marks every cluster as not reviewed.

Evidence includes `cp2-preflight01.json`, `cp2-preflight01.log`, `cp2-launch01.log`, the run contract/config/environment lock, sorter outputs/diagnostic plots, and the separate validation manifest. New generated results remain local under the established storage contract; Git metadata is not a backup of those artifacts.

## Next

CP3: compare the frozen historical result with this native-int16 result using source-aligned spatial waveforms, original event samples, population-level diagnostics and the same quality domains. Prioritize counterparts of the 11 accepted historical candidates and held pairs while accounting for all clusters. No automatic transfer of old acceptance labels and no pooling across runs.

CP2 configuration, validation script and documentation remain uncommitted for review; the user requested the preceding CP1 commit/push only.
