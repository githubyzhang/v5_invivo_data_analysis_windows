> Archived 2026-12-09 from `docs/development/roadmap.md`. This is historical material, not current operating instructions. [Current project](../../../README.md). Relative Markdown links were relocated; missing Mac result links identify outputs not present in this Windows checkout.

# Windows Kilosort4 roadmap

Updated: 2026-12-09. This is the single current tracker. **Current: reusable workflow consolidation before N4 is complete.** N3 is committed/pushed; its seven-unit subset and exposure policy remain proposed. N4/N5 cover the remaining shanks, followed by the independent-shank release and one joint four-shank sort, at the confirmed **10,080 Hz**.

Latest round: [Workflow consolidation](../../../docs/development/rounds/2026-12-09-08-workflow-consolidation.md), [runner guide](../../../docs/CURATION_RUNNER.md). Shared execution, separate manual ledgers and two-shank regression replace round-specific copies for subsequent independent-shank work. No N4 run or new subset/policy acceptance occurred.

Prior round: [N3 prospective shank1 curation](../../../docs/development/rounds/2026-12-09-07-n3-shank1-protocol-v1.md), [report](../../../results/extra4_shank1/n3-report01/index.html), [33-cluster ledger](../../../docs/reviews/2026-12-09-n3-shank1-proposals.csv). S1:11,365 events,33 clusters (9 good/24 mua). S2:4 GOOD/1 MUA/27 NOISE/1 NON-SOMA;23 NOISE are low-count metric skips. S3:**7 proposed putative /11 hold /15 withhold**. Candidates1,4,7,10,11,24,25 contain10,583 events; no subset or shank1 policy adopted. N4 was not launched.

Prior round: [v1 freeze and shank0 reconciliation](../../../docs/development/rounds/2026-12-09-05-protocol-v1-shank0-reconciliation.md), [report](../../../results/extra4_shank0/protocol-v1-reconciliation01/index.html), [56-parent ledger](../../../docs/reviews/2026-12-09-protocol-v1-shank0.csv). Proposed counts remain **9 putative /29 hold /18 withhold**, now with explicit numerical-gate outcomes and manual exceptions. C1 remains unresolved relative to C7; C33/C38 retain documented temporal exceptions. Three exploratory subgroup candidates remain conditional and outside the nine-parent subset. User accepted the nine-parent subset and boundary/annotation exposure policy on 2026-12-09; see [acceptance](../../../configs/extra4_shank0_native_curated.v1.json). The derived subset retains18,121 events over297.599206s. N3 is authorized.

Protocol freeze: [v1 method](../../../docs/CURATION_PROTOCOL_V1.md), [frozen thresholds](../../../configs/manual_curation_thresholds.v1.json), [hash/approval record](../../../configs/manual_curation_protocol.v1.json). User approved thresholds and authorized shank0 reconciliation on 2026-12-09. No unit subset or exposure policy is adopted by this approval.

Prior calibration: [Shank0 gate evaluation and threshold proposals](../../../docs/development/rounds/2026-12-09-04-shank0-gate-calibration.md), [report](../../../results/extra4_shank0/gate-calibration02/index.html), [56-cluster numerical evaluation](../../../docs/reviews/2026-12-09-shank0-gate-evaluation.csv). The user authorized retrospective threshold evaluation after committing the draft. All56 parents and six exploratory partitions were assessed; concrete values now populate the proposed gates. No scientific decisions changed. Thresholds have now been approved and frozen; this prior calibration remains preserved evidence.

Strategy record: [Three-stage strategy and protocol draft](../../../docs/development/rounds/2026-12-09-01-curation-strategy-protocol.md). The user agreed to preserve **S1 Kilosort output, S2 automated Bombcell assessment, and S3 protocol-based manual curation** as distinct results. The strategy is recorded in the [three-stage workflow](../../../docs/CURATION_WORKFLOW.md); the separate [Stage 3 manual protocol v1](../../../docs/CURATION_PROTOCOL_V1.md) is approved and frozen. Retrospective gate evaluation was separately authorized and is complete; shank0 reconciliation is now authorized; subgroup adoption remains a separate decision. No labels, subset or analysis policy were adopted.

Prior evidence: [N2P focused subgroup investigation](../../../docs/development/rounds/2026-12-08-15-n2p-focused-subgroups.md), [report](../../../results/extra4_shank0/n2p-subgroups01/index.html), [12-group conditional ledger](../../../docs/reviews/2026-12-08-n2p-subgroup-proposals.csv). All six requested parents investigated. **C13-A / C30-A / C40-A are proposed recoverable candidates (2,371 events)**, not accepted units. C29/C45 splits are not recommended for adoption; C46-B has unresolved C43 coincidence. Full subgroup Bombcell labels have not been computed; refractory-only remeasurement is complete. Original 56-parent proposals remain preserved pending an explicit derived-ledger decision.

