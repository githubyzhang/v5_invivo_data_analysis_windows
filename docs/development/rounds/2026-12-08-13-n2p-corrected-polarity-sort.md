# N2P: validated signed-scale correction and fresh shank0 comparison

Date: 2026-12-08. State: integration correction implemented, fresh sort completed and compared; no new scientific subset adoption. The user authorized correction, validation and a fresh shank0 run while preserving N2, and requested a later discussion of native-int16 export suitability.

[Comparison report](../../../results/extra4_shank0/n2p-comparison02/index.html) · [full-array validation](../../../results/extra4_shank0/n2p-exact-validation01.json) · [corrected configuration](../../../configs/extra4_shank0_n2p_signed.json) · [provenance](../../../configs/extra4_shank0_n2p_comparison.v1.json).

## Fix and regression gate

The new versioned runner, `scripts/run_native_signed.py`, calibrates native ADC counts using **scale −0.6103515625 µV/count, invert_sign=False, no shift**. This carries the negative gain through every reader even where installed Kilosort 4.1.7 omits the inversion flag. The historical runner, production helper, old configurations and installed Kilosort sources remain unchanged.

`scripts/native_signed_reader.py` guards every `BinaryFiltered` construction during sorting. It rejects positive scale, double inversion or nonzero shift. The completed run recorded three actual readers—preprocessing, drift estimation and post-drift detection—all with the required signed scale and no inversion. This checks actual objects, not merely saved settings.

Four regression tests passed: all 4096 ADC codes and expected negative slope after centering; the actual installed post-drift constructor path; rejection of the old positive-scale convention; rejection of double inversion. The constructor regression reuses frozen drift to avoid sorting during the test. The subsequent full production run recomputed preprocessing and drift normally.

Fresh run: **`n2p-signed-scale-01`**. Input bytes, 10,080-Hz rate, source1921 exclusion (native column481), all 3,000,000 samples, geometry, software, thresholds, batch settings and seed policy match N2. Only `scale` and `invert_sign` intentionally change. No temporal masking or resampling was added.

## Result: detection and clustering are exactly unchanged in this rerun

| Result | Original N2 | Corrected N2P |
| --- | ---: | ---: |
| Events | 39,325 | 39,325 |
| Clusters | 56 | 56 |
| Automated good | 18 | 18 |
| Automated MUA | 38 | 38 |
| Active channels | 511 | 511 |

This is stronger than matching totals. Full-array checks establish:

- **Exactly equal:** spike times, cluster assignments, spike-template assignments, amplitudes, channel mapping/positions, PC channel indices, whitening matrices and template similarities. Automated label TSVs are byte-identical.
- **Exactly sign-reversed:** templates and PC feature values.
- **All 1,536,000,000 stored preprocessing values** are the int16 sign reversal of N2, checked over the complete file.
- Independently replayed four corrected saved-preprocessing windows from the new run's saved operators, checking the physically correct reader path and output quantization.

Consequently every N2 cluster corresponds to the **same-numbered corrected cluster with identical event membership** in this particular rerun. The report also supplies all cross-run timing matches and calibrated raw waveforms. Correlation/timing matching alone would not prove identity; here exact full event-array equality establishes the correspondence. This does not establish that polarity is irrelevant for other recordings or settings.

## Implications for review and Bombcell

The detected populations and raw-waveform evidence underlying the N2 proposals are unchanged. There is no need to redo the full-cluster review solely because of changed event membership: membership did not change. However, **the nine candidates and analysis policy remain proposals**, not accepted units.

The polarity-aligned Bombcell trial's input templates, event times/cluster IDs, amplitudes, mapping, positions and inverse whitening matrix are exactly equal to the corrected run's actual exports. Its earlier alignment is now supported by a real corrected sort rather than only a disposable-template adjustment. Its PC values have the opposite global sign, which preserves the pairwise distances used by the supplementary isolation metrics. No new Bombcell execution was claimed, and its threshold, low-count, spatial-decay and refractory-confidence caveats remain.

Use the corrected run for subsequent native shank0 work. The original N2 remains the explicit comparator and historical evidence. No old report, label, manifest, binary or viewing copy was overwritten.

## Validation, preservation and next steps

Preflight verified input hashes, geometry, export calibration and runtime versions. The production runner verified event/label accounting and settings, recording the actual-reader contract before freezing its output manifest. Comparison replayed R/Q labels, saved preprocessing and calibrated raw waveforms, and verified both complete run manifests before and after analysis. Full-array equality checks are in the separate receipt linked above. No commit or push was requested in this round.

The confirmed polarity defect is resolved for this signed-scale integration without modifying installed Kilosort. Before N3, reconcile the remaining Bombcell/review policy questions; then prepare a **new signed-scale shank1 configuration** using this guarded runner. N1's preserved positive-scale preflight configurations are historical preparation and must not be launched unchanged. New shank2/shank3 configurations will need the same integration validation.

Deferred discussion explicitly recorded: **Is native-int16 the right export type?** The present export preserves all 12-bit ADC levels exactly; the defect concerned downstream calibration/sign propagation. A later discussion should compare ADC-count int16, centered signed-count int16 and calibrated float32 with respect to calibration metadata, polarity, supported readers, storage and interoperability. No data-type change was made here.
