# HR2 - Shank0 held-cluster reassessment

Date: 2026-12-02. Selected run: `w7b-exclude248-01`. Recommendations only; no scientific adoption.

**Recommend retaining all 38 as unresolved holds at this checkpoint.** No new whole-cluster single-unit acceptance, merge, split, event deletion or blanket withhold recommendation is supported by this bounded reassessment. This does not imply that these clusters are non-neuronal. The existing 11 accepted shank0 units and four-shank total of 41 remain unchanged.

The [38-row ledger](2026-12-02-hr2-shank0-hold-reassessment.csv) records a new finding and explicit residual evidence requirement for every cluster, alongside its original hold reason and evidence. The [report](../../results/extra4_shank0/hr2-checkpoint01/index.html) links the new screens and detailed context figures.

## New evidence and its limits

All **20,411 events** in the held subset have complete +/-100-sample raw context. HR2 uses every event for each cluster's raw mean and quarter means, rather than the prior bounded sample. All **235 adjacent intervals below 20 samples** are inventoried and saved on three local channels; all were independently read back. The overview displays **82 examples**, up to four shortest per cluster. This is bounded visual exception review, not visual adjudication of every short interval. No within-cluster adjacent interval is <=2 samples; 31 are 3-5 samples. Short intervals alone do not distinguish contamination, duplicates, collisions or genuine close activity.

Only three short-interval pairs overlap a broad-warning event at either center; none overlaps a template-peak guard at either center. The other **232 pairs have neither flag**. This concerns those specific center flags, not all quality assessments or complete-window exposure. Negative flags do not prove clean data, and removing flagged events cannot be assumed to solve isolation. No event-removal sensitivity or new mask was adopted.

Raw means use eight nearest active physical channels and the existing median-baseline convention. Correlations use offsets -20 through +40 samples. Pooled and quarter means share events, and saved subgroups were defined using sorter features or prior correspondence: these comparisons are descriptive, not independent validation of neuronal identities. Large pooled means can conceal internal heterogeneity. Physical/nominal time and numerical source scaling remain distinct from calibrated voltage.

## Persistent subgroup structure

| Cluster | Saved W10 group counts | Between-group raw correlation within Q1-Q4 | HR2 interpretation |
| --- | --- | --- | --- |
| 12 | 402 / 71 | 0.898 / 0.884 / 0.904 / 0.880 | Two raw-amplitude bands persist throughout the recording. A simple early/late change does not explain the groups. Waveform state versus multiple sources, including the relationship to c13, remains unresolved. |
| 29 | 57 / 1,857 | 0.326 / 0.220 / 0.476 / 0.282 | The minority's slow-background difference persists within quarters despite high pooled quarter consistency. No automatic minority deletion or majority-only acceptance. |
| 31 | 100 / 136, plus one unmatched | 0.888 / 0.881 / 0.817 / 0.872 | Raw spatial differences persist between historical-correspondence groups. No biological split is established and no control events are imported. The singleton does not supply a stability estimate. |
| 40 | 92 / 180 | 0.847 / 0.834 / 0.758 / 0.824 | Amplitude/spatial differences occur in each quarter, not merely across a global time transition. Forced two-centroid grouping remains diagnostic. |
| 45 | 123 / 223 | 0.489 / 0.441 / 0.626 / 0.715 | Background differences persist while group event distributions evolve. Similar pre-event noise ranges do not resolve state versus source identity or the relationship to c48. |

These are correlations of central eight-channel means, not probabilities or thresholds for accepting/splitting units. A validated state/source or event-attribution analysis would be needed before proposing an adopted partition. The existing pair views for c12/c13, c29/c30 and c45/c48 were revisited; neither entire-cluster merging nor accepting a convenient diagnostic majority is justified.

## c43/c44 near-coincident events

All **49** matched contexts were newly displayed and visually inspected on five channels, using one shared raw window per pair. c44 precedes c43 by one sample in 19 pairs and two samples in 30 pairs. The closely aligned markers fall within shared local deflections, often accompanied by repeated surrounding activity. This is compatible with a duplicated/compound-event concern but does not establish one source, distinct simultaneous sources, or which detection should be removed.

The old full-feature views still show mostly separate unpaired populations; the paired subset is 49/606 events of c43 and 49/477 of c44. Merging the entire clusters would ignore the unpaired evidence. Similar paired raw windows are not independent observations, and no biological synchrony inference is made. Both clusters also retain their within-cluster short-interval concerns. A bounded, explicitly validated duplicate-versus-overlap attribution experiment would be necessary before any deduplication proposal.

## Other isolation and sparse-support cases

The prior c0/c2, c3/c5 and c46/c47 comparisons were revisited. Separation from a neighboring population does not resolve within-cluster refractory concerns. c4 remains particularly waveform-consistent, but its three short intervals and insufficient independent purity evidence are not resolved simply because R is near the automatic cutoff. Strong average morphology cannot settle the many short intervals in c14-c19. c28 retains time-varying amplitude/background structure.

The c41/c42 and c52/c53 overlap views remain limited to four common feature channels and two close pairs each; c26/c27 have only three common channels and 16/35 events. No new full-feature separation model was fitted in HR2. These are explicit residual evidence limitations rather than established biological merges. Sparse cases such as c24, c26 and c56 include quarters with only two, one and one events respectively; further averaging of the same record cannot create the missing temporal support. Other sparse cases remain individually documented in the ledger.

## Coverage, validation and continuation

Visually inspected 22 new figures (10 screens covering all 38 holds, five subgroup pages, seven cross-context pages) and ten relevant historical pair figures. Independent raw verification covers 20,411 population windows, 3,242 subgroup windows, 235 short-interval windows and 49 cross-pair windows. Original event identities and input manifests are checked; the complete shank0 binary hash matches its frozen identity. [Independent checks](../../results/extra4_shank0/hr2-validation01/checks.json).

This completes a bounded reassessment of every shank0 hold, not resolution of every original HR1 hypothesis. Residual source attribution, minority-specific isolation, low-count support and policy questions are recorded explicitly. They would require a separately scoped targeted follow-up, not silent acceptance or repeated broad screening. Proceed with HR3 shank1 review; HR6 remains the combined human decision checkpoint, and any accepted changes must receive a new versioned derived release.
