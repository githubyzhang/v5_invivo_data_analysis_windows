# CP3 findings: historical versus native-int16 shank0

The new native workflow preserves most event timing and many spatial waveforms, but some cluster populations change materially. It is technically suitable for continued evaluation; it is **not yet an accepted replacement curated result**. All historical decisions remain intact. No new unit count is adopted.

## Population agreement

The historical exclusion run has 38,687 events / 58 clusters; native int16 has 39,556 / 59. At ±2 original samples, one-to-one population timing matching finds **37,590 pairs**, covering **97.164% of old events** and **95.030% of native events**. Exact matching finds 31,905; ±1 finds 37,493; ±3 finds 37,611. Timing alone ignores spatial/cluster identity, so these are population agreement statistics, not counts of matched neurons.

The common interior domain [100, 2,999,900) contains 38,682 old / 39,549 new events; five / seven boundary events are outside it. Interior ±2 matching finds 37,585 pairs. In the identical 1,603-sample shared-flat core, old/new event centers number four/three. These small core counts neither explain the overall difference nor establish absence of other artifacts. Source1921 guard overlap remains contextual, never a recording-wide censor.

All **3,422 cross-run cluster pairs** were compared; all **117 clusters** have inventory, best-candidate and quality metrics. **39 pairs** pass the reciprocal two-way screening rule (≥80% event overlap each way and raw-waveform r≥0.9). This rule describes correspondence, not single-unit purity or acceptance. A strong primary match can coexist with important secondary contributions, as native C47 demonstrates.

## Previously accepted candidates

Nine have strong reciprocal correspondences and unchanged raw peak-source location:

| Historical | Native candidate | Old-event overlap | Native-event overlap | Raw waveform r |
| --- | --- | --- | --- | --- |
| 5 | 6 | 93.52% | 98.56% | 0.973 |
| 6 | 7 | 98.38% | 95.20% | 0.983 |
| 10 | 11 | 96.58% | 94.56% | 0.973 |
| 32 | 33 | 99.89% | 99.98% | 0.984 |
| 33 | 34 | 99.92% | 100.00% | 0.980 |
| 38 | 39 | 93.14% | 86.10% | 0.963 |
| 39 | 42 | 98.25% | 96.01% | 0.983 |
| 49 | 49 | 99.77% | 100.00% | 0.965 |
| 50 | 50 | 99.78% | 99.33% | 0.967 |

Recommendation: prioritize these nine for a later native-run acceptance review, carrying forward evidence rather than copying labels. Small unmatched groups remain inspectable; a high match fraction does not prove every new event is valid. Raw mean differences include event selection and timing shifts, not just conversion arithmetic.

**Historical C1 → native C3** is a plausible counterpart, but needs targeted event review. It shares 191 events (79.25% of old / 77.33% of native), waveform r=0.987 and the same spatial peak. Fifty old events and 56 native events are unmatched within this pair. Their sampled means remain spike-like and broadly similar, so missing/reassigned detections are a more useful hypothesis than disappearance of the population. The automated label changes good→mua, while Kilosort's contamination table reports 0% for both; these outputs must be kept distinct, not inferred from each other. Adjacent intervals <20 samples increase from one to two. Review the changed events and local competitors before recommending acceptance.

**Historical C47 is not a standalone counterpart of native C47.** All 180 old C47 events are present, but native C47 has 1,068 events. Independent membership accounting gives **866 matching held old C46, 180 matching accepted old C47, zero matching both, and 22 matching neither**. The old-C47 subgroup has a distinctly larger sampled raw waveform than the old-C46 subgroup on the same electrodes. That supports a real change in population composition; it does not alone prove two neurons rather than amplitude subgroups of one neuron. Native C47's good label and 19.6% Kilosort contamination estimate cannot resolve this. Earlier review recommended keeping old C46/C47 separate. Recommendation: hold native C47 from acceptance pending event-feature/isolation review; do not absorb the historical hold into the accepted subset by copying a label.

## Held-pair and other population changes

- **Old C0/C2 neighborhood → native C0/C1/C2:** old C0 mostly maps to native C0; old C2 mostly maps to native C2. Native C1 additionally matches 439 old-C0 and 370 old-C2 events pairwise and peaks at source8, between their raw peak positions. These pairwise counts are not assumed disjoint. Preserve the previous evidence that old C0 and C2 were spatially distinguishable; the new partition needs its own isolation review. No whole-population merge is recommended.
- **Old C18 → native C18/C20:** 427 and 510 pairwise event matches respectively, both with strong raw similarity. This is evidence of a changed split, not two newly proven neurons.
- **Old C19/C20 → native C21:** 601 / 340 pairwise matches. Native C21 has 46 adjacent intervals <20 samples and an automated contamination estimate of 412.9%. Keep this population unresolved; the estimator can exceed 100% and is not a literal probability. Do not accept a union based on timing correspondence.
- **Old C45/C48 → native C48:** 295 / 112 pairwise matches. The old subgroup question remains relevant; native C48 is mua with five short intervals and a high automated contamination estimate. No acceptance or whole-cluster merge recommendation.
- **Old C16/native C19, old C30/native C30 and old C9/native C10:** partial matches or changed waveforms warrant event-membership review rather than automatic identity transfer.
- Sparse and boundary populations remain explicitly unresolved. Old C36 has no timing counterpart under this screen; that is not proof of a missing neuron. Old C35/C54/C57 and native C37/C54/C58 lack complete centered raw context. Their coincident boundary times do not establish meaningful neuronal correspondence; waveform/spatial metrics are unavailable, not zero or fabricated peaks.

The prior-pair table covers every shank0 pair in the collaborator review. It identifies the two pairs whose best candidates converge (46/47 and 45/48). The complete pair matrix also exposes secondary redistribution beyond these best-candidate links. Historical hold reasons are retained in the inventory for context; they are not silently promoted or copied into new labels.

## Recommendation and limits

Continue with native int16 as the intended input workflow, while retaining the historical result as evidence. Before accepting a new shank0 subset, do a focused follow-up on native C3, native C47's subgroups, and the redistributed held neighborhoods above. Then present an explicit proposed native subset and matching analysis policy. Do not regard 20 automated good clusters as 20 curated neurons or interpret the one-cluster increase as one additional neuron.

Other shanks can later use the same technical integration, but their scientific comparison is not established by shank0. The physical-clock production decision remains explicit and separate. There was one run per workflow; observed differences cannot be assigned solely to float16 precision versus ordering or execution variability.

Raw means use corrected calibrated counts for both runs, up to 128 selected events per mean; sparse unmatched means can be dominated by individual events. Quarter comparisons use up to 32 events each. Numerical screening covers all clusters; targeted visual inspection emphasizes accepted candidates and redistributed groups, rather than claiming every individual spike was manually curated. Full-population coincidence/oscillation guards were not rerun. All originals, sorter labels, release policies and prior survey responses remain unchanged.
