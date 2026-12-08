# N2P: Bombcell/manual reconciliation and held-cluster actions

Date: 2026-12-08. State: proposal complete, no scientific adoption. Git was clean at entry; the prior polarity correction and Bombcell trial were already committed. This round is uncommitted pending the normal user workflow.

[Report](../../../results/extra4_shank0/n2p-reconciliation01/index.html) · [56-cluster proposal ledger](../../reviews/2026-12-08-n2p-reconciliation.csv) · [validation](../../../results/extra4_shank0/n2p-reconciliation01/validation.json) · [builder](../../../scripts/reconcile_n2p_curation.py).

## Evidence and scope

This reconciles the frozen manual review with the polarity-aligned Bombcell trial. N2P's exact event/assignment equality makes same-numbered N2 evidence applicable; its templates equal the aligned Bombcell inputs. This is not a fresh Bombcell execution. Raw manual waveforms were already signed-calibrated. Both internal-feature panels were visually revisited; global PC sign reversal does not alter separation. No new split or event-attribution analysis is claimed.

The user's subsequent format discussion settled on retaining native-int16 ADC counts with signed calibration in the guarded reader. No export-format change is pending.

## Proposed dispositions

| Disposition | Previous | Proposed | Cluster IDs |
| --- | ---: | ---: | --- |
| Putative candidates | 9 | 9 | 6, 7, 11, 32, 33, 38, 41, 48, 49 |
| Hold | 39 | 29 | 0, 1, 2, 3, 4, 5, 8, 9, 12, 13, 14, 18, 20, 23, 24, 25, 26, 27, 28, 29, 30, 31, 39, 40, 44, 46, 47, 52, 54 |
| Withhold whole cluster | 8 | 18 | 10, 15, 16, 17, 19, 21, 22, 34, 35, 36, 37, 42, 43, 45, 50, 51, 53, 55 |

The ten changes are **C15, C16, C17, C19, C21, C22, C42, C43, C45 and C51**: manual refractory concerns agree with Bombcell's evidence above its contamination limit. Withhold these whole clusters from the proposed single-unit subset. This is not a claim that all their activity is artifact or that no neuronal subgroups can be recovered. C45 remains a priority recovery investigation.

Bombcell's uncertainty is kept distinct from failure. Its low-count NOISE fallback does not independently demonstrate artifacts. No thresholds were relaxed to obtain preferred labels. All previous manual reasons and both automated label sets remain in the new ledger.

Four candidate recommendations agree with Bombcell GOOD (C7/C11/C32/C33). C6/C38/C48 retain refractory-confidence warnings. C41 retains a waveform-width warning less than one sample beyond the cutoff; the one-sample sensitivity yields MUA, not GOOD. C49 remains a putative neuronal candidate with **non-somatic morphology and uncertain refractory confidence**, not a confirmed somatic neuron. C30 remains held despite GOOD because aggregate metrics do not resolve its minority/outlier events. No nine-candidate acceptance is implied.

## Bounded follow-up

1. First recovery pass: C13, C29, C30, C40, C45 and C46. Investigate native feature-defined groups with raw waveforms, spatial footprints, stability, refractory evidence and competing clusters; include C43 for C46. Feature projection alone does not justify a split. C45 must not be partitioned by historical labels.
2. Resolve C1/C18 close-event attribution, then C39/C42 and C51/C52 coupled isolation. No additional merge is proposed for the already combined C18 population.
3. Keep the other 12 refractory-disagreement holds (C0/2/3/4/5/12/14/20/23/28/44/47) unresolved until event attribution supports a disposition. Bombcell uncertainty is not a pass.
4. Defer eight sparse/unstable holds (C8/9/24/25/26/27/31/54) from the active split queue. A longer recording of the same population, if available, or stronger targeted evidence may help; forcing a decision cannot create missing evidence.

This is a prioritized proposal, not a requirement to resolve every hold before N3. Recommend the first recovery pass next, then review its results and the candidate/policy proposal before expanding to shank1. Remaining unresolved populations can be explicitly deferred. No merges, splits or deletions are authorized by this record.

## Validation and preservation

The builder checks unique coverage of all 56 clusters and 39,325 events, exactly ten changed proposals, and equality of those ten with the recorded Bombcell RPV-failure set. All raw-panel and review-file targets exist. Source hashes remained unchanged; the receipt pins five source files and the new ledger. Reused exact-equivalence and Bombcell validation receipts passed. No source recording, sorting output, label, earlier ledger, manifest or viewing copy was edited.

The proposed complete-boundary exclusion and other quality-annotation policy remains unchanged and unaccepted. Bombcell did not apply that proposed exposure policy. No native production subset is accepted, and no derived release was published. New generated results are ignored by Git; committing the builder and ledger is not a backup of generated artifacts.
