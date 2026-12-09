# Stage 3 manual curation protocol v1

Draft date: 2026-12-09. **Draft for user review, not yet approved or applied.** Scope: native-int16 extra_4, 10,080 Hz, initially independent shank sorts. Finn prepares evidence and recommendations; the user approves the protocol and separately adopts scientific decisions. AI-assisted review is recorded as such, not described as independent human expert curation.

## 1. Objective and completion

Create a traceable Stage 3 assessment of putative single units under the agreed [three-stage workflow](CURATION_WORKFLOW.md). Account for every reviewed cluster and event without treating manual judgment as ground truth.

**Stage 3 completion:** every cluster has a disposition and reason; assignment changes are validated; the protocol, evidence, decisions, exposure policy and provenance are recorded for adoption. Unresolved is an allowed final outcome. Detailed review and stopping rules are below; the workflow owns the overall three-stage deliverable.

## 2. Inputs and relationship to the workflow

Start from a derived copy of S1 Kilosort event membership, with original Kilosort labels and S2 Bombcell metrics/classifications available as evidence. Use run-qualified identities and preserve original files. Follow the [three-stage workflow](CURATION_WORKFLOW.md) for stage boundaries, automated reassessments, comparison outputs and release preservation.

This protocol governs only Stage 3: how to inspect evidence, propose dispositions, investigate assignments and record decisions. It does not redefine Kilosort or Bombcell classifications. Full subgroup assessment and event-accounting requirements are specified under assignment operations below.

## 3. Freeze the review specification first

Before reviewing a new shank, record the input/sort hashes, software and script versions, sampling rate, signed calibration, geometry/exclusions, selected S2 parameters, protocol version and output paths. Validate polarity and mapping before interpreting waveform morphology. Use the guarded signed-scale integration for new sorts.

Protocol v1 was developed using shank0. A shank0 reassessment is retrospective; shank1 is the first prospective application. Reuse existing valid evidence, but reconcile decisions against the approved checklist rather than automatically grandfathering previous proposals. Never tune rules to achieve a preferred unit count or reconcile every disagreement.

## 4. Fixed evidence checklist for every cluster

Each domain gets `supports`, `concern`, or `unavailable`, plus a reason and evidence link. There is no weighted score. Unavailable is not a pass. Automated calculations may cover every event; visual sampling must be deterministic and recorded.

| Domain | Required observations | Interpretation |
| --- | --- | --- |
| Identity and quantity | Run-qualified ID, original event indices/times, count, Kilosort label, complete Bombcell label/metrics and missingness | Labels are preserved evidence. Sparse populations need an explicit confidence limitation; no universal spike-count threshold proves neuron identity. |
| Raw waveform and polarity | Calibrated multi-electrode mean, individual examples, peak amplitude/shape, source IDs and complete-window count | Check repeatable transient morphology and background/step artifacts. A negative peak alone is insufficient. Positive or non-somatic morphology is not automatic noise. |
| Spatial evidence | Common-scale amplitude maps, physical coordinates, neighboring waveforms | Distinct peaks support separation but cannot alone establish independent neurons. Similar peaks do not prove duplication. |
| Timing/purity | Autocorrelogram, short-interval counts and times, Kilosort R/Q, Bombcell refractory pass/uncertain/fail | Preserve confidence and low-count limitations. Investigate excess short intervals; zero observed violations is not proof of purity. |
| Stability | Four equal recording quarters: counts, common-electrode means, amplitude/time and feature/time views | Judge the central waveform separately from slow background. Missing quarters or changing firing rate alone do not prove contamination. Distinguish waveform drift, state variation and multiple populations. |
| Isolation/duplication | Relevant competitor overlays, common-channel features, pair timing and available isolation metrics | Shared features must refer to the same physical channels. Feature plots, waveform correlation and CCGs are evidence, not automatic merge/split rules. |
| Recording quality | Boundary context and available source-specific/shared quality annotations | Flags do not automatically invalidate a unit. Record unavailable masks and evaluate attribution. Event exclusion and exposure changes require a separate policy. |

Suggested v1 visual budget: 20 evenly spaced eligible events per cluster (all if fewer), plus up to eight examples per flagged event category, distributed across time. Save the selected sample indices. Use all-event means where feasible; otherwise pin deterministic sampling. All flagged counts remain visible even when only examples are plotted. These are review-budget choices, not validated biological thresholds.

Every cluster receives an initial review, including NOISE/MUA clusters. Full event-by-event inspection is not required. Phy, static reports and scripted measurements are acceptable interfaces when the same evidence and decisions are recorded; a screenshot alone is not a reproducible event edit.

## 5. Metric rules and disagreement policy

