# N5 — shank3 sorting and protocol-v1 curation

2026-12-09. User accepted N4's 14-candidate subset and boundary/shared-core policy. The separate [shank2 acceptance registry](../../../configs/extra4_shank2_native_curated.v1.json) was recorded, checked against original events, committed and pushed with N4 as **366ad3e** before N5. N4's proposal artifacts remain unchanged; accepted-event export belongs to N6. Shank1 acceptance remains pending.

N5 sorting, automated assessment and bounded manual review are complete. **The shank3 subset and exposure policy below are proposals awaiting user acceptance.**

[Review report](../../../results/extra4_shank3/n5-review01/index.html) · [all-cluster evidence](../../../results/extra4_shank3/n5-review01/evidence.html) · [manual ledger](../../../configs/manual_decisions/extra4_shank3.v1.json) · [proposal registry](../../../configs/extra4_shank3_n5_curation.proposed.json) · [shared-exposure report](../../../results/extra4_shank3/n5-exposure02/index.html).

## Three separate results

| Stage | Result |
| --- | --- |
| Kilosort | 17,349 events /43 clusters:14 good,29 mua |
| Bombcell | 5 GOOD,10 MUA,28 NOISE |
| Manual v1 | 10 proposed putative candidates,22 hold,11 withhold |

Candidates: **0,4,9,11,13,14,15,19,20,30**, containing 15,199 original events. All five Bombcell GOOD parents are proposed with explicit exceptions where needed. C9 remains Bombcell NOISE; its independent raw evidence supports a manual morphology exception. This is neither an automatic label intersection nor proof of individual neurons. All43 clusters have individual reasons and links; original labels and assignments remain unchanged.

## Execution and workflow experience

[Signed configuration](../../../configs/extra4_shank3_n5_signed.json), [workflow configuration](../../../configs/workflows/extra4_shank3.json). New run `results/extra4_shank3/n5-signed-scale-01` uses package `shank-4.bin`,512 stored/511 active channels,3,000,000 samples at10,080Hz. Source2045 is excluded at native binary509 (historical259). Scale is **-0.6103515625uV/count**, `invert_sign=False`; all three actual-reader stages, including drift, confirmed this contract. All13 preflight pins passed. Original N1 preparations are preserved.

The existing runner completed sorting, Bombcell, full evidence, gates, label replay and validation without a fatal error or new round-specific sorting/curation runner. Bombcell emitted expected missing-meta and empty-waveform warnings: calibration/channel count were explicitly supplied and independently checked; seven boundary-only clusters have no complete201-sample raw window. Missing evidence remains unavailable, never a pass. Its low-count metric skips are not biological noise determinations.

The new generic `review_shared_exposure.py` compares declared core/shoulder/away domains; `validate_shared_exposure.py` independently verifies them. Shared report rendering now links and pins optional supporting reports from the separate ledger. No scientific thresholds changed. The first exposure rendering is preserved as `n5-exposure01`; `n5-exposure02` adds its standalone HTML entry and clear empty-context panels, with identical numerical arrays.

## Bounded review

The [declared review plan](../../../configs/manual_decisions/extra4_shank3.review-plan.json) sets questions and the one-follow-up stopping rule. Reviewed all inventory and internal-feature pages,538 time-spaced raw examples and195 saved flag examples. All903 pairs were screened numerically;54 panels are supplied. Visual pair adjudication targeted connected warnings and candidate neighbors, not every panel separately.

- C0/C11/C15 feature contrasts retain similar local raw morphology. C0 and C15 preserve their respective source peaks and nearly equal amplitudes. Centered local correlations are0.839 and0.892; diagnostic one-sample shifts improve them to0.905 and0.935. C11's tail has r0.902 and a maximum switching between nearby already-strong sources447/511. These are explicit manual parent-retention exceptions. Timing-phase variation is plausible, not proven; no subgroup or split is adopted.
- Rare short pairs remain disclosed, including possible same-deflection detections in C0 and C13. Passing contamination screens do not guarantee a perfectly pure event list. No silent deduplication is performed.
- C1/C2 and C25/C26 remain holds: similar footprints do not resolve separate-neuron versus partition identity. No merge is adopted.
- C12/C13 and C30/C31 have low common-PC silhouette but different source-aligned footprints/waveforms; no merge is justified. C12 and C31 remain held for their own refractory/stability uncertainty.
- C9's two independently sampled signed raw means show a dominant negative trough despite Bombcell morphology warnings; its automated label is retained. C20 is a qualified low-count exception with passing R/Q, consistent raw events and stable amplitude/centroid, but uncertain confidence and sparse-quarter evidence.
- C33 has a repeatable positive-leading waveform and remains held for interpretation. Sparse plausible populations remain holds; unsupported irregular or boundary-only populations are withheld. Withhold is not a claim that every underlying event is non-neuronal.

