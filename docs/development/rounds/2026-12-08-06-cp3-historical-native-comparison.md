# CP3: historical versus native-int16 scientific comparison

Date: 2026-12-08. CP2 was committed and pushed as `adad8c4` before this user-authorized comparison. No new sorting, merges, unit acceptance or working-run replacement.

[Final comparison report](../../../results/extra4_shank0/cp3-comparison02/index.html) · [authored findings](../../reviews/2026-12-08-cp3-native-comparison-findings.md) · [all 117 clusters](../../../results/extra4_shank0/cp3-comparison02/clusters.csv) · [provenance](../../../configs/extra4_cp3_comparison.v1.json).

## Outcome

Compared every historical/native cluster pair (58 × 59 = 3422) and prepared 66 primary comparison evidence groups, a complete overlap matrix, and follow-up links for every historical shank0 collaborator-survey pair. Both runs' event waveforms are read from the same corrected raw-count reference and aligned by source channel, not binary index.

Population ±2-sample one-to-one timing overlap is 37,590 events: 97.164% of historical and 95.030% of native events. Exact / ±1 / ±3 counts are 31,905 / 37,493 / 37,611. Population timing is not neuron identity. The same historical interior domain and fixed quality masks were evaluated with matching exposure denominators; boundary omission counts are five old / seven native events. No event censoring was adopted.

Thirty-nine reciprocal pairs meet the stated strong-correspondence screen. Nine of 11 previously accepted candidates have strong counterparts: **5→6, 6→7, 10→11, 32→33, 33→34, 38→39, 39→42, 49→49, 50→50**. This supports continuity of evidence, not automatic native acceptance.

Two accepted candidates require focused review:

- **Old C1 → native C3:** 191 paired events, 79.25%/77.33% overlap, waveform r=0.987 and unchanged peak source; good→mua label change and 50/56 unmatched events warrant review. Broadly similar matched/unmatched mean shapes do not settle isolation.
- **Old C47 → native C47 is not a one-unit transfer:** native C47 contains 866 events matching held old C46, 180 matching accepted old C47 and 22 neither. The sets are disjoint, with no events matching both. Subgroup means differ substantially in amplitude on the same electrodes. Native C47 remains a review priority despite its automated good label; no population acceptance or split/merge is applied.

Additional redistribution includes old C0/C2 across native C0/C1/C2; old C18 across native C18/C20; old C19/C20 into native C21; and old C45/C48 into native C48. The findings record evidence, remaining ambiguity and follow-up recommendations, including sparse and boundary-only clusters. No corrected-input neuron total is inferred.

## Methods and validation

Methods are recorded in report `summary.json`: chronological one-to-one pair matching with ±0/1/2/3-sample tolerance; corrected-raw baseline-centered means from up to 128 rank-selected complete windows, up to 32 per quarter; spatial source alignment; paired matched/unmatched mean groups; all-cluster refractory/KS contamination and fixed-mask exposure annotations. Raw mean correlations use 12 nearby source electrodes and [-20,+40] samples. Pairwise matches are not additive across candidate pairs. Kilosort contamination estimates can exceed 100% and are not probabilities. The strong-correspondence rule is explicitly a screen, not curation.

`validate_cp3_native.py` checked 100 randomized matching cases against an independent dynamic-programming maximum-cardinality reference, bounded/monotone counts for all 3422 pairs, accounting for all 117 clusters, and three independent event-by-event raw-mean reconstructions. Both sort output manifests/payloads and the native input hash remain unchanged. Primary and exceptional figures were visually inspected; report links and final evidence hashes verified.

The final packet is **cp3-comparison02**. An intermediate draft `cp3-comparison01` is not authoritative: boundary-only clusters prompted explicit unavailable metrics and evidence cards instead of placeholder spatial peaks. Final tables retain those clusters, with no raw peak/location claim. Figure text encoding was corrected before freezing the final report. These reporting fixes do not alter original events or labels.

Implementation: `compare_cp3_native.py`, `report_cp3_native.py`, `validate_cp3_native.py`. No generic full-population coincidence/oscillation reanalysis, exhaustive manual event curation, or repeat-run variability estimate is claimed. The experiment compares complete workflows, not isolated rounding effects.

## Recommendation and next checkpoint

Native int16 integration is sound for continued work; preserve historical conclusions as evidence rather than discarding them. Recommend a focused native-run follow-up before proposing a replacement shank0 subset: review C3's changed events, C47's subgroups and the redistributed held neighborhoods. Present acceptance proposals explicitly after that review. Broader shank expansion can reuse the technical integration, but needs its own scientific review and an explicit production-clock decision.

CP3 artifacts and documentation remain uncommitted for user review. All prior acceptance policies, survey assessments, original data and results are preserved.
