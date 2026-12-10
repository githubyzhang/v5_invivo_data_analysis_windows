# Frozen protocol v1 and shank0 reconciliation

2026-12-09. User approved the proposed thresholds, requested commit/push of the evaluation, a v1 freeze and shank0 reconciliation before shank1.

## Status and result

- Evaluation committed/pushed as `2c02042`; approved protocol freeze committed/pushed as `9adc643`.
- [Protocol v1](../../CURATION_PROTOCOL_V1.md) and [thresholds](../../../configs/manual_curation_thresholds.v1.json) are pinned by the [freeze record](../../../configs/manual_curation_protocol.v1.json). UTF-8/LF canonical hashes tolerate Git newline conversion. Method changes require another version.
- [New reconciliation report](../../../results/extra4_shank0/protocol-v1-reconciliation01/index.html), [complete tracked ledger](../../reviews/2026-12-09-protocol-v1-shank0.csv), [gate resolutions](../../../results/extra4_shank0/protocol-v1-reconciliation01/manual-resolutions.csv).
- All 56 original parents / 39,325 events accounted for: **9 proposed putative candidates, 29 unresolved holds, 18 withheld whole clusters**. No proposal-count change. Candidates: **6, 7, 11, 32, 33, 38, 41, 48, 49**.
- Protocol approval is recorded. **No native unit subset, assignment edit or exposure policy adopted.** Shank1 was not run.

## Bounded manual reconciliation

Preserved numerical gate outcomes are separate from explicit manual resolutions. All non-passing G1/G3/G4/G5/G6 screens on proposed candidates have explanations; passing R/Q is not treated as biological proof. All remaining parents retain their specific prior reasons, gate outcomes and stopping status. Existing full-cluster and focused evidence was reused after manifest and exact event-identity verification.

New follow-up questions and findings:

1. **C33/C38 quarter stability:** inspect all eight fixed electrodes in the unchanged approved window. Minimum centered correlations remain 0.851/0.855, below 0.90. Central timing/morphology persists while background/later components vary; anchor amplitude ratios 1.083/1.041 and local centroid shifts 3.15/6.93 um support a manual temporal exception. Numerical failures were not changed or thresholds narrowed.
2. **C1/C7 near-coincidence:** all 23 pairs enumerated; eight time-spaced raw episodes inspected. Source12/source268 show differing or opposite components on shared background; one common PC channel is insufficient to establish independence. Retain C7 as the supported population, but **C1 remains unresolved and could contain related/duplicate activity**. Do not count C1 as an additional neuron, merge the pair, or remove those events from C7. This does not certify every C7 event.
3. **Quality exposure:** 25 additional shared-core/neighborhood examples inspected across four pages, supplementing existing peak-guard and short-event panels. Localized spikes coexist with background excursions, flat segments and ambiguous detections. Keep population proposals with annotations; no automatic safe fraction or blanket claim that flagged events are neuronal. C32's incomplete boundary event remains covered by the separate boundary-policy proposal.

C41 retains a one-sample width exception; C49 retains a non-somatic morphology caveat. C6/C38/C41/C48/C49 retain explicit Bombcell refractory-uncertainty exceptions, not claims of contamination below 10%. Missing or uncertain common-PC separation remains visible rather than being converted to a numerical pass. The 94 numerically selected pairs were not all newly inspected manually in this round; prior targeted evidence and bounded neighbor screening are the stated scope.

The original nine-candidate population contains 18,122 events. The existing proposed boundary-only analysis domain would retain 18,121; this is not an adopted count or exposure policy. Other quality warnings remain annotations under that proposal.

## Subgroups and stopping rule

C13-A (402), C30-A (1,784), C40-A (185) remain **conditional recovery candidates**, separate from the nine whole-parent candidates. Parent rows remain held. Full subgroup Bombcell classifications and a complete resulting-population v1 ledger are unavailable; refractory-only checks must not be presented as full classifications. No subgroup assessment exception or assignment change is adopted. C45 fails the approved split-stability screen. The preserved subgroup report supplies the other unresolved/withhold reasons.

This completes the bounded parent reconciliation. Holds are valid dispositions, not an obligation to continue searching. Reopen only for new evidence, a method defect or an agreed question. The next checkpoint is review of this ledger and the separate exposure policy; N3 remains the next production round, using v1 prospectively when authorized.

## Validation and reproduction

[Validation receipt](../../../results/extra4_shank0/protocol-v1-reconciliation01/validation.json): approved thresholds match their evaluated proposal; canonical freeze hashes verified; original run, calibration, full-cluster and subgroup manifests verified; 56 unique parents and event counts checked against actual assignments; candidate exception coverage checked; sampled indices verified against source cluster membership; C1/C7 pairs independently brute-force checked; 16 new raw windows matched original HDF5 ADC values exactly; all report links resolve.

New scripts: `scripts/reconcile_protocol_v1_evidence.py` prepares bounded evidence in a fresh destination; `scripts/report_protocol_v1_reconciliation.py` builds the explicitly authored manual resolutions and report. Both guard against overwriting the current deliverables. To reproduce, choose fresh output/ledger paths. The direct-HDF5/link validation was an additional read-only acceptance check, recorded in the receipt. New visual selection indices are saved; earlier full-cluster visual packets are reused, not represented as newly exhaustive event review.

Original recordings, binaries, sorting labels/assignments, previous reports and frozen manifests remain unchanged. Generated results are ignored by Git; committing scripts and the ledger does not back up the local report/images.
