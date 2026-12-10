# N4 â€” shank2 sorting and protocol-v1 curation

2026-12-09. User authorized shank2 sorting/curation through the reusable workflow after cleanup commit `8d99ded`. Sorting, automated assessment and bounded manual review are complete. **Subset and exposure policy accepted by the user on 2026-12-09.** The original proposal and report remain preserved. See the [acceptance registry](../../../configs/extra4_shank2_native_curated.v1.json). N4 commit/push and subsequent N5 execution are authorized.

[Report](../../../results/extra4_shank2/n4-review01/index.html) Â· [all-cluster evidence](../../../results/extra4_shank2/n4-review01/evidence.html) Â· [manual ledger](../../../configs/manual_decisions/extra4_shank2.v1.json) Â· [proposal](../../../configs/extra4_shank2_n4_curation.proposed.json) Â· [independent validation](../../../results/extra4_shank2/n4-independent-validation02.json).

## Three separate results

| Stage | Result |
| --- | --- |
| Kilosort | 41,788 events /51 clusters:22 good,29 mua |
| Bombcell | 8 GOOD,18 MUA,24 NOISE,1 NON-SOMA |
| Manual v1 | 14 proposed putative,21 hold,16 withhold |

Candidates: **1,2,8,10,11,13,16,17,18,19,22,23,25,38** (25,141 original events). All eight Bombcell GOOD clusters are proposed; six additional candidates have explicit manual exceptions. C25 is Bombcell NOISE, retained on raw waveform/stability/isolation evidence rather than by automatic label intersection. Every cluster has an individual reason; every candidate has a resolution for every non-passing gate. No merge, split, event deletion or label replacement was applied.

## Input and execution

New run `results/extra4_shank2/n4-signed-scale-01`; [signed configuration](../../../configs/extra4_shank2_n4_signed.json), [workflow configuration](../../../configs/workflows/extra4_shank2.json). Package `shank-3.bin`,3,000,000 samples,512 stored channels,510 active. Exclude source872/353, native columns216/81 (historical columns54/148), as supported by the corrected-source review. Source order and original time axis are unchanged.

Physical sample rate10,080Hz; negative scale **-0.6103515625uV/count**, `invert_sign=False`. Guarded preflight passed13 pins; actual-reader checks confirmed signed calibration through sorting. RTX5090 execution completed; original input/output contracts and frozen protocol remain verified. The original N1 preparation is unchanged.

Commands, run from the project root:

```powershell
.\.venv\Scripts\python.exe scripts/run_native_signed.py --config configs/extra4_shank2_n4_signed.json --preflight-output results/extra4_shank2/n4-preflight01.json
.\.venv\Scripts\python.exe -X utf8 scripts/run_curation_workflow.py --config configs/workflows/extra4_shank2.json --output results/extra4_shank2/n4-workflow01 --mode build --sort
.\.venv\Scripts\python.exe scripts/build_manual_followup.py --config configs/workflows/extra4_shank2.json --plan configs/manual_decisions/extra4_shank2.review-plan.json --output results/extra4_shank2/n4-followup02
.\.venv\Scripts\python.exe -X utf8 scripts/run_curation_workflow.py --config configs/workflows/extra4_shank2.json --output results/extra4_shank2/n4-review01
```

These are provenance commands, **not rerun destinations**. Use fresh paths for reproduction. Initial workflow has an unreviewed snapshot; the final replay consumes the separate completed manual ledger. `n4-followup01` is the first diagnostic rendering; `n4-followup02` adds guarded validation/provenance with identical diagnostic arrays. Neither changes assignments. No N3 script was copied as the N4 runner.

## Bounded review and findings

The [declared plan](../../../configs/manual_decisions/extra4_shank2.review-plan.json) records the questions and stopping rule. Reviewed all inventory/quarter and internal-feature pages,719 time-spaced raw samples and269 saved flag examples. All1,275 pairs were screened numerically;86 panels were produced. Visual pair review targeted overlap warnings and candidate neighbors; this is not a claim that all86 panels were separately adjudicated.

- C4/C5 and C35/C36 remain unresolved overlap cases. No merge is justified by the current evidence.
- C13/C22 feature contrasts retain the same raw peak and closely matching footprint/amplitude; their branch observations are explicit G5 exceptions, not assumed evidence of multiple neurons. C13 local centered r=0.951 (0.969 at a one-sample shift); C22 r=0.908 without shifting. These descriptive contrasts are not new gate thresholds.
- C24 has a48-event shifted raw branch (local zero-shift r=0.197); C26/C27/C29/C35 retain unresolved amplitude/footprint structure. No exploratory split is adopted.
- C15's4-sample short pair may double-detect one deflection; unchanged-parent purity is unresolved. C12 is withheld after supported Bombcell refractory failure and short-event review.
- Tiny repeated/off-center detections around disturbed signals are withheld; sparse but plausible spikes such as C6/C28/C33/C45 remain holds. Withhold does not mean every event is non-neuronal.
- C3's positive local waveform is consistent, but the NON-SOMA interpretation remains unresolved; the label alone is not proof of artifact.

## Exposure proposal

Keep `[100,2999900)` and remove the exact shared-core intervals `[994674,995488)` and `[995489,995495)` from both events and duration. This is820 samples (about81ms) where the pinned N1 mask records at least256 of512 raw-flat channels. **Proposed exposure297.51785714285717s;25,135 retained candidate events**, removing one C19 boundary event and five C11 shared-core events. No extra shoulder or per-channel censoring is proposed; other guards remain annotations.

All five C11 core examples contain plausible local spikes. The proposed common-time exclusion addresses acquisition loss in the surrounding shank, not an assertion that those five spikes are artifacts. User acceptance of this policy is separate from accepting the14 candidates. No adopted event export was created.

## Validation and reusable changes

- Workflow build/replay passed, official Bombcell classifications replayed, signed reader/frozen protocol verified. Independent source validation checked719 raw samples,200 original-HDF5 electrode windows across50 eligible clusters,161 finite quarter correlations,1,275 pair coincidences,86 selected-pair identities,269 flag identities and source-keyed quality counts. C40 has no eligible complete window.
- The independent validator also passed against preserved shank1 evidence before N4 use. Checks sample original ADC windows; full native-binary identity relies additionally on the pinned export verification.
- 17 workflow contract tests and 4 signed-reader tests passed. [Final checks](../../../results/extra4_shank2/n4-final-checks01.json) verified 578 report links, all 51 cluster sections, proposed event/duration accounting and 42 identical follow-up arrays plus identical figures. [Layout audit](../../../results/extra4_shank2/n4-layout-audit01/validation.json) passed with 367 preserved archive files and no errors.
- New generic `validate_curation_evidence.py` supports runs without a historical baseline; `build_manual_followup.py` renders declared diagnostic contrasts. Shared report rendering adds decision summaries and linked all-cluster evidence. Manual decisions remain separate JSON; scientific thresholds are unchanged.

Original data, frozen labels/results and archives remain unchanged. Generated results are ignored by Git and require separate preservation. The [roadmap](../roadmap.md) owns pending acceptance and the next authorized round.

## User acceptance

The user accepted all 14 candidates and the exact exposure policy above. Expected accepted accounting is 25,135 events over 297.51785714285717 seconds. The separate registry supersedes the pending status in preserved proposal artifacts; no original labels or assignments change. Accepted-event export remains part of N6 release assembly. Shank1 acceptance remains pending.
