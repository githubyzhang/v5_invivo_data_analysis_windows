# N6 — accepted native-int16 independent-shank release

2026-12-09. **Accepted subsets derived and validated.** The user explicitly accepted the shank3 subset/exposure policy and the pending shank1 subset/policy. Their separate acceptance registries were committed and pushed with N5 as **577e512** before N6. All four independent-shank subsets and policies are now accepted; no new scientific acceptance is inferred by this release builder.

[Combined report](../../../results/extra4/n6-release03/index.html) · [all-cluster waveforms](../../../results/extra4/n6-release03/evidence.html) · [release registry](../../../configs/extra4_native_release.v1.registry.json) · [independent validation](../../../results/extra4/n6-validation02.json).

## Released population

| Shank (zero-based) | Original clusters | Accepted putative | Hold | Withhold | Retained accepted events | Exposure seconds |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 0 | 56 | 9 | 29 | 18 | 18,121 | 297.5992063492063 |
| 1 | 33 | 7 | 11 | 15 | 10,583 | 297.5992063492063 |
| 2 | 51 | 14 | 21 | 16 | 25,135 | 297.51785714285717 |
| 3 | 43 | 10 | 22 | 11 | 15,162 | 289.5079365079365 |
| Total | **183** | **40** | **83** | **60** | **69,001** | Per-shank, not pooled |

All 109,827 original events remain traceable. The 40 unchanged accepted parents contain 69,045 original events: 2 boundary,21 core and21 shoulder events are omitted under accepted policies. The release does not merge, split, deduplicate or relabel original sorter arrays. No joint sort was launched.

S1 contains 63 Kilosort good and 120 mua clusters. S2 contains 22 Bombcell GOOD,61 MUA,97 NOISE and3 NON-SOMA clusters. S3 is the independently recorded manual decision set. The report includes cross-tabulations, original and retained event counts, each shank's decision IDs, all 183 reasons/exceptions, and waveform/raw-evidence links. Nineteen accepted parents are not Bombcell GOOD. All 40 accepted parents carry documented gate exceptions; these qualifications remain visible, not silently removed by acceptance. Agreement between stages is not measured accuracy.

## Policies and files

Shanks 0/1 retain event centers in `[100,2999900)` with other quality warnings as annotations. Shank2 additionally excludes its exact shared-loss core. Shank3 additionally excludes its shared-loss core plus 500-sample shoulders, merged as eight intervals. Every event/time exclusion uses the same half-open intervals; no extra per-channel censoring is introduced. The [release configuration](../../../configs/extra4_native_release.v1.json) selects the unchanged acceptance registries.

`results/extra4/n6-release03/` contains:

- `index.html`: combined three-stage report and searchable all-cluster ledger; `evidence.html`: all-shank frozen waveform figures and review links.
- `units.json`: 40 uniform accepted-unit records; `clusters.json`: 183 records with separate original labels, manual status, reasons, exceptions, source peak and parent-level numerical gates. Missing source peaks remain null, never zero or a fabricated channel. Gate values retain the source table representation; no gate is recomputed on time-filtered events.
- `shankN/accepted-events.npz`: original event index, original sample, original cluster and seconds from recording origin (`sample/10080`). Unit identity includes recording, run, shank and cluster.
- `shankN/all-event-lineage.npz`: all original events, manual decision code (`0=accepted`, `1=hold`, `2=withhold`), policy eligibility and accepted-retained mask. Policy eligibility does not grant acceptance to held/withheld clusters.
- Per-shank retained intervals and acceptance/manual/workflow snapshots; combined summary, source-hash provenance and release manifest.

Retained rates use each unit's own shank exposure. There is no pooled four-shank denominator; cross-shank temporal analyses need an explicitly defined common time domain. Exposure censoring changes derived analysis, not original Kilosort inputs or labels. The report links existing project evidence and is not a portable sharing package. Historical float16-derived releases remain separate, preserved and unpooled.

## Implementation and validation

The reusable `build_native_release.py` consumes explicit workflow/review/acceptance references, verifies signed-reader/input contracts and frozen protocol, rejects unaccepted or mismatched populations, and writes only a fresh result directory. `validate_native_release.py` independently reconstructs a full sample mask (rather than the builder's interval-membership calculation), audits every event and cluster field, verifies source hashes/manifests and follows local report links.

Validation passed for all 109,827 original events, 183 clusters and 40 uniform accepted-unit records. Shank0's exported arrays exactly match its previously accepted export. All 1,696 HTML links/anchors resolve. A second complete build was **byte-identical across all 31 manifest entries** ([reproducibility receipt](../../../results/extra4/n6-reproducibility01.json)). Five new release-contract tests plus 17 workflow and 4 signed-reader tests passed.

The first incomplete build (`n6-release01`) exposed missing source peaks in boundary-only clusters; these now remain null. `n6-release02` preserved correct numerical output but failed link validation because older review reports lack `evidence.html`. The final `n6-release03` uses the available source-review page and adds direct raw/pair links. These earlier build attempts are preserved as diagnostics, not alternate releases. The tracked registry selects only `n6-release03`.

Reproduce with fresh destinations:

```powershell
.\.venv\Scripts\python.exe -X utf8 scripts/build_native_release.py --config configs/extra4_native_release.v1.json --output results/extra4/NEW-RELEASE
.\.venv\Scripts\python.exe -X utf8 scripts/validate_native_release.py --result results/extra4/NEW-RELEASE --output results/extra4/NEW-VALIDATION.json
```

N6 completes the independent-shank release checkpoint. Accepted putative units are not independently proven neurons; residual artifacts, bounded-review uncertainty and unresolved holds remain documented. Git preserves methods/configuration, not ignored result artifacts. Next is J1: prepare and validate one joint2,048-channel input and execution contract before any joint sorting or comparison.
