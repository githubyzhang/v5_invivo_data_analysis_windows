# Native-int16 input audit: converter correct, Kilosort sign propagation defect confirmed

Date: 2026-12-08. State: read-only audit completed; production correction and rerun not yet implemented or adopted.

The user requested verification that the installed conversion package supplies correctly interpreted Kilosort input, particularly with gain −400. [Audit receipt](../../../results/extra4_shank0/n2-polarity-audit03/audit.json) · [reproduction script](../../../scripts/audit_n2_polarity.py).

## Converter and calibration

Yes: `scripts/audit_conversion_v2.py` called installed **cnea-v5-data-conversion 2.0.0** in `.venv-conversion-v2` to prepare `data/conversion-v2-extra4-01/kilosort-int16/`. The current installed version and source-file hashes match the original acceptance record. N2 uses that package's `shank-1.bin`; its complete binary hash still matches the frozen configuration.

The export deliberately preserves ADC counts and polarity. Gain −400 is calibration metadata, not an operation applied to binary values. The explicit export contract says `units: ADC counts`, `count_offset: 0`, `polarity: unchanged ADC polarity`. Codes 0–4095 are represented exactly in signed int16. Source-channel ordering comes from the package bundle map.

For this 1-V, 12-bit, zero-offset recording:

`input_microvolts = count × (1 / 4096) / (−400) × 1e6 = count × (−0.6103515625)`.

An increase of 100 ADC counts therefore corresponds to a decrease of 61.03515625 input-referred microvolts, before centering/filtering.

Four 256-sample windows, spanning the start, interior and end, were freshly checked for **each of all four shank binaries** using the installed Kilosort int16 reader and original raw HDF5. Every count and mapped channel matched exactly. This is bounded source replay, not a new full-recording raw comparison. A correctly configured filtered reader also matched the signed calibration before high-pass/whitening, allowing 0.001 µV for float32 mean-reduction rounding.

## Confirmed installed Kilosort 4.1.7 defect

N2 requested `scale=+0.6103515625`, `invert_sign=True`. That combination is mathematically correct **if the flag is applied throughout**.

Installed `kilosort/run_kilosort.py` passes `invert_sign=invert` to preprocessing and the initial drift reader. However, the second `BinaryFiltered` construction inside `compute_drift_correction`, at line 731, omits it. The returned reader defaults to **False** and feeds saved preprocessing, spike detection and subsequent sorting. Saved `ops['invert_sign']=True` therefore does not prove actual downstream reader behavior.

The audit exercised the actual installed `compute_drift_correction` constructor path, replacing only drift recomputation with reuse of N2's frozen drift estimate. It observed **True in the drift reader and False in the returned detection reader**. This was not a new sort or a patch to installed files.

For four batches (0, 12, 25, 49), the audit replayed the actual reader and a correctly inverted reader using saved whitening, high-pass and drift values. In four 256-sample interior sections, N2's `temp_wh.dat` matched the non-inverted replay **exactly after the saved ×200/int16 quantization**. Correlation was approximately +0.999998 against that path and −0.999998 against the intended polarity. The two reader outputs were opposite in sign within numerical tolerance.

This explains the template polarity mismatch observed in the Bombcell trial. It is a sorting-input propagation defect, not merely a display convention or a converter gain error. An upstream report independently describes the same missing argument: [Kilosort issue 1051](https://github.com/MouseLand/Kilosort/issues/1051). Local runtime evidence establishes the finding irrespective of that issue's status.

## Correction to earlier validation and implications

Earlier CP1/N1 reader checks directly constructed correctly configured readers; they did not test this later reconstruction. Config/ops checks in N2 also did not catch the omitted argument. Those checks remain accurate for their bounded scopes, but **did not establish end-to-end polarity correctness**. The previous Bombcell report's unresolved polarity mechanism is now identified by this amendment; frozen reports and manifests remain unchanged.

The N2 and CP2 native-input conclusions require reassessment under a corrected, validated sorting path before production adoption. This finding does not establish that all detected events are artifacts, nor how many clusters would change after correction. Inverting exported templates for Bombcell aligns their display/classification polarity but does not repair or validate the earlier sorting process. Do not automatically transfer those labels to a corrected sort.

The historical float16-derived runs have different input calibration and remain preserved evidence. Their actual polarity must be assessed separately rather than inferring their behavior from native ADC-count input.

## Tested candidate workaround and next gate

A diagnostic-only configuration using **signed `scale=−0.6103515625` with `invert_sign=False`** traversed both installed reader constructors and reproduced the correctly polarized filtered batch. It avoids relying on the dropped flag. This was a bounded reader-equivalence test using frozen drift, not a full corrected sort or production acceptance.

Next: implement a versioned integration correction, add an actual returned-reader regression check, validate preprocessing/drift/detection consistency, then run a fresh corrected shank0 sort and compare it before resuming N3. A tested upstream fix is another option, but installed packages must not be silently patched. No raw data, installed sources, existing sorter outputs, proposals or labels were changed in this audit.

Draft audit01 stopped at a nonexistent reader `.close()` method; audit02 exposed float32 centering differences of 0.00024414 µV against a too-tight tolerance. Audit03 corrects those audit-only issues and is the authoritative completed receipt. All original N2 manifest files and the input binary hash were reverified after the checks.
