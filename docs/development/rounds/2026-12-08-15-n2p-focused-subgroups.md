# N2P: focused subgroup investigation

Date: 2026-12-08. State: investigation complete; conditional subgroup proposals, no scientific adoption. User authorized C13/C29/C30/C40/C45/C46 investigation before N3. No commit/push requested this round.

[Report](../../../results/extra4_shank0/n2p-subgroups01/index.html) · [12-group proposal ledger](../../reviews/2026-12-08-n2p-subgroup-proposals.csv) · [pinned proposal](../../../configs/extra4_shank0_n2p_subgroups.proposed.json) · [independent validation](../../../results/extra4_shank0/n2p-subgroups01/independent-validation.json).

## Recommendations

| Parent | Exploratory A / B events | Proposed outcome |
| --- | ---: | --- |
| C13 | 402 / 69 | Propose A as putative; B remains unresolved. Stable partition and a 30-um peak difference; B is sparse and less isolated from C14. |
| C29 | 131 / 107 | Retain unresolved parent; no adopted two-unit split. Same dominant electrode and similar central spike, despite reproducible feature/adjacent-electrode differences. |
| C30 | 1,784 / 110 | Propose A as putative; withhold B from an independent-unit count. A has stable morphology, no within-group <2-ms intervals and a Bombcell refractory pass. B is heterogeneous and includes the other member of both original short pairs. |
| C40 | 185 / 110 | Propose A as a lower-count putative candidate; B unresolved. Stable A waveform and tested competitor separation; A/B peaks differ by 67.1 um. Both lack Bombcell refractory confidence. |
| C45 | 879 / 204 | Keep whole-cluster withholding; do not adopt the split. Less stable boundary, 39 low-confidence assignments, retained short intervals and competitor overlap. |
| C46 | 386 / 100 | A unresolved; withhold B as an independent unit pending C43 attribution. B has 47 unique near-coincident events with C43 within two samples. No automatic whole-C43 merge. |

**Three conditional candidate groups contain 2,371 events.** A/B are exploratory identifiers, not new Kilosort cluster IDs. Existing nine candidate proposals remain unchanged. No accepted unit count increases here. The prior 56-parent reconciliation ledger remains preserved; this 12-group ledger is a conditional supplement, not an adopted replacement. C29/C45 partitions are diagnostic, not proposed two-neuron counts.

## Methods and limits

Two-component full-covariance Gaussian mixtures were fitted to the first six PCA dimensions of corrected saved features, with scalar RMS scaling, five initializations and seed 0. No historical labels, spike times or refractory outcome were used to define groups. A is the larger component. Sensitivities varied dimensions, seeds, 80% event subsets and quarter omission, using the fixed PCA transform. These are exploratory stability checks, not independent generalization or neuronal-identity probabilities. Minimum assignment ARI: C13 1.000, C29 1.000, C30 .961, C40 .959, C45 .835, C46 .991.

One- through four-component BIC and assignment sensitivity were also reviewed. C30's three-component fit preserves A exactly while subdividing the remainder. Extra components can subdivide a single neuronal population; BIC is not a neuron-count estimator. Global +/-3-sample waveform shifts did not resolve C29's ambiguity.

All 4,467 events were retained in disjoint provisional memberships and all have complete 201-sample windows. All-event raw and quarter means use -0.6103515625 uV/count and prespike median baseline. Nearby competitors were screened within 150 um using source-aligned raw means, common-channel PCs and event timing. Baseline-centered local correlations are the preferred competitor screen: the initial full-shank raw correlations can be inflated by broad background offsets. Common-feature availability and descriptive silhouette scores are recorded; none is an automatic isolation threshold.

Six overview panels, six detailed spatial/event/competitor panels, C30/C45 short-episode panels, representative C46 episodes, and both candidate guard events were visually reviewed. C13-A/C30-A each retain one peak-channel guard annotation; C40-A has none. C30-A/C32 separation remains supported despite some close cross-events. These are bounded assessments, not perfect-purity or exhaustive-isolation claims.

The official installed Bombcell refractory functions were rerun for all 12 groups under the previous trial parameters and exposure, after exactly replaying six parent outcomes. **C30-A passes; the other 11 are uncertain.** This is not a full Bombcell subgroup classification. C13-A and C40-A are recommendations from combined manual evidence, not Bombcell GOOD. Several groups fall below the default 300-event criterion. A value of 1 in the uncertain contamination branch is not measured 100% contamination. Full subgroup labels must not be inherited from parents.

## Validation and preservation

- All 4,467 events appear once in provisional membership; sample indices remain authoritative.
- All 12 subgroup short-interval counts independently replayed.
- 48 windows x three physical source channels were read directly from original uint16 HDF5: exact equality with native binary counts and calibrated saved snippets.
- C46-B/C43 coincidence enumeration independently confirms 47 pairs involving 47 distinct events on each side.
- Corrected-sort manifest verified before and after the investigation. Original arrays, labels, data and viewing copies remain unchanged.
- Proposal metadata pins membership, metrics, validation, ledger and original manifest. Generated evidence is ignored by Git and needs separate preservation.

Scripts: `investigate_n2p_subgroups.py`, `check_n2p_subgroup_refractory.py` (run in `.venv-bombcell` with `-X utf8`), `review_n2p_subgroup_details.py`, `validate_n2p_subgroups.py`, `report_n2p_subgroups.py`. The initial Bombcell helper invocation encountered its package import's Unicode console message under Windows cp1252; UTF-8 execution resolved it without package modification.

## Decision and next step

Review the conditional C13-A/C30-A/C40-A candidate and residual-disposition proposals. If accepted, create a new derived assignment ledger and recompute full applicable quality metrics before publishing revised counts; preserve the original sort and record any classification disagreement. Boundary-context and other quality-annotation policy remains unchanged and unaccepted. No new recording-time exclusion is introduced by provisional event partitioning.

This bounded investigation is complete. C29/C45 and the named residual groups can remain explicitly deferred; do not force acceptance or continue unrestricted mixture fitting to eliminate holds. After this decision checkpoint, N3 uses a new signed-scale shank1 configuration and the guarded runner.