Previous round: [N2P curation reconciliation](../../../docs/development/rounds/2026-12-08-14-n2p-curation-reconciliation.md), [report](../../../results/extra4_shank0/n2p-reconciliation01/index.html), [56-cluster ledger](../../../docs/reviews/2026-12-08-n2p-reconciliation.csv). Proposed **9 putative candidates / 29 holds / 18 withheld whole clusters**. Ten prior holds have concordant manual/Bombcell refractory failures; withholding does not rule out recoverable neuronal subgroups. The subsequent focused investigation above now supplies conditional subgroup proposals. No subset, policy, merge or split adopted.

Prior round: [N2P corrected-polarity sort](../../../docs/development/rounds/2026-12-08-13-n2p-corrected-polarity-sort.md), [comparison](../../../results/extra4_shank0/n2p-comparison02/index.html). Runtime-guarded signed scale is validated. Fresh shank0 has exactly the same 39,325 event times, 56 cluster assignments and 18 good / 38 MUA labels as N2; templates/PC features/saved preprocessing reverse sign. Review evidence remains applicable, without automatic acceptance.

Prior audit: [native-input polarity](../../../docs/development/rounds/2026-12-08-12-native-input-polarity-audit.md), [runtime receipt](../../../results/extra4_shank0/n2-polarity-audit03/audit.json). Converter output is correct; installed Kilosort 4.1.7 drops `invert_sign` in the post-drift detection reader. Saved N2 preprocessing confirms the unintended polarity. The integration correction and fresh comparison are now completed in N2P; the original audit remains preserved evidence.

Previous follow-up: [N2 Bombcell trial](../../../docs/development/rounds/2026-12-08-11-n2-bombcell-trial.md), [comparison report](../../../results/extra4_shank0/n2-bombcell02/comparison02/index.html). All 56 clusters classified; polarity-aligned trial gives 5 GOOD / 32 MUA / 18 NOISE / 1 NON-SOMA, with calibration, low-count and refractory-uncertainty caveats. No scientific adoption.

Production review: [N2 shank0 production curation](../../../docs/development/rounds/2026-12-08-10-n2-shank0-production-curation.md), [report](../../../results/extra4_shank0/n2-curation02/index.html), [56-cluster ledger](../../../docs/reviews/2026-12-08-n2-shank0-proposals.csv). Fresh 10,080-Hz sorting and full-cluster proposals are complete: **9 putative candidates, 39 holds, 8 withheld**. Subset and boundary/annotation policy await explicit acceptance. [N1 preflight](../../../docs/development/rounds/2026-12-08-09-n1-native-production-setup.md) governs the remaining prepared inputs/configurations.

## Current state and decisions

| Scope | State | Evidence |
| --- | --- | --- |
| Corrected conversion | Package native-int16 exports validated; original raw zero plateaus and shared-loss episodes persist. Conversion does not repair acquisition quality. | [Conversion acceptance](../../../docs/development/rounds/2026-12-08-01-conversion-v2-acceptance.md), [corrected quality review](../../../docs/development/rounds/2026-12-08-02-corrected-recording-quality.md) |
| Native shank0 comparison | CP2: 39,556 events, 59 clusters, 20 automated good / 39 mua. Sorted at historical 10,000 Hz for comparison; no native subset adopted. | [CP2 validation](../../../docs/development/rounds/2026-12-08-05-cp2-native-int16-sort.md), [CP3 comparison](../../../docs/development/rounds/2026-12-08-06-cp3-historical-native-comparison.md) |
| Native shank0 production | N2: 39,325 events, 56 clusters, 18 automated good / 38 mua. All clusters reviewed; reconciled proposal is 9 candidates / 29 holds / 18 withheld. C1/C18 remain held; C45 is proposed withheld as a whole with subgroup recovery pending. Nine candidates and boundary/annotation policy now accepted. | [N2 record](../../../docs/development/rounds/2026-12-08-10-n2-shank0-production-curation.md) |
| Historical release v1 | Preserved float16-derived four-shank release: 41 accepted putative units, 89 holds, 56 withheld. Valid as a record of prior acceptance; no automatic transfer to native production. | [Release metadata](../../../configs/extra4_release.v1.json), [all-cluster ledger](../../../docs/reviews/2026-11-24-w17-four-shank-ledger.csv), [historical run registry](../../../configs/extra4_working_runs.v1.json) |

Plan acceptance is not scientific subset/policy acceptance. Original runs, labels, ledgers, surveys and manifests remain unchanged. Automated good labels do not establish neuron identity.