| Measurement | Draft v1 rule |
| --- | --- |
| Kilosort R/Q | Record values and the current implementation. Existing project screen is R < 0.2 and Q < 0.2. Treat this as supporting evidence, not a final manual label. Undefined tests are unavailable; a failing test requires explanation before acceptance. |
| Bombcell refractory | Keep the pinned trial's 10% contamination criterion and 90% confidence, 1–10 ms search and 0.25 ms censor setting unless a separately justified configuration is adopted. Distinguish pass, uncertain, fail and not computed. Do not interpret the uncertain branch's value of 1 as measured 100% contamination. |
| Bombcell morphology/count/SNR | Preserve configured outcomes and exact failed criteria. The present trial's <50-event metric skip and 300-event quality threshold are package behavior, not proof of artifact identity. Near-threshold morphology failures require calibrated raw inspection. Its averaged-baseline SNR is not continuous-noise SNR. |
| Waveform correlation, peak distance, feature separation and quarter similarity | Report actual values with channel/window definitions. No universal acceptance/merge threshold is proposed in v1. A reviewer must identify the concrete agreement or discrepancy in the linked evidence. |
| CCG | State bin width, lag convention and whether all pairs or one-to-one matches are counted. The current descriptive CCG is not chance-corrected. A central peak can reflect duplication, overlapping detections or related activity; a trough alone does not prove a common neuron. |

Manual acceptance despite Bombcell MUA/NOISE/NON-SOMA is permitted only with an explicit reason addressing the actual criterion. Confidence uncertainty can coexist with a manual putative recommendation; evidence of contamination requires a resolved explanation or a validated changed population. A reproducible but uncertain result must not be relabeled a confident failure merely to reduce holds.

Conversely, GOOD does not override demonstrated artifact, unresolved mixture or duplicate concerns. Changes to thresholds need a method-based justification, recorded sensitivity and protocol/config version; keep the original S2 outcome. No unrecorded exceptions.

## 6. Manual dispositions and decision procedure

Use three scientific dispositions, separately from adoption status:

| Disposition | Required rationale |
| --- | --- |
| Accepted putative single unit | Repeatable plausible neuronal waveform; sufficiently coherent spatial/time structure; supporting purity and isolation evidence; no unresolved material mixture, artifact or duplicate concern. Explain any automated disagreement and remaining uncertainty. This does not certify every event or establish somatic identity. |
| Unresolved (`hold`) | Potential neuronal population but a named question prevents acceptance or definitive withholding. State the missing evidence and whether it is obtainable within the current recording. |
| Withheld from current single-unit subset | Evidence supports artifact, contamination, duplication, or otherwise insufficient support for inclusion at the defined endpoint. Name the reason; do not equate every withheld cluster with non-neuronal activity. Recoverable subgroups may remain possible. |

During preparation, write `propose_accept`, `propose_unresolved` or `propose_withhold`; adoption remains `pending`. The user adopts a versioned ledger/subset, not an implicit change inferred from a commit or protocol approval. Do not call prepared candidates accepted.

Procedure: check evidence completeness → identify artifact/purity/isolation concerns → resolve bounded questions if justified → record disposition and reason. Sparse but plausible populations with unavailable purity evidence normally remain unresolved; lack of observations alone does not justify an artifact label. A withhold decision must say whether it reflects positive adverse evidence or a scope/evidence limitation.

Reviewer reasoning remains part of the method. Reproducibility here means recoverable inputs, calculations, choices and rationale; it does not promise that different reviewers must agree. Record reviewer disagreements rather than concealing them in a consensus label. Prior recommendations and automated labels are visible in this workflow; it is not a blinded study.

## 7. Bounded escalation and stopping rule

Start with a standard packet for each cluster. Flag additional review only for a named issue: plausible duplicate competitor, reproducible internal population, contradictory quality evidence, or consequential raw-event/quality ambiguity.

Draft competitor-screen budget: rank neighbors whose peak electrodes are within 150 um by baseline-centered common-electrode waveform similarity; inspect the top three, plus any already identified coincidence/duplicate or shared-episode concern regardless of distance. Preserve the candidate list and ranking. This is a workload heuristic, not an exhaustive isolation guarantee or a biological cutoff. A missing relevant competitor requires a documented exception, not quiet expansion.

**One focused follow-up per cluster or connected competitor group**, with the question, evidence to collect and possible decisions stated before analysis. At its end, decide or mark unresolved and stop. No recursive mixture fitting or extra rounds simply because a result remains uncertain. Reopen only for new evidence, a documented protocol defect or a separately agreed bounded question. Completed shank0 subgroup work counts toward this budget; approval does not restart that work from scratch.

Review effort and unanswered questions are reported. A completed disposition ledger, not a continually shrinking hold list, authorizes moving to the next shank under the agreed roadmap.

