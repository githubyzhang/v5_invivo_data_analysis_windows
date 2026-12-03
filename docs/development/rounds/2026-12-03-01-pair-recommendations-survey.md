# Pair recommendations and local decision survey

Date: 2026-12-03. State: synthesis and survey implemented; numerical and JavaScript checks passed; user decisions pending. No scientific adoption or source mutation.

The user requested recommendations for each pair, reasons and an HTML survey. [Report and decision form](../../../results/extra4/pair-decisions01/index.html). The 113 comparisons cover 133 clusters, including 73 of the 89 holds and accepted/withheld comparison populations. The other 16 holds are listed separately. Pair identity review does not complete all held-unit curation.

| Recommendation | Pairs |
| --- | ---: |
| Keep separate populations; no merge | 70 |
| Keep whole clusters separate; investigate coincident events | 2 |
| Test a split-neuron hypothesis before considering a merge | 6 |
| Investigate internal subgroup, not whole-cluster merge | 2 |
| Identity unresolved; targeted isolation review | 8 |
| Identity unresolved; sparse evidence | 4 |
| Retain current exclusion of unsupported comparison populations | 21 |
| **Total** | **113** |

No immediate adopted merge is recommended. The six split-neuron diagnostic priorities are shank1 c9/c10 and c16/c17; shank2 c4/c5; shank3 c0/c3, c1/c2 and c12/c13. These are hypotheses, not six proven split neurons; distinct dominant features are counterevidence in several cases. Event-attribution priorities are shank0 c43/c44 (49 near-coincident pairs; 119 short intervals in an unmodified union) and shank2 c0/c1 (eight near-coincident pairs with previously documented attribution ambiguity).

Pair decisions are separate from individual acceptance. This round recommends retaining existing individual dispositions while recorded purity/quality questions remain unresolved. Shank0 c0/c2 have stable 90-um peak separation and prior feature separation; neither is promoted by this evidence alone. Frozen v1 remains 41 putative units.

## Evidence and validation

Synthesized W8/W9/W10 and W16A/B/C waveform/feature evidence, the validated spatial supplement, current W17 dispositions and HR2 findings. Inspected all prior pair panels in contact sheets and the six split-hypothesis panels at full resolution, alongside spatial metrics, quarter peaks and earlier authored findings. Spatial layouts were inspected in the previous round. This is not exhaustive fresh event attribution or a substitute for HR3–HR5.

New histograms consistently use B minus A, original events within +/-500 samples, and 10-sample bins. Exact close counts (absolute lag <=2 and <20 samples) and hypothetical-union short adjacent intervals are separate metrics. No deduplication or time mask is applied. All 113 histograms/counts/unions were independently reproduced using brute-force event differences; prior metrics matched where available. Source hashes and evidence paths passed. No chance correction, causal/synchrony claim, fixed distance threshold or numerical identity classifier is introduced.

## Decision collection

Choices begin unanswered. Pair recommendations include reasons, next actions, spatial/timing/feature panels and current unit limitations. Individual choices are stored once per run-qualified cluster. Merge preferences remain pending diagnostic validation and group reconciliation. Merge-chain/separation conflicts and new-acceptance policy requirements are flagged. No automatic edits to sorting files occur.

**Download decisions JSON before closing.** Browser caching is best-effort. Reload the JSON to resume; give Finn its saved path for reconciliation. Responses are not sent to a server or automatically visible to Finn. Exports identify the exact report and run-qualified pairs/units. Import rejects mismatched reports, unknown identities, missing records and invalid choices. No decision is silently applied to v1.

The browser tool's URL policy blocked local-file preview; no alternate browser route was attempted. Isolated Node JavaScript/DOM-contract tests passed for blank defaults, explicit recommendation selection, unit independence, acceptance warnings, JSON export/import, draft restoration, invalid/malformed imports, HTML escaping, merge-chain conflicts and storage-denied fallback. **Rendered browser layout and actual browser download interaction were not verified.**

Implementation: `scripts/pair_decision_assessments.py`, `scripts/build_pair_decision_report.py`, `scripts/pair_decision_survey.html`. Checks: `scripts/validate_pair_decision_report.py`, `scripts/test_pair_decision_survey.cjs`. [Numerical validation](../../../results/extra4/pair-decisions-validation01.json), [provenance](../../../configs/extra4_pair_decisions.v1.json). Builder refuses an existing output directory.

Next: user reviews/exports decisions; reconcile pair/group/unit choices and agree on diagnostic follow-ups before applying changes. HR3–HR5 remain planned, not completed by this synthesis. No commit or push performed.