The [bounded notes](../../../results/extra4_shank3/n5-review-notes01/index.html) preserve contrast measurements and C9's raw cross-check. These judgments remain open to scientific review; no across-shank identity conclusion is made.

## Exposure proposal

Retain `[100,2999900)`, minus the pinned N1 shared-core mask expanded by500 samples per side with overlaps merged. Core means at least256/512 simultaneously raw-flat channels. The [proposal registry](../../../configs/extra4_shank3_n5_curation.proposed.json) lists the eight exact half-open excluded intervals.

| Domain / effect | Samples or events |
| --- | --- |
| Shared core | 72,005 samples |
| Added shoulder | 9,555 samples |
| Retained exposure | 2,918,240 samples /289.5079365079365s |
| Candidate events omitted | 16 core +21 shoulder;0 boundary |
| Candidate events retained | **15,162** |

Core traces contain acquisition loss, sometimes alongside plausible local spikes. Shoulder examples include large baseline ramps, notably C0/C11/C13/C15, supporting exclusion beyond the exact-flat threshold. The500-sample margin is49.603ms per side, a declared analysis convention rather than a universally measured recovery time. Remaining channel/neighborhood guards stay annotations; no additional per-channel censoring is proposed.

Event centers determine membership; raw windows can cross domain boundaries. Away is not guaranteed clean. Counts and duration are excluded together; rates are descriptive observed-event rates, not corrected biological firing rates. Sorting used the full original time axis. Subset and exposure adoption remain separate decisions.

## Validation and reproduction

- Workflow build and reviewed replay passed; frozen protocol, input/output manifests, source geometry and signed calibration verified. Official Bombcell classifications and raw means were replayed.
- [Independent source/evidence validation](../../../results/extra4_shank3/n5-independent-validation01.json) passed:538 raw samples,144 original-HDF5 electrode windows across36 eligible clusters,120 finite quarter correlations,903 pair coincidences,54 selected-pair identities,195 flag identities and quality counts.
- [Independent exposure validation](../../../results/extra4_shank3/n5-exposure-validation01.json) reconstructs dilation through per-sample prefix-sum membership rather than interval merging; checks all five domains,215 cluster/domain rows, rates, saved raw means and correlations. Synthetic interval reconstruction/padding checks also passed240 cases.
- 17 workflow contract tests and4 signed-reader tests passed. Final report-link, acceptance-accounting and protected-layout checks are recorded in `results/extra4_shank3/n5-final-checks01.json` and `n5-layout-audit01/validation.json`.

Provenance commands (use **fresh destinations**, not these completed paths):

```powershell
.\.venv\Scripts\python.exe scripts/run_native_signed.py --config configs/extra4_shank3_n5_signed.json --preflight-output results/extra4_shank3/n5-preflight01.json
.\.venv\Scripts\python.exe -X utf8 scripts/run_curation_workflow.py --config configs/workflows/extra4_shank3.json --output results/extra4_shank3/n5-workflow01 --mode build --sort
.\.venv\Scripts\python.exe scripts/build_manual_followup.py --config configs/workflows/extra4_shank3.json --plan configs/manual_decisions/extra4_shank3.review-plan.json --output results/extra4_shank3/n5-followup01
.\.venv\Scripts\python.exe scripts/review_shared_exposure.py --config configs/workflows/extra4_shank3.json --output results/extra4_shank3/n5-exposure02 --padding-samples 500
.\.venv\Scripts\python.exe -X utf8 scripts/run_curation_workflow.py --config configs/workflows/extra4_shank3.json --output results/extra4_shank3/n5-review01
```

Original data, historical/native results, labels and archives remain unchanged. Git does not preserve ignored results. Next is explicit pending-subset/policy reconciliation and N6 independent-shank release assembly; no joint sort is launched in N5.

## Acceptance follow-up — 2026-12-09

The user explicitly accepted both the shank3 ten-candidate subset and its boundary/shared-core-plus-shoulder policy, and the pending shank1 seven-candidate subset and boundary-only policy. Separate [shank3](../../../configs/extra4_shank3_native_curated.v1.json) and [shank1](../../../configs/extra4_shank1_native_curated.v1.json) registries record adoption and pin the original proposals. Original proposal reports, ledgers and results remain unchanged. N6 will derive accepted events and the combined release; no assignment changes were authorized.
