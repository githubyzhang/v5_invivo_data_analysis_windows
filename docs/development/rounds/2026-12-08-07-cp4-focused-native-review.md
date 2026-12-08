# CP4: focused native shank0 population review

Date: 2026-12-08. User authorized committing/pushing CP3, then focused review of native C3, C47 and redistributed held populations. CP3 was committed and pushed to origin/main as **51ebede** (`CP3 Historical versus native int16 comparison`). This round adds diagnostic evidence and proposals only; no new sort, merge, split, event censoring, subset acceptance or working-run replacement.

[Focused report](../../../results/extra4_shank0/cp4-focused01/index.html) · [12-row recommendation ledger](../../reviews/2026-12-08-cp4-native-proposals.csv) · [provenance and validation](../../../configs/extra4_cp4_focused_review.v1.json).

## Findings and recommendations

All native IDs refer to `cp2-native-int16-01`; historical IDs refer to `w7b-exclude248-01`. The same source1921 electrode is excluded in both, at historical binary248/native481.

| Native population | Recommendation | Evidence and unresolved question |
| --- | --- | --- |
| C3 | Promising hold; resolve two short-event episodes | Good-label failure is Q=0.292, despite R=0. The 191 matched and 56 unmatched detections have similar means/amplitudes; 50 lost historical timestamps also have similar raw support. Quarter minimum r=0.973. Two 17/18-sample intervals need multichannel event attribution. |
| C47 | Hold whole cluster; prioritize diagnostic split assessment | 866 old-C46-only, 180 old-C47-only, 22 unmatched. Main groups differ in amplitude and saved-PC distribution, with overlap. Whole R=0.196 is just below 0.2; omitting unmatched events gives 0.204. Neither a passing whole label nor historical membership supplies an adopted decision. |
| C18/C20 | Hold separate acceptance; prioritize diagnostic merge assessment | 428/511 events, both good. Mean r=0.969, overlapping amplitudes/features and neighboring peaks. Union R=0, Q=0.00395; one cross-event gap below 20 samples. Compatible with one split neuron, not proof. |
| C0/C1/C2 | Hold; keep original separation | Different footprints/peaks but each fails R; tested pair unions do not resolve refractory failure. C3 has a distinct multiphasic shape. Separation evidence does not establish within-cluster purity. |
| C21 | Hold | 46 short intervals, R=4.13. Both major historical-match subgroups also fail refractory checks; reverting membership would not yield two validated units. |
| C48 | Hold; possible recoverable subgroup | Old-C45-matched subgroup passes R/Q, old-C48-matched subgroup fails. Similar amplitudes and overlapping raw features do not define a justified split. |
| C19 | Hold | 31 short intervals, R=17.7; matched and unmatched subgroups both retain substantial concerns. |
| C30 | Hold | Different matched/unmatched means and amplitudes, matched events concentrated late, quarter instability and refractory failure. |
| C10 | Propose withhold for insufficient evidence | Nine events, eight complete windows; refractory test unperformed by Kilosort at this size. This is not a claim of non-neuronal origin. |

These are 11 hold proposals and one withhold proposal across the 12 targets, not adopted decisions. CP3's nine strong counterparts to historical accepted candidates remain candidates for a later native subset checkpoint; this round does not independently accept them or estimate a corrected neuron count.

## Methods and evidence coverage

The evidence includes nine group panels with all complete-event means on eight common active electrodes, per-event amplitudes, raw-feature PCA, unit-norm waveform PCA, amplitude distributions and spatial footprint profiles; native C47 saved-PC features; all-pairs cross-event lag histograms within each group; subgroup/union R/Q; and raw-trace pages for all 119 adjacent intervals below 20 samples across the targets. CP3 remains the source of full spatial maps, quarter means and fixed quality-exposure annotations.

Raw windows are [-100,+100], baseline median [-100,-31], features [-20,+40], calibrated -0.6103515625 microvolts/count without filtering/CAR. All complete events participate; C10's one boundary event remains in the original cluster and metrics, but cannot supply a complete raw window. Historical lineage uses pair-local one-to-one matching within two samples. Old C1 lost events are historical timestamps only, not native detections. Diagnostic union metrics involving them must not be interpreted as a native curated train.

PCA training balances up to 256 events per group, capped by the smallest subgroup. C21's two ambiguous events limit its fit to two events per group; C48 and C47 fits use seven and 22 per group respectively. All events are projected, but these views are descriptive and are not validated classifiers or proof of separability. No split boundary is inferred from historical labels. Footprint plot x values are source labels, not physical distance. Cross-event histograms are uncorrected counts, not evidence of biological synchrony.

Installed Kilosort 4.1.7 `CCG_metrics`/`refract` were inspected and replayed. Good requires R<0.2 and Q<0.2; R is an unbounded contamination proxy, Q a central-depletion significance proxy, not probability of neuron identity. R=0 does not guarantee good. Ten or fewer events are not tested. R/Q uses the actual nominal sorter clock of 10000 Hz; displayed physical time uses 10080 Hz. The <20-sample count is a separate diagnostic, not the R estimator.

## Validation and preservation

`validate_cp4_native.py` replayed labels and R for all 12 clusters through installed `refract`, every one of the 119 short intervals, complete event accounting for all nine groups, and 74 independent event-feature reconstructions directly from original raw HDF5. Saved C47 PC values, event indices and physical feature channels were checked. Both sorter output manifests/payloads and the native binary hash remain unchanged. Report links resolve and output hashes are in `manifest.json`.

Group means/features and selected short-event traces were visually reviewed; this is not exhaustive manual identification of every event. No new generic coincidence analysis, quality mask, exposure policy or neuron count is adopted. Original data, historical release, survey and native output labels remain unchanged.

Scripts: `review_cp4_native.py` (fresh-path evidence generation), `report_cp4_native.py` (recommendations/report/lag figures), `validate_cp4_native.py` (independent checks and provenance). CP4 changes are left uncommitted for user review.

## Proposed next round

A bounded CP5 should address the three most actionable questions: native C47 feature-defined split feasibility, C18/C20 common-channel feature and close-event merge assessment, and C3 multichannel attribution of its two short-interval episodes. Keep all experiments as separately versioned diagnostic artifacts with complete event accounting; present proposed changes before adopting any labels/subset. Other holds remain documented and should not be forced into acceptance to reach a count. Native subset/policy acceptance and the production-clock decision precede a replacement scientific release or broader corrected-input expansion.