## Three-stage endpoint and immediate checkpoints

The [three-stage workflow](../../../docs/CURATION_WORKFLOW.md) owns the agreed strategy and comparison deliverables. The separate [frozen Stage 3 protocol v1](../../../docs/CURATION_PROTOCOL_V1.md) owns manual decision rules, records and stopping criteria. Each selected run will retain original Kilosort output, the configured automated Bombcell result, and a separately versioned manual result with lineage for any split/merge. The release goal is a reproducible comparison and complete dispositions, not a ground-truth neuron count or zero holds.

| Checkpoint | Outcome |
| --- | --- |
| Protocol review — complete | User approved thresholds; v1 method and parameters are hash-pinned. No scientific subset adoption. |
| Shank0 reconciliation — accepted | All56 parent dispositions reconciled under v1; nine candidates and boundary/annotation policy accepted. Exploratory subgroups remain unadopted. Recompute applicable metrics for any later adopted assignment changes. |
| Workflow consolidation — complete | Reusable runner, explicit manual ledgers and shank0/shank1 regression; see [guide](../../../docs/CURATION_RUNNER.md). |
| N3 — proposals complete | First prospective v1 application:7 proposed candidates /11 holds /15 withholds. Review subset and exposure policy; N4 remains the next planned round. |

Protocol approval is separate from acceptance of a unit ledger or exposure policy. Shank0 informed protocol development; shank1 is the first prospective application. Unresolved clusters can remain at a completed checkpoint. No restart of completed investigations is implied.

## Agreed production sequence

**Milestone 1: native-int16 extra_4 release with three-stage results for four independent shank sorts.** All new production sorts use 10,080 Hz. N1 established new explicit preflight-only configurations; historical/CP2 configs remain frozen at their original rate. Shank0 receives a fresh production sort, and its cluster IDs must be rematched before reusing CP4 evidence.

| Round | Work | Reviewable outcome |
| --- | --- | --- |
| N1 — Complete: production setup | Pin native-int16 input/calibration, mapping, 10,080-Hz settings, runtime and per-shank source-identified exclusions. Audit downstream time/rate assumptions and quality annotation compatibility. | Validated production specification and fresh destinations; no silent reuse of historical 10,000-Hz defaults. |
| N2 — Complete: shank0 accepted | Fresh production sort; review every cluster and targeted counterparts of CP4 populations. | Complete decision/reason/evidence ledger, any justified merge/split proposals, subset and exposure-policy proposal. |
| N3 — Complete; acceptance pending | Fresh signed-scale sort, pinned Bombcell assessment and prospective manual protocol review. | S1/S2/S3 results, complete disposition ledger and exposure-policy proposal. |
| N4 — Shank2 sort and curation | Sort with validated source-identified exclusions; apply the same three-stage protocol. | S1/S2/S3 results and complete dispositions. |
| N5 — Shank3 sort and curation | Apply the three-stage protocol, including persistent shared-loss episodes and usable exposure. | Same deliverables with explicit time-exclusion proposal and matching event/duration accounting. |
| N6 — Individual-shank release | Record explicit subset/policy acceptance; build derived results, combined S1/S2/S3 comparison, complete ledger/report and reproducibility checks. | Milestone 1 achieved; one selected native production run per shank, all clusters accounted for. |

Each shank round may split into A (sorting/evidence) and B (curation/decisions). Complete curation means every cluster has a justified disposition and any remaining hold names the missing evidence; it does not require forcing all holds into accepted or rejected categories. Acceptance can be recorded per shank before N6; N6 reconciles it and publishes the combined versioned release.

**Milestone 2: compare independent sorting with one joint four-shank run and select the primary extra_4 result.** “Joint” means one combined 2,048-channel input, with validated exclusions, not four independent concurrent jobs. Joint sorting is not presumed better.

| Round | Work | Reviewable outcome |
| --- | --- | --- |
| J1 — Joint-run preparation | Validate combined native binary, global geometry, shank identities, exclusions and resource requirements. Extend/validate the current 512-channel runner as needed. Inspect installed-sorter preprocessing, reference, whitening, drift and spatial-neighborhood behavior across shanks. | Validated joint configuration; explicit differences from independent sorting; fresh output path. |
| J2 — Joint sorting and comparison | Run once at 10,080 Hz; compare against N6 using original sample indices and source-aligned waveforms. | Account for preserved, lost, new, split and combined populations; no automatic label transfer. |
| J3 — Joint curation | Apply the approved three-stage strategy, with an explicitly reviewed joint-run scope for cross-shank duplicate checks. | S1/S2/S3 results, full decision ledger and explicit subset/policy proposals. |
| J4 — Workflow comparison and release choice | Compare isolation, stability, artifact exposure, recovery and resource cost; record the user's primary-result choice and accepted subset/policy. | Milestone 2 achieved: reviewed final comparison and versioned primary release. |

