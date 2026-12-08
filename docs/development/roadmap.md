# Windows Kilosort4 roadmap

Updated: 2026-12-08. This is the single current tracker. **Next priority: CP2 native-int16 shank0 sorting, after instruction to proceed.** CP1 integration preflight passed without sorting. Corrected conversion and the full-channel quality replay are complete; persistent raw zero plateaus and all shared-loss cores remain. The user identified precision loss in the old float16 conversion. W17's 41-unit release, 89 holds and survey remain preserved historical results; their scientific interpretation needs corrected-input reassessment. Further old-input curation/adoption is deferred. See the [conversion acceptance round](rounds/2026-12-08-01-conversion-v2-acceptance.md).

## Current state and decisions

| Scope | Current state | Authoritative evidence |
| --- | --- | --- |
| Shank0 (first shank) | Selected `w7b-exclude248-01`: 58 original clusters. Accepted v1: 11 putative units / 18,252 derived events. Other 38 hold and nine withhold proposals remain outside the subset, with original labels/events preserved. | [Working run](../../configs/extra4_shank0_working_run.json), [W12 ledger](../reviews/2026-11-24-w12-curation-ledger.csv), [adopted policy](../../configs/extra4_shank0_analysis_policy.v1.json), [W13 freeze](../../configs/extra4_shank0_release.v1.json) |
| Shank1 | Selected all-channel run: 11,324 events / 33 clusters (7 automated good, 26 mua). Accepted v1: 5 putative units / 9,816 derived events. 13 holds deferred; 15 withheld. | [W15A record](rounds/2026-11-24-06-w15a-shank1-baseline.md), [result metadata](../../configs/extra4_shank1_baseline.v1.json) |
| Shank2 | Selected exclusion of b54/global872 and b148/global353. 53 clusters (22 good, 31 mua). Accepted v1: 17 putative units / 27,537 derived events. 19 holds deferred; 17 withheld. | [W16B record](rounds/2026-11-24-11-w16b-shank2-curation.md), [proposal checkpoint](../../configs/extra4_shank2_curation_w16b.proposed.json) |
| Shank3 | Selected b259-exclusion run: accepted v1 has 8 putative units / 6,443 events. Shared core/shoulder omitted with matching exposure. 19 holds deferred; 15 withheld. | [W16C record](rounds/2026-11-24-12-w16c-shank3-curation.md), [proposal checkpoint](../../configs/extra4_shank3_curation_w16c.proposed.json) |
| Shared episodes | Shank3 shared-flat core totals 7.2005 nominal seconds, with a marked detection deficit in both conditions; excluding b259 does not repair it. W16D adopts core/shoulder exclusion for shank3 only; no universal clipping-percentage cutoff. | [W14 shared-episode findings](../reviews/2026-11-24-w14-input-channel-review.md#shared-episodes-are-a-separate-concern) |

**Decision boundary:** The selected runs remain fixed in the [run registry](../../configs/extra4_working_runs.v1.json). The user separately accepted the 30 putative units and the W16D analysis policy, recorded in [accepted v1](../../configs/extra4_shanks123_curated_v1.json). Historical W16A/B/C and W16D proposal files remain unchanged. The [accepted ledger](../reviews/2026-11-24-w16d-accepted-curation-ledger.csv) records 30 accepted, 51 deferred holds and 47 withheld; no merge or source relabeling. Automatic good labels are not curated neurons. Shank0's W12 acceptance remains unchanged.

Latest round: [CP1 native-int16 preflight](rounds/2026-12-08-04-cp1-native-int16-preflight.md), [report](../../results/extra4_shank0/cp1-native-preflight01/index.html). Package binary/probe and CPU/CUDA calibration checks passed; proposed config remains preflight-only. Previous round: [Corrected recording quality replay](rounds/2026-12-08-02-corrected-recording-quality.md), [report](../../results/extra4/corrected-quality01/index.html). Diagnostic only: 95 rounding-only flat channel-samples removed; all shared-core intervals unchanged. Previous round: [Converter 2.0.0 Windows acceptance and full-recording comparison](rounds/2026-12-08-01-conversion-v2-acceptance.md), [report](../../results/extra4/conversion-v2-audit01/index.html). No new sorting or adoption. Prior round: [Standalone collaborator survey package](rounds/2026-12-03-02-collaborator-survey-package.md), [distributable ZIP](../../outputs/extra4-pair-survey-v1.zip). Independent reviewer responses are collected as separate JSON files; no adoption changes. Previous round: [Pair recommendations and decision survey](rounds/2026-12-03-01-pair-recommendations-survey.md), [open survey](../../results/extra4/pair-decisions01/index.html). All 113 pairs have recommendations; no merge or new unit acceptance applied. The survey covers 73 held clusters, with the other 16 listed separately. Prior round: [HR2 shank0 reassessment](rounds/2026-12-02-04-hr2-shank0-held-review.md), [report](../../results/extra4_shank0/hr2-checkpoint01/index.html), [38-row recommendations](../reviews/2026-12-02-hr2-shank0-hold-reassessment.csv). All 38 remain recommended holds; no additions or adoption changes. Residual event-attribution/isolation questions are explicit; review completion does not mean each hypothesis is resolved. Previous round: [HR1 inventory and targeted plan](rounds/2026-12-02-03-hr1-held-cluster-inventory.md), [89-row review ledger](../reviews/2026-12-02-hr1-held-review-plan.csv), [report](../../results/extra4/hr1-held-inventory01/index.html). Planning only; no curation changes. Latest planning decision: [held-cluster review priority](rounds/2026-12-02-02-held-cluster-review-plan.md). Latest documentation review: [2026-12-02 cleanup](rounds/2026-12-02-01-documentation-review.md). Latest scientific diagnostic: [2026-11-30 plateau audit](rounds/2026-11-30-01-extra4-rail-audit.md); no adoption change. Latest presentation: [comprehensive PDF export](rounds/2026-11-24-18-extra4-detailed-pdf.md). The [documentation map](../README.md) identifies the scientific release, corrected tables and sharing artifacts.

<a id="planned-rounds-extra_4-through-a-full-recording-checkpoint"></a>
<a id="proposed-next-milestone-reviewed-four-shank-extra_4-release-v1"></a>

## Completed milestone: reviewed four-shank extra_4 release v1

The user accepted this sequence after W14. Achieved at W17: a selected run per analyzed shank, a decision/reason for every output cluster, explicitly accepted putative-unit subsets and analysis policies, and combined event/unit tables and summaries on the original sample axis. Reuse shank0's frozen v1. Review coverage, not a target neuron count, determines completion.

| Round | Bounded work | Exit condition |
| --- | --- | --- |
| W15A - Complete: reusable runner and shank1 baseline | Parameterize verified input/probe/settings/output identity; validate against shank0's run contract and mapping expectations. Sort shank1 with all 512 channels and generate baseline quality annotations and diagnostics. | Verified first new-shank sort; complete provenance; no transfer of pilot cluster IDs or hard-coded counts. |
| W15B - Complete: shank2 sensitivity | Following explicit condition authorization, compare all channels with exclusion of b54/global872 and b148/global353, keeping settings matched. Review waveform support, population redistribution and artifact exposure rather than optimizing the automatic-good count. | Evidence-backed working-run recommendation; document benefits, losses and unresolved channels. |
| W15C - Complete: shank3 sensitivity and shared episodes | Compare all channels with exclusion of b259/global2045 if authorized. Evaluate detections and preprocessing around W14's shared flat episodes, plus cluster stability away from them. | State whether a usable working result is supported; distinguish channel-specific and shared-episode problems. No automatic temporal mask. |
| W15D - Complete: working runs selected | Reconcile the three baseline/comparison reports and present one run recommendation per shank, with any further diagnostic experiment justified explicitly. Record the user's selections separately from cluster acceptance. | Intermediate milestone: a documented working-run set ready for curation, or a named shank deferred with its reason and next experiment. |
| W16A - Complete: reusable curation and shank1 proposals | Generalize pilot review/report tools and verify transferred calculations against shank0 reference outputs. Review all shank1 good/mua clusters, focused competitors, raw support, temporal stability and artifact exposure. | Full shank1 proposal ledger; no automatic-good-as-neuron shortcut. |
| W16B - Complete: shank2 proposals | Review every cluster in the selected shank2 run using the validated tools; prioritize altered populations and remaining channel-quality concerns. | Full shank2 proposal ledger with accept-as-putative, hold and withhold reasons. |
| W16C - Complete: shank3 proposals and exposure review | Review every selected-run cluster with explicit attention to shared episodes, local event concentration and waveform/temporal support. | Full shank3 proposal ledger; identify whether annotation-only handling is sufficient for each proposed analysis or further evidence is needed. |
| W16D - Complete: accepted subsets, policies and derived v1 | Present concrete per-shank subsets and exposure policies for explicit acceptance. Then create versioned derived tables, rasters, rates, waveform/amplitude summaries and omission/quality records. | Accepted revisions with preserved original identities and auditable denominators; proposals remain separate from adopted decisions. |
| W17 - Complete: combined release and reproducibility audit | Combine accepted shank0-3 revisions; check common time axis, run-qualified identities, mapping, counts, flags and manifests; replay derived summaries and issue a recording-wide report. | Reviewed extra_4 release v1, with accepted units, all-cluster ledgers, holds/withholds, quality limitations and reproducible provenance. |

The table above records completed work. Original sequencing and contingency plans remain in the [post-W14 plan](rounds/2026-11-24-04-extra4-release-plan.md) and [W9-W17 plan](rounds/2026-11-23-08-extra4-roadmap-plan.md); they are not new scheduled work.

Release requires complete cluster accounting, explicit subset/policy acceptance, checked mapping/time/counts, quality availability distinguished from clean data, matching event/exposure denominators and reproducible provenance. Do not infer cross-shank neuron uniqueness or complete neuron recovery.

## Latest diagnostic follow-up

[2026-11-30 two-sided plateau audit](rounds/2026-11-30-01-extra4-rail-audit.md) scans all 2,048 extra_4 channels for zero and negative plateaus and compares channel minima. [Report and evidence](../../results/extra4/rail-audit-2026-11-30/index.html). Diagnostic only; accepted release v1 and its policies are unchanged.

## Next work

User-directed next sequence: [CP1–CP3 historical-versus-native-int16 comparison](rounds/2026-12-08-03-controlled-conversion-comparison-plan.md): validate package int16 integration → one fresh shank0 sort → compare with the frozen historical result. Native lossless int16 is the intended future sorter input. No float32 bridge or planned old-input reruns; the precision-only question may remain unanswered. Preserve source1921 exclusion through identity translation, validate reader scale/polarity and record all workflow differences. CP1 is complete; no sorting launched.

The user prioritized finishing extra_4 curation through held-cluster review on 2026-12-02. **Conversion validation and corrected-input quality/sorting design now take priority. Retain survey responses as historical assessments; resume HR3 only after input validity and the comparison plan are settled**, using the existing selected runs and the [frozen all-cluster ledger](../reviews/2026-11-24-w17-four-shank-ledger.csv). HR labels identify this follow-up sequence without renumbering W18's already documented preservation task. This is a work plan, not acceptance of additional units or policies.

### Held-cluster review sequence

| Round | Scope | Reviewable outcome |
| --- | --- | --- |
| HR1 - Complete: inventory and targeted review plan | Reconcile all 89 holds: shank0 38, shank1 13, shank2 19, shank3 19. Group recorded uncertainties: sparse evidence, refractory/isolation failure, overlapping populations, temporal instability and quality exposure. Identify the additional evidence needed for each cluster/group. | One run-qualified review ledger with all holds, original reasons, existing evidence, proposed follow-up and priority. No repeated broad screening without a specific unresolved question. |
| HR2 - Complete: shank0 bounded reassessment | Revisit its 38 held clusters and relevant within-run competitors. | Per-cluster recommendation, evidence and remaining uncertainty; distinguish duplicate/split-population hypotheses from independent unit support. |
| HR3 - Shank1 holds | Revisit its 13 held clusters. | Same evidence standard and complete accounting, including sparse clusters that may remain inconclusive. |
| HR4 - Shank2 holds | Revisit its 19 held clusters, emphasizing unresolved overlap and quality-affected events. | Explicit evidence for inclusion, withholding or remaining uncertainty; do not treat a low R/Q value alone as acceptance. |
| HR5 - Shank3 holds | Revisit its 19 held clusters with shared-loss and retained-exposure context. | Recommendations distinguish original-time stability, retained-domain evidence and shared-loss effects; no silent transfer of temporal masks to newly proposed units. |
| HR6 - Combined decision and policy checkpoint | Reconcile all 89 reviews; document any implications for the existing accepted units. Present proposed subset changes and the exposure/annotation policy for any additions. | User-reviewable decisions, reasons and evidence for every held cluster. Explicit acceptance before changing the adopted subset or policy. |
| HR7 - Accepted revision and report update, if needed | After acceptance, create a new versioned derived release with original identities, event/exposure accounting, full decision ledger and updated reports. If no changes are adopted, retain v1 and publish the review outcome separately. | Validated revision or documented no-change outcome; no overwriting of v1 or its sharing artifacts. |

These are bounded rounds, not a requirement to fit each into one chat. HR1 may refine the review order or split a difficult population into a separate investigation. Complete review means every hold has a documented reassessment and justified disposition; it does not require forcing uncertain clusters into accepted or withheld categories or reaching a target neuron count. Any remaining holds must name the missing evidence and a concrete reason for deferral.

Existing accepted/withheld clusters may be inspected as competitors or controls when relevant. This does not authorize automatic merges, splits, relabeling, rerunning Kilosort or adopting a new preprocessing mask. If such an intervention is needed, propose a bounded experiment and preserve the originals. Use the November 30 plateau audit as diagnostic context; hardware-rail interpretation remains unresolved without original ADC/conversion metadata.

### Deferred preservation and other scope

**W18 preservation/handoff follows this curation checkpoint.** Preserve both frozen v1 and any subsequently accepted revision, corrected tables, separate sharing ZIP/PDF, plateau audit and held-review evidence. Identify the destination and verify copied artifacts before claiming backup completion. Routine preservation safeguards continue throughout; deferring W18 does not authorize deletion or overwrite. Git commit/push alone is not a backup of ignored results.

The existing sharing reports describe the preserved float16-derived v1, now subject to corrected-input reassessment; see the [report/package guide](../README.md#reports-and-sharing). They do not yet include the held-cluster follow-up. Stimulation recordings, other extra recordings and unrelated analysis remain separate scope.

## Implementation references and boundaries

Use independent sorting per shank and the verified separate 512-channel binaries. Keep binary width and original sample axis intact when omitting electrodes in the sorter. The [W13 expansion procedure](extra4-expansion.md) is a **frozen design snapshot**; its future-tense W14 statements are superseded by the [W14 input/quality contract](../WINDOWS_QUALITY.md#w14-remaining-shank-input-and-quality-contract). W15A implemented the [configuration-driven runner and baseline contract](../WINDOWS_QUALITY.md#w15-configuration-driven-sorting-and-baseline-contract); W16A implemented and validated the [generalized curation evidence contract](../WINDOWS_QUALITY.md#w16a-generalized-curation-evidence-contract). Existing pilot scripts must not be applied to another shank by changing paths alone.

The [Windows quality reference](../WINDOWS_QUALITY.md) owns scientific methods and output definitions; [Windows setup](windows-setup.md) owns environments/storage; [the detector guide](../CUSTOM_PIPELINE_WINDOWS.md) owns imported Mac execution and sidecar semantics. Preserve full-2048-channel coincidence definitions when projecting annotations onto individual shanks. Accepted W16D policies apply only to their versioned subsets; they are not automatically transferred to future units.

Scope remains extra_4's four shanks. extra_5/extra_6, stimulation-specific handling, SpikeInterface adoption, cross-recording neuron matching and biological synchrony conclusions are deferred.

## Completed checkpoints and history

| Checkpoint | Evidence |
| --- | --- |
| Independent Windows root and preserved worker | [Consolidation](rounds/2026-11-22-02-project-consolidation.md) |
| FAISS repair with Windows protections retained | [Runtime repair](rounds/2026-11-22-03-windows-dll-repair.md); active locks/runtime instructions in Windows setup |
| Historical all-channel pilot and matched control/exclusion sorts | [W7B findings](../reviews/2026-11-23-w7b-sensitivity-findings.md); reference runs are not the accepted subset |
| Shank0 reviews and accepted derived subset | [W12 findings](../reviews/2026-11-24-w12-curated-subset.md), [W13 release audit](../../results/extra4_shank0/w13-release01/index.html) |
| Remaining-shank input and quality review | [W14 findings](../reviews/2026-11-24-w14-input-channel-review.md) |

Detailed older counts, diagnostic thresholds and pending-at-the-time recommendations remain in their dated findings/rounds. They are not repeated here as competing status summaries.

Spatial supplement: [Phy copy verification and all 113 selected-run pair maps](rounds/2026-12-02-05-pair-spatial-waveforms.md). c0/c2 have distinct, quarter-consistent raw peaks; separation evidence does not resolve within-cluster purity. Accepted v1 and HR2 hold decisions are unchanged.
