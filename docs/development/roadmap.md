# Windows Kilosort4 roadmap

Updated 2026-12-09. **Single current tracker.** Scope: native-int16 extra_4, 10,080 Hz, independent shanks first, followed by one joint four-shank comparison.

## Current state and decisions

- Workflow consolidation/code review and project cleanup are complete (`05af6dd`, `8d99ded`). N4 and its user acceptance were committed/pushed as `366ad3e`. The current completed round is [N5 shank3 sorting and protocol-v1 review](rounds/2026-12-09-11-n5-shank3-protocol-v1.md).
- **Shank0:** nine putative units and boundary/annotation exposure policy accepted; [acceptance registry](../../configs/extra4_shank0_native_curated.v1.json). The 56-parent ledger contains nine candidates, 29 holds and 18 withholds; accepted derived events total 18,121.
- **Shank1:** sorting and protocol-v1 review complete; seven accepted putative units, 11 holds and 15 withholds across 33 clusters. The seven-unit subset and proposed exposure policy **user accepted**; [N3 report](../../results/extra4_shank1/n3-report01/index.html) and [proposal](../../configs/extra4_shank1_n3_curation.proposed.json).
- **Shank2:** the reusable workflow completed sorting, Bombcell and bounded protocol-v1 review of all51 clusters: **14 accepted putative,21 hold,16 withhold**. The subset and boundary/shared-core exposure policy are **user accepted** ([registry](../../configs/extra4_shank2_native_curated.v1.json)); 25,135 retained events over 297.51785714285717 seconds; [N4 report](../../results/extra4_shank2/n4-review01/index.html), [manual ledger](../../configs/manual_decisions/extra4_shank2.v1.json) and [proposal](../../configs/extra4_shank2_n4_curation.proposed.json).
- **Shank3:** N5 complete through the [reusable runner](../CURATION_RUNNER.md): **10 accepted putative,22 hold,11 withhold** across43 clusters. Subset and boundary/shared-core-plus-shoulder exposure policy **user accepted**; [N5 report](../../results/extra4_shank3/n5-review01/index.html), [manual ledger](../../configs/manual_decisions/extra4_shank3.v1.json) and [proposal](../../configs/extra4_shank3_n5_curation.proposed.json). Accepted retained accounting:15,162 events /289.5079365079365s.
- **Next:** N6 independent-shank release assembly. All four subsets and exposure policies are explicitly user accepted. Shank1 and shank3 acceptance registries: [shank1](../../configs/extra4_shank1_native_curated.v1.json), [shank3](../../configs/extra4_shank3_native_curated.v1.json). Frozen proposal reports remain historical proposals; these registries record adoption.
- [Manual protocol v1](../CURATION_PROTOCOL_V1.md) and [thresholds](../../configs/manual_curation_thresholds.v1.json) are frozen. Holds are valid completed review outcomes. Exploratory shank0 subgroups remain unadopted.

## Agreed production sequence

| Round | State and outcome |
| --- | --- |
| N1 | Complete: source-keyed inputs, geometry, quality annotations and 10,080-Hz preparations. Original positive-scale preparations are historical preflights, not launch configurations. |
| N2 | Complete: corrected signed-scale shank0 run; nine-unit subset and policy accepted. |
| N3 | Complete: signed-scale shank1 sort, Bombcell and prospective manual review; subset/policy accepted. |
| Consolidation | Complete: shared execution, separate decision ledgers, two-shank regression. [Round and review](rounds/2026-12-09-08-workflow-consolidation.md). |
| N4 | Complete: shank2 signed-scale sort, Bombcell, full manual ledger and bounded follow-up;14 candidates,21 holds,16 withholds. Subset/policy accepted; derived release assembly in N6. |
| N5 | Complete: shank3 sort, Bombcell, full manual ledger and bounded shared-loss review;10 candidates,22 holds,11 withholds. Subset/policy acceptance pending. |
| N6 | Independent-shank release: reconcile explicit acceptances, derive events/durations, combined S1/S2/S3 report and reproducibility checks. |
| J1 | Joint preparation: validate one 2,048-channel input, geometry, exclusions, resources and cross-shank preprocessing. Extend the current 512-channel runner. |
| J2 | Joint sorting and correspondence against N6 using original samples and source-aligned waveforms. |
| J3 | Joint three-stage curation with reviewed cross-shank isolation checks and explicit subset/policy proposals. |
| J4 | Compare workflows and record the user's primary-result choice and accepted release. |

Each shank can split into sorting/evidence and manual review rounds. Completion means justified dispositions for every cluster, not zero holds or a target neuron count. Alternative sorts are not populations to pool. Joint means one run containing all four shanks, not four concurrent independent jobs.

## Execution boundaries and references

Use native-int16 ADC counts, signed scale **-0.6103515625**, `invert_sign=False`, and the runtime-guarded sorter. Keep original binary width and sample indices when excluding electrodes. No interpolation, zero filling or new destructive preprocessing is adopted. Exclusions are source-electrode-specific, not repeated binary indices across shanks. Historical source1921 maps from old shank0 binary248 to native481.

[Strategy](../CURATION_WORKFLOW.md) owns the three distinct result sets; [protocol](../CURATION_PROTOCOL_V1.md) owns manual decisions; [runner](../CURATION_RUNNER.md) owns execution; [Windows setup](windows-setup.md) owns environments/storage; [quality reference](../WINDOWS_QUALITY.md) owns calibration and annotation boundaries. Commit/validation is not scientific adoption. The [viewer guide](viewers.md) identifies the historical root launcher targets.

## Deferred work and preservation

<a id="held-cluster-review-sequence"></a>
HR1/HR2 and the survey are historical float16-derived assessments. The old HR3-HR7 and standalone CP5 schedules are superseded by N1-N6/J1-J4. W18 preservation/handoff follows the new final-release checkpoint; routine preservation continues throughout. Git does not back up ignored recordings/results.

Extra_5/6, stimulation analysis, wider SpikeInterface adoption, cross-recording matching and biological synchrony conclusions remain deferred. Native-int16 remains the adopted export format. The [separate detector guide](../CUSTOM_PIPELINE_WINDOWS.md) governs the Mac pipeline; full-2,048-channel coincidence semantics must not be reduced silently to a single shank.

## Historical checkpoints

<a id="planned-rounds-extra_4-through-a-full-recording-checkpoint"></a>
<a id="proposed-next-milestone-reviewed-four-shank-extra_4-release-v1"></a>
The historical float16-derived release had 41 accepted putative units; it is not replaced or pooled with native production. [Historical records and reports](../README.md#reports-and-sharing), [archive catalog](../../archive/README.md), and [all dated rounds](rounds/) retain the chronology. The [pre-cleanup roadmap](../../archive/docs/pre-cleanup-2026-12-09/roadmap.md) retains previous narrative summaries; it is not a second schedule.