## 8. Assignment operations

**Keep whole** is the default. A change needs an explicit hypothesis and an event-index-based proposed assignment map in a fresh derived location.

**Split:** use current features/raw evidence, not historical labels or a partition chosen to make refractory metrics pass. Require reproducible membership, supporting raw/spatial/time differences, and post-split isolation checks against relevant competitors. Test model sensitivity. Distinguish another neuron from background, overlapping events or within-unit variation. A clean major component does not make the remainder a second neuron. If a boundary is unstable or a subgroup remains insufficiently supported, preserve the exploratory result without adopting that split.

**Merge:** require evidence of a common population and verify the union's raw waveform, spatial consistency, stability, timing/purity and neighboring isolation. Similar waveforms, close peaks or a CCG feature alone are insufficient. Duplicate events need an explicit retained-event rule and ledger; do not simply concatenate and count twice. No merge is justified merely because both clusters are weak individually.

**Event removal:** never silently delete events to improve a metric. Record whether selection follows a feature-defined partition, duplicate rule or time-quality mask, and preserve excluded event identities and reasons. Original S1 remains unchanged.

For any adopted operation, require unique parent/child IDs, complete accounting of source events, disjoint retained assignments, duplicate handling where needed, before/after evidence and recomputation of applicable quality metrics. Repeat full Bombcell assessment where a validated derived-data adapter exists; otherwise declare the missing assessment and seek an explicit exception before release. Refractory-only evaluation must be labeled as such. Data-dependent splits can make quality appear better; report that selection limitation.

## 9. Exposure and downstream use

Accept the unit subset and analysis policy separately. Preserve original event counts and derive analysis-event counts. For excluded time intervals, remove the corresponding events and the same intervals from duration used for rates; pin half-open sample intervals and sample rate. A feature-defined event partition does not automatically remove recording duration. Record whether quality metrics were computed before or after masks.

Neither a warning nor a source-channel clipping fraction automatically defines a unit's usable exposure. No universal all-shank exclusion rule is adopted. Do not retrospectively mask S1 or S2 to make stages agree. For comparison, show native stage metrics first and any common-policy derived summaries separately.

## 10. Required manual-curation records

Minimum cluster ledger: recording/run/shank/cluster ID; source stage; parent/child lineage if any; event count; original Kilosort label; original Bombcell label and failed/unavailable criteria; seven-domain checklist; manual proposal/disposition; reason codes and plain-language rationale; evidence links; operation and exact membership reference; reviewer/date; protocol/config versions; adoption status and acceptance reference.

Recommended reason codes: `artifact_evidence`, `refractory_failure`, `refractory_uncertain`, `sparse_evidence`, `mixture_unresolved`, `duplicate_unresolved`, `unstable_assignment`, `waveform_morphology`, `isolation_support`, `stability_support`, `quality_exposure`, `metric_unavailable`. Multiple codes are allowed; the text explanation is mandatory. Non-somatic morphology is a separate annotation, not automatic rejection.

The Stage 3 ledger and event lineage feed the comparison specified in the [workflow](CURATION_WORKFLOW.md#3-comparison-and-release-records). Preserve original automated labels as separate fields; do not replace them with manual dispositions.

Freeze the approved manual protocol and adopted decision ledger. Revisions receive a new version and a stated retrospective/prospective scope; follow the workflow’s preservation requirements.

## 11. Review choices before approval

The following are proposed operating choices, not already adopted rules:

1. Three dispositions with unresolved allowed at completion, and one bounded follow-up per connected issue.
2. Manual acceptance can differ from Bombcell with a documented criterion-specific explanation; no mandatory intersection of GOOD labels.
3. Deterministic visual sampling and the bounded competitor screen above, with documented exceptions.
4. User adoption of the final ledger and exposure policy; no automatic adoption of previous nine candidates or three subgroup proposals.

After approval: retrospectively reconcile shank0's existing work against v1, declaring exceptions and unavailable subgroup metrics; then apply the fixed procedure prospectively to shank1. Do not execute new curation or silently implement draft thresholds while this protocol is under review.

## References and scope

[Roadmap](development/roadmap.md) owns current state and scheduling. [Windows quality reference](WINDOWS_QUALITY.md) owns existing implementation/output contracts; earlier round-specific methods remain historical. [N2P subgroup investigation](development/rounds/2026-12-08-15-n2p-focused-subgroups.md) is development evidence, not a prospective validation of v1. The [Bombcell trial record](development/rounds/2026-12-08-11-n2-bombcell-trial.md) owns the actual installed-trial parameters and limitations. This document proposes our Stage 3 review method; it is not presented as a universal Kilosort/Bombcell standard.
