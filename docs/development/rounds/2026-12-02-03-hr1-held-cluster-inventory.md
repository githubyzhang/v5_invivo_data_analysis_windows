# HR1 - Held-cluster inventory and targeted review plan

Date: 2026-12-02. State: inventory implemented and validated; targeted follow-up planned, no new curation decisions.

The roadmap priority change was committed and pushed as `b975a44` before HR1 began. This round reconciles all 89 held clusters from the frozen W17 ledger against the corrected report: 38/13/19/19 on shanks0/1/2/3. They comprise 21 automated-good and 68 mua clusters, with 48,783 original sorter events. These are not additional accepted units or retained analysis events.

Deliverables: [review report](../../../results/extra4/hr1-held-inventory01/index.html), [versioned 89-row plan](../../reviews/2026-12-02-hr1-held-review-plan.csv), [36 review groups](../../../results/extra4/hr1-held-inventory01/review_groups.csv), and [coverage/checks](../../../results/extra4/hr1-held-inventory01/checks.json). Every row preserves shank/run/cluster identity, original reason, label and event count; adds a question, targeted follow-up, existing waveform/packet references, task-group/context IDs and review status. Rows remain `hold_deferred`, `planned_not_reassessed`, with no adoption change.

| Shank | Holds | P1 | P2 | P3 | Original held events |
| --- | ---: | ---: | ---: | ---: | ---: |
| 0 | 38 | 14 | 15 | 9 | 20,411 |
| 1 | 13 | 3 | 7 | 3 | 1,471 |
| 2 | 19 | 11 | 4 | 4 | 15,738 |
| 3 | 19 | 5 | 6 | 8 | 11,163 |
| Total | 89 | 33 | 32 | 24 | 48,783 |

P1 prioritizes event attribution or population identity; P2 addresses refractory/isolation, quality or neighborhood uncertainty; P3 emphasizes sparse-support limitations. These are workflow priorities within a shank, not scores of neuron likelihood. The 36 groups are explicit planning assignments derived from recorded reasons, not an automatic classifier. Some group cases sharing a question without asserting they are a neuronal pair. Context cluster IDs belong to the selected run; historical control correspondence is explicitly labeled.

## Next execution: HR2

Start shank0 P1 with c43/c44's 49 near-coincident pairs and the c12/c13, c29/c30, c31, c40 and c45/c48 internal-population questions, followed by c41/c42 and c52/c53 overlap. Reuse saved subgroup identities, raw windows and full-feature evidence before extracting additional context. Forced partitions are diagnostics, not neuron labels; near-identical overlapping windows are not independent evidence of duplicates. Then cover every P2/P3 case, allowing explicit residual holds where evidence cannot resolve isolation.

HR3-HR5 retain the planned shank order. Later priorities include shank1 c24's close pairs; shank2 c0 and c10/c11/c14/c16/c24 short-interval/quality questions; shank3 c1/c2, c12/c13 and the c15 subgroup relative to accepted c16. Use shank3's existing all-time/away evidence and matched exposure as diagnostics, not automatic policy transfer. Full-2048-channel coincidence semantics and unavailable assessments remain explicit. The plateau audit supplies context, not proof of hardware saturation or a new mask.

## Validation and limits

`scripts/plan_hr1_holds.py` refuses existing output/ledger paths, requires exact hold membership with no duplicates, checks context IDs, joins run identities/reasons exactly, and verifies all referenced evidence targets. Source pins cover 45 files and are checked unchanged after generation. The output manifest and tracked provenance identify the planning packet. Independent readback checks the generated membership, counts, original labels/events, links and manifest separately from task-group construction.

`scripts/validate_hr1_plan.py` passed independent checks against the original selected-run `spike_clusters.npy` and `cluster_KSLabel.tsv` for all 89 counts/labels, exact hold identities/reasons, task-group coverage, summary arithmetic and all 309 local report links. Source pins and the packet manifest verify unchanged. [Independent checks](../../../results/extra4/hr1-validation01/checks.json) and [tracked provenance](../../../configs/extra4_hr1_plan.v1.json) record this scope. No expensive source-recording rehash or waveform recomputation was needed for inventory planning.

This is review planning based on prior records, not a new visual adjudication or fresh waveform/quality analysis. No unit promotion, merge, split, deduplication, censoring, sorter rerun or policy change occurred. All original data, accepted v1 results and historical reports remain unchanged. HR6 retains the explicit acceptance checkpoint; HR7 creates a new revision only if changes are accepted. W18 preservation follows the curation checkpoint. HR1 changes are left for the user's normal review/commit workflow.
