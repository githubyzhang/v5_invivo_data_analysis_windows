# N3 — shank1 sorting and prospective protocol-v1 curation

2026-12-09. User authorized N3 after accepting the nine-unit shank0 subset and exposure policy. Shank0 reconciliation/acceptance was committed and pushed as **188fa18** before N3. This round completes sorting, automated Bombcell assessment and bounded manual proposals; **shank1 subset/policy acceptance remains pending**.

[Report](../../../results/extra4_shank1/n3-report01/index.html) · [33-cluster ledger](../../reviews/2026-12-09-n3-shank1-proposals.csv) · [proposal registry](../../../configs/extra4_shank1_n3_curation.proposed.json) · [validation](../../../results/extra4_shank1/n3-report01/validation.json).

## Three separate results

| Stage | Result |
| --- | --- |
| S1 Kilosort | **11,365 events /33 clusters:9 good,24 mua** |
| S2 Bombcell | **4 GOOD,1 MUA,27 NOISE,1 NON-SOMA** |
| S3 manual v1 | **7 proposed putative,11 hold,15 withhold** |

Proposed putative clusters: **1,4,7,10,11,24,25**; **10,583 events**. Holds:3,5,6,9,15,16,17,23,26,27,29. Withholds:0,2,8,12,13,14,18,19,20,21,22,28,30,31,32. No merges, splits, event deletion or label replacement occurred. Withholding unsupported sparse populations does not establish that their events are non-neuronal. Holds are completed unresolved dispositions under the protocol's stopping rule.

## Input and execution

New run `results/extra4_shank1/n3-signed-scale-01`, [authorized configuration](../../../configs/extra4_shank1_n3_signed.json). Native package `shank-2.bin`,3,000,000 samples,512 channels, **all512 active**, package source-ascending order,10,080Hz. No source exclusion was transferred from shank0. The original N1 preparation remains unchanged.

Used `run_native_signed.py` with scale **-0.6103515625 uV/count**, `invert_sign=False`, no shift. All three actual reader stages, including whitening/drift, passed the runtime polarity guard. Kilosort4.1.7 settings, geometry, source mapping, output arrays and input pins verified. No extra preprocessing, interpolation or time mask was applied to sorting.

Official Python Bombcell0.94 received a disposable copy of the corrected run with **templates unchanged**; no extra polarity flip. Signed raw calibration and the shank0 scientific parameter values were retained. Spatial-decay scoring is disabled by the installed package for30um geometry; drift/distance classification is not enabled. No duplicate removal, time censoring or original TSV writes. **23 of27 NOISE labels are low-count metric skips**, not demonstrated artifacts. Refractory status:4 pass,5 uncertain,1 fail,23 unavailable. Replayed30 extractable raw means,10 eligible amplitude/SNR calculations and all33 classifications; all10 eligible raw/template correlations were positive.

## Protocol application and manual exceptions

Frozen v1 hashes and thresholds are unchanged. Evidence includes all33 full packets, six inventory pages, six internal-feature pages, exact up-to20 evenly spaced eligible events per cluster (**373 selected events**),13 flagged-category raw examples,528 pair screens and39 selected pair panels. Raw means use up to128 events and quarter means up to32 separately from the visual sample. Missing metrics remain unavailable, not passes. Numerical gate outcomes and manual exceptions are distinct ledger fields.

- **C1/C10:** calibrated raw means/samples show a dominant negative spike and recovery despite Bombcell counting two template troughs. Manual morphology exceptions and refractory-uncertainty exceptions are recorded; automatic NOISE labels remain unchanged.
- **C4:** one declared follow-up tested its visible feature branch. The diagnostic regions (1874/213 events) have the same source600 peak and near-overlapping raw waveform/footprint, with PTP104.8/98.7uV. Retain the whole cluster; the arbitrary diagnostic cut is not a proposed split or two-neuron claim.
- **C9/C10:** common-PC silhouette0.323 supports feature separation, but a5-sample alignment shift increases full-map correlation from0.182 to0.519 and aligns central shapes more closely. Independent neuron identity is unresolved. Retain better-supported C10; hold C9. No merge or claim of two accepted neurons.
- **C24:** centered quarter correlation0.887662 remains below0.90. Eight-electrode review shows preserved central spike with changing background/later components; amplitude ratio1.183 and centroid shift2.07um support a temporal exception. No window or threshold change.
- **C24/C25:** silhouette0.212 remains uncertain. Distinguishable common-PC populations,60um peak separation, different footprints and failing combined refractory R0.504 support retaining separately by manual exception. Other selected comparisons generally lack sufficient counts/common channels; this is a bounded-isolation limitation, not perfect isolation.
- **C7/C25:** their single short intervals remain event-level caveats. C7 has differently sized components14samples apart; C25 has a3-sample broad/double-component episode that could include repeat detection. Population evidence supports proposals, not certification of every event; no automatic deletion. C25's Bombcell refractory confidence remains uncertain.
- **C28:** two unexplained short intervals, failed Q and official refractory-confidence failure support withholding the whole cluster. Potentially neuronal events are preserved.

All remaining sparse/ambiguous clusters have individual reasons and stopping status. No subgroup adoption is proposed and G7 is not applicable to unchanged parent assignments. Visual review covered inventory, exact raw samples, internal structure, candidate unit panels, every flagged raw panel and the targeted pair/follow-up figures; not all39 pair panels are claimed as exhaustively inspected manually.

## Shank1 exposure-policy proposal

Propose retained half-open samples **[100,2999900)**, with boundary exclusion applied to events and duration, and other quality warnings retained as annotations. Shank1 sidecar has no shared-core samples; there are no peak-guard events on any reviewable cluster. Three neighborhood-guard events occur in C5/C7. Candidate clusters have no boundary detections, so the proposed domain retains all **10,583 candidate events** over **297.599206349 seconds**. Acceptance of the shank0 policy does not adopt this shank1 proposal automatically.

## Validation, corrections and preservation

Verified33 unique parent rows and11,365 source events, complete candidate exception coverage, all528 near-coincidence counts by independent brute force, exact agreement of39 selected pair sets, exact visual sample selection/waveform replay, finite quarter-correlation replay,120 original-HDF5 ADC windows, original input/run hashes, frozen protocol hashes and local report links. Output manifests and source pins are recorded in the proposal registry.

An initial gate-summary cluster-count variable was accidentally reused as a pair sample count; the actual33 numerical rows were intact. Corrected in fresh **n3-gates02**, now independently checked against source IDs and ledger count. Initial C4 diagnostic plot had an incorrect y-axis viewport; corrected in fresh **questions02** and visually inspected. `n3-gates01` and `questions` remain non-authoritative development attempts. These corrections changed no data, sort, thresholds or metric results.

Reproduction scripts: `run_n3_bombcell.py`, `review_n3_native.py`, `evaluate_n3_gates.py`, `review_n3_focused.py`, `review_n3_questions.py`, `review_n3_visual_samples.py`, `validate_n3_bombcell.py`, `report_n3_protocol_v1.py`, `validate_n3_protocol_v1.py`. Use the root sorter environment; Bombcell scripts use `.venv-bombcell` with `-X utf8`. Fresh destinations are required. Original and historical files remain unchanged; generated result directories are ignored by Git and require separate backup.

Next: review the seven-unit proposal and shank1 exposure policy. N4 shank2 is the next planned sorting/curation round; it was not launched here.
