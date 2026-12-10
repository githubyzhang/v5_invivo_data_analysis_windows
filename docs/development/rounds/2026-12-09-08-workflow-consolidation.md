# Workflow consolidation before N4

Date: 2026-12-09. Authorized: commit/push N3, then build a reusable workflow with separate manual decision ledgers and shank0/shank1 regression checks. N3 was committed and pushed as `6a3b80e` (`N3 Shank1 sorting and prospective protocol v1 curation`). No N4 sort or new scientific adoption was performed.

## Implementation

The [runner reference](../../CURATION_RUNNER.md) owns commands and scope. Added a shared entrypoint for guarded sorting, configured Bombcell execution, raw/quarter/spatial/PC evidence, v1 gate calculations, ledger rendering and validation. Numerical thresholds are read from the frozen approved JSON. Bombcell parameters have a complete versioned snapshot, rather than depending on remembered overrides.

Manual decisions migrated verbatim into separate [shank0](../../../configs/manual_decisions/extra4_shank0.v1.json) and [shank1](../../../configs/manual_decisions/extra4_shank1.v1.json) ledgers. Internal-structure observations are explicit data, not hardcoded cluster IDs. The shank0 ledger references its existing acceptance registry; shank1 has no acceptance registry. Reports cannot silently promote proposals to accepted units.

## Validation

Both saved sorts were reused without sorting again. Fresh Bombcell assessments and waveform evidence were rebuilt in new directories. Original data, selected-run arrays/labels, prior reports, manifests and protocol files remain unchanged.

| Check | Shank0 | Shank1 |
| --- | --- | --- |
| Sort inventory | 56 clusters /39,325 events | 33 clusters /11,365 events |
| Fresh Bombcell labels | 5 GOOD /32 MUA /18 NOISE /1 NON-SOMA | 4 GOOD /1 MUA /27 NOISE /1 NON-SOMA |
| All pair rows /selected comparisons | 1,540 /94 | 528 /39 |
| Rebuilt raw unit arrays | 56 match | 33 match |
| Official numeric Bombcell fields | All 30 match | All 30 match |
| Manual dispositions | 9 candidates /29 hold /18 withhold; nine accepted | 7 proposed /11 hold /15 withhold; none accepted |

Numerical gate, pair and quarter results reproduce frozen-v1 baselines. Migration preserves all original reasons and exceptions. Regression revealed that the early shank0 evidence CSV used uncentered quarter correlations; current evidence uses the centered v1 formula. Both formulas are explicitly checked against identical raw arrays. This changes the early descriptive field, not the frozen-v1 gates or dispositions. Shank0 pair figures now use the frozen-v1 selected set rather than its older preliminary screen.

Thirteen workflow contract tests cover run/cluster/event mismatches, duplicated IDs, missing reasons, invalid adoption, observation types, path containment, overwriting, protocol hashes, numerical drift and polarity receipts. Four existing signed-reader tests cover ADC calibration, double inversion and the real post-drift reader. All pass.

Development attempts under `workflow-consolidation01` are retained. Only the final linked reports and validation receipts below are the round deliverables. Intermediate attempts caught and corrected a parameter/status variable collision and a Python module name shadowing Bombcell before successful replay. Empty-window warnings from Bombcell remain expected for boundary-only populations, with unavailable metrics preserved.

## Deliverables and limits

- [Shank0 consolidated report](../../../results/extra4/workflow-consolidation01/shank0-final/index.html), [shank1 consolidated report](../../../results/extra4/workflow-consolidation01/shank1-final/index.html).
- [Shank0 regression](../../../results/extra4/workflow-consolidation01/shank0-final-regression.json), [shank1 regression](../../../results/extra4/workflow-consolidation01/shank1-final-regression.json).
- [Round validation receipt](../../../results/extra4/workflow-consolidation01/validation.json).

The new sort branch delegates to the already validated signed runner; no GPU sort was repeated in this consolidation. The complete automated evidence/assessment path was exercised on both saved runs. Manual interpretation, scientific acceptance and any derived split/merge remain explicit. N3's seven-unit subset/exposure policy still needs user acceptance. N4 remains the next planned shank round after this checkpoint, not launched by this work.

## Pre-commit code review

User requested code review and commit after inspecting the consolidation report. Review covered the runner, contract validation, Bombcell adapter/replay, numerical gates, evidence builders, report renderer, regression validator, configurations and tests.

Fixed the following gaps before committing:

- A new sort could target a different directory than the workflow selected. The runner now rejects this before launching sorting.
- Replay lacked direct evidence cluster/count/source/position checks. These now bind the evidence inventory to the selected run. Every stage also consumes one captured manual ledger, and provenance includes protocol, thresholds, Bombcell profile and acceptance registry.
- A historical ledger comparison used `zip` without a length check, potentially missing extra rows. Complete row coverage is now required; missing waveform links also fail report generation.
- A zero correlation was treated as false when ranking evidence pairs, incorrectly placing it below negative values. Ranking now preserves zero and deterministic ties. Constant centered waveforms return unavailable rather than NaN correlations.

Seventeen workflow tests and four signed-reader tests pass. Fresh replay of both shanks and full numerical/raw-array/Bombcell/ledger regression passed again: [shank0](../../../results/extra4/workflow-code-review01/shank0-regression.json), [shank1](../../../results/extra4/workflow-code-review01/shank1-regression.json). No scientific decisions changed. Existing consolidated reports remain preserved. No new sort was needed; the fresh-sort destination rejection is tested without GPU execution. The retained limitation is unchanged-parent independent-shank scope, as documented in the runner guide.