Do not add unit counts from alternative runs or pool their detections. Source electrode IDs, not binary columns or repeated cluster numbers, establish mapping across formats. Review any cross-shank neuron-identity ambiguity explicitly.

## Execution boundaries and references

N1 and N2 proposals are complete. The authorized Bombcell trial and polarity audit are complete. N2P corrected and validated signed-scale handling and reran shank0 with exact event/cluster equivalence. Reconciliation and focused recovery are complete as development evidence. Protocol v1 is approved and frozen; shank0 reconciliation is complete, with subset adoption separate; create new signed-scale configurations rather than launching the preserved N1 positive-scale preparations. Remaining prepared configurations reject sorting until separately authorized run configurations are recorded. Shank0 production sorting is complete; nine units and the boundary/annotation policy are accepted. Source exclusions are reviewed per shank, using corrected-data evidence; there is no universal clipping-percentage rule or automatic exclusion of the same binary index elsewhere. Historical source1921 exclusion maps from old shank0 binary248 to native481. Existing time masks are evidence/proposals for new subsets, not automatically adopted policy.

Keep original sample indices and binary width intact when omitting electrodes. No new interpolation, zero filling or destructive preprocessing is adopted. N1 reconciled sorter/reporting clocks and prepared tested native helpers; N2 validated its report adapter against the production output; J1 must verify joint behavior rather than assuming that shank IDs alone isolate processing.

[Windows quality reference](WINDOWS_QUALITY.md) owns scoped scientific contracts; [Windows setup](windows-setup.md) owns environments/storage; [viewer guide](../../../docs/development/viewers.md) identifies historical launcher targets. The [Windows custom-detector guide](../../../docs/CUSTOM_PIPELINE_WINDOWS.md) owns the independent Mac pipeline and sidecar semantics. Preserve full-2,048-channel coincidence definitions when projecting annotations onto shanks.

## Deferred work and preservation

<a id="held-cluster-review-sequence"></a>
HR1/HR2 and the collaborator survey remain historical assessments. The former HR3–HR7 old-input sequence and proposed standalone CP5 are **superseded as the next work schedule** by N1–N6/J1–J4; their useful questions carry into production curation. [Original held-review plan](../../../docs/development/rounds/2026-12-02-02-held-cluster-review-plan.md), [HR1 inventory](../../../docs/development/rounds/2026-12-02-03-hr1-held-cluster-inventory.md), [HR2 review](../../../docs/development/rounds/2026-12-02-04-hr2-shank0-held-review.md), [survey package](../../../docs/development/rounds/2026-12-03-02-collaborator-survey-package.md).

W18 preservation/handoff follows the new final-release checkpoint. Routine preservation continues throughout: Git does not back up ignored recordings/results. Verify destination and copied artifacts before claiming backup completion. Preserve historical v1, conversion/comparison evidence and both native workflows. Sharing artifacts remain historical; [report/package guide](documentation-map.md#reports-and-sharing).

Export-format decision: retain native-int16 ADC counts with signed calibration in the validated reader. No format change is pending; polarity handling is an integration contract, not a loss of integer precision.

Scope remains extra_4. Extra_5/6, stimulation analysis, broader SpikeInterface adoption, cross-recording matching and biological synchrony conclusions remain deferred.

## Historical checkpoints

<a id="planned-rounds-extra_4-through-a-full-recording-checkpoint"></a>
<a id="proposed-next-milestone-reviewed-four-shank-extra_4-release-v1"></a>
Completed W9–W17 work and its original plans remain in dated records, rather than a duplicate active schedule: [W9–W17 plan](../../../docs/development/rounds/2026-11-23-08-extra4-roadmap-plan.md), [post-W14 plan](../../../docs/development/rounds/2026-11-24-04-extra4-release-plan.md), [W17 revised report](../../../docs/development/rounds/2026-11-24-16-w17-report-revision.md). Detailed historical subset and report links are in the [documentation map](documentation-map.md).

[Independent-root consolidation](../../../docs/development/rounds/2026-11-22-02-project-consolidation.md) · [FAISS repair](../../../docs/development/rounds/2026-11-22-03-windows-dll-repair.md) · [W13 frozen expansion procedure](../../../docs/development/extra4-expansion.md) · [plateau audit](../../../docs/development/rounds/2026-11-30-01-extra4-rail-audit.md) · [spatial review](../../../docs/development/rounds/2026-12-02-05-pair-spatial-waveforms.md) · [CP comparison plan](../../../docs/development/rounds/2026-12-08-03-controlled-conversion-comparison-plan.md).
