# Shank0 gate evaluation and concrete threshold proposals

Date: 2026-12-09. State: retrospective numerical evaluation complete, threshold proposals awaiting review. The user authorized committing/pushing the previous draft, then evaluating shank0 before shank1.

## Commit and scope

Committed/pushed the lean/gate drafts as `b4f8c31` — “Draft compact rule-guided manual curation gates.” The new evaluation below is separate, uncommitted work. It does not adopt units, alter original assignments or launch shank1.

[Report](../../../results/extra4_shank0/gate-calibration02/index.html) · [56-cluster evaluation](../../reviews/2026-12-09-shank0-gate-evaluation.csv) · [threshold proposal](../../../configs/extra4_shank0_gate_thresholds.proposed.json) · [updated protocol](../../CURATION_PROTOCOL_V1.md) · [validation](../../../results/extra4_shank0/gate-calibration02/validation.json).

## What was evaluated

All 56 corrected-run parent clusters (39,325 events), all 1,540 unordered pairs for shape/coincidence screening, 94 selected competitor comparisons, and six prior exploratory partitions. Uses frozen raw-waveform review evidence and official polarity-aligned Bombcell outputs whose correspondence to corrected N2P is already validated. No full Bombcell rerun or new split was performed. This is calibration on the same shank used to develop the protocol, not independent validation. Prior manual proposals are descriptive references, not ground truth.

Concrete proposed values now appear in the compact protocol. Existing R/Q and Bombcell refractory screens remain unchanged. G1 borrows package morphology/amplitude criteria, with a one-sample duration uncertainty band. G4 proposes at least20 events in every quarter, centered waveform r≥0.90, anchor amplitude ratio≤2 and local centroid separation≤30um. G5 fixes a competitor-selection and coincidence-review rule, with silhouette bands as descriptive support rather than a hard isolation gate. G6 uses any flag for annotation review and 1% or five peak-guard events for priority, with any boundary/shared-core event also prioritized. G7 proposes minimum refit ARI≥0.95 and at most1% low-posterior assignments.

These are not uniformly established biological limits. All44 measured amplitudes exceed40uV; no whole cluster exceeds amplitude ratio2 or centroid separation30um. Those bounds cannot be validated as discriminators here. The centroid is computed only on fixed eight-channel neighborhoods, not a global drift estimate. No safe artifact fraction or universally reliable neuron-separation threshold was established. Concrete procedural triggers preserve manual interpretation rather than pretending to resolve those uncertainties numerically.

## Findings and sensitivity

| Screen | Outcome |
| --- | --- |
| G1 waveform numbers | 37 pass, 4 review, 3 borderline uncertain, 12 unavailable |
| G2 R/Q | 18 pass, 30 fail screen, 8 unavailable |
| G3 Bombcell refractory | 5 pass, 10 fail, 29 uncertain, 12 unavailable |
| G4 stability | 32 pass, 5 review, 19 uncertain from inadequate quarter support |
| G5 exploratory combined diagnostics | 1 support, 25 review, 30 uncertain; do not use this as an automatic isolation decision |
| G6 quality annotations | 31 unflagged, 15 annotation review, 10 priority review |
| G7 six partitions | Five pass proposed mechanical stability; C45 fails. None receives full scientific split approval from this check. |

C33/C38 fall below quarter correlation0.90 despite previous candidate proposals; raising the threshold to0.95 flags seven of the nine. Preserve these disagreements for manual explanation rather than tune them away. C25/C39/C41 widths are within one sample above1150us; original Bombcell labels stay unchanged. C49 remains a morphology review case.

Eight pair warnings exceed the unique-event coincidence rule. C1/C7 contributes23 pairs but has centered mean-waveform correlation about−0.008; this is a review warning, not a merge recommendation. C43/C46 reproduces the known coincidence concern. Requiring all chosen neighbors to pass silhouette would numerically support only one parent; that automatic policy is not proposed. Low common-channel coverage and low event counts remain unavailable evidence, not failures.

C29 passes partition stability while its biological identity remains unresolved. ARI0.99 would additionally flag C30/C40; posterior ambiguity≤0.5% would additionally flag C40. Sensitivity CSVs retain all affected IDs. No error rates, accuracy or optimal thresholds are claimed.

## Validation, reproducibility and next step

Original corrected-sort manifest checked before/after. Original review and subgroup manifests verified. All56 event counts/G3 statuses replayed, 201 finite quarter correlations independently recomputed, and 20 triggered/control pair cases independently brute-forced. Input hashes and proposal ledger are pinned. Both generated figures were visually inspected. The initial calibration01 stopped on a missing guard metric for boundary-only events; complete calibration02 preserves unavailable values instead of zero-filling them.

Scripts: `evaluate_shank0_gates.py` and `report_shank0_gate_calibration.py`. G4 uses frozen time-spaced review samples (up to32 per quarter,128 overall), not newly extracted all-event means. G5 uses balanced time-spaced samples up to256 events per cluster on actual common PC channels. Pair fractions count unique event participation on each side, unlike all-pair CCG counts. Source arrays and prior decision ledgers remain unchanged.

Next: review/approve or amend the threshold proposal and protocol, then reconcile explicit manual exceptions within the bounded review and freeze rules for prospective shank1. Current nine-candidate and three-subgroup proposals are not automatically accepted or revoked. New evaluation artifacts remain local/ignored by Git; methods and the numerical ledger are tracked candidates for the next commit.
