> Archived 2026-12-09 from `docs/README.md`. This is historical material, not current operating instructions. [Current project](../../../README.md). Relative Markdown links were relocated; missing Mac result links identify outputs not present in this Windows checkout.

# Documentation map and working convention

Updated 2026-12-09. Start with the root README and the single current tracker, then read only the references relevant to the task. This project applies the supplied [documentation workflow](../../../docs/documentation-workflow.md) pragmatically.

## Active references

| Document | Owns |
| --- | --- |
| [Project README](../../../README.md) | Purpose, preservation boundaries and entry points |
| [Roadmap](roadmap.md) | Current status, agreed future rounds and open decisions |
| [Windows setup](windows-setup.md) | Root environments, storage, recovery and reproduction commands |
| [Three-stage curation workflow](../../../docs/CURATION_WORKFLOW.md) | Agreed strategy, stage boundaries, comparison deliverables and preservation |
| [Stage 3 manual curation protocol v1 — frozen](../../../docs/CURATION_PROTOCOL_V1.md) | Approved manual decision rules, bounded review, stopping criteria and audit records; unit acceptance is separate |
| [Windows quality reference](WINDOWS_QUALITY.md) | Kilosort review/output contracts, explicitly scoped by round |
| [Windows viewers](../../../docs/development/viewers.md) | Launcher targets and viewer limitations |
| [Windows custom detector](../../../docs/CUSTOM_PIPELINE_WINDOWS.md) | Separate `.venv-detector` workflow and quality sidecar |
| [Dated rounds](../../../docs/development/rounds) | What changed, what was validated and what remained unresolved at that date |

## Native-input evidence

The [roadmap](roadmap.md#agreed-production-sequence) owns the agreed N1–N6 / J1–J4 schedule. Conversion and comparison validation do not constitute native production curation or acceptance.

| Reference | Scope |
| --- | --- |
| [N3 shank1 protocol-v1 curation](../../../docs/development/rounds/2026-12-09-07-n3-shank1-protocol-v1.md) | First prospective v1 application;33 clusters,7 proposed units; subset/policy acceptance pending |
| [Native shank0 acceptance](../../../docs/development/rounds/2026-12-09-06-shank0-acceptance.md) | Nine accepted putative units and boundary/annotation policy;18,121 retained events |
| [N2P correction and rerun](../../../docs/development/rounds/2026-12-08-13-n2p-corrected-polarity-sort.md) | Validated signed-scale path; exact event/cluster equivalence with N2, corrected waveform polarity |
| [Native polarity audit](../../../docs/development/rounds/2026-12-08-12-native-input-polarity-audit.md) | Correct package export; confirmed Kilosort post-drift sign propagation defect; correction/rerun gate |
| [N2 Bombcell trial](../../../docs/development/rounds/2026-12-08-11-n2-bombcell-trial.md) | All 56 clusters compared; diagnostic labels and integration caveats, no adoption |
| [N2 shank0 review](../../../docs/development/rounds/2026-12-08-10-n2-shank0-production-curation.md) | Fresh production sort, all 56 cluster proposals, nine-candidate subset and policy pending acceptance |
| [N1 production setup](../../../docs/development/rounds/2026-12-08-09-n1-native-production-setup.md) | Four validated 10,080-Hz preflight-only configurations; each requires a separately authorized run configuration |
| [Conversion acceptance](../../../docs/development/rounds/2026-12-08-01-conversion-v2-acceptance.md) and [corrected quality review](../../../docs/development/rounds/2026-12-08-02-corrected-recording-quality.md) | Verified native-int16 preparation and persistent raw quality issues |
| [CP1 integration](../../../docs/development/rounds/2026-12-08-04-cp1-native-int16-preflight.md) and [CP2 sort](../../../docs/development/rounds/2026-12-08-05-cp2-native-int16-sort.md) | Native shank0 engineering/comparison run at historical 10,000 Hz; not the new 10,080-Hz production run |
| [CP3 comparison](../../../docs/development/rounds/2026-12-08-06-cp3-historical-native-comparison.md) and [CP4 focused review](../../../docs/development/rounds/2026-12-08-07-cp4-focused-native-review.md) | Correspondence and curation proposals; original run-qualified identities remain essential |

## Decisions and preserved evidence

The following acceptance records govern the historical float16-derived v1 only. They are not automatically adopted for native-input runs.

| Reference | Scope and interpretation |
| --- | --- |
| [W17 release metadata](../../../configs/extra4_release.v1.json) and [combined ledger](../../../docs/reviews/2026-11-24-w17-four-shank-ledger.csv) | Authoritative historical reviewed four-shank scientific v1: accepted identities, policies, all-cluster accounting and validation provenance. |
| [Selected-run registry](../../../configs/extra4_working_runs.v1.json) | One historical adopted run per shank; alternative sorts are evidence, not populations to mix. |
| [W16D acceptance](../../../configs/extra4_shanks123_curated_v1.json) and [accepted ledger](../../../docs/reviews/2026-11-24-w16d-accepted-curation-ledger.csv) | Accepted shanks1-3 subsets and separately accepted exposure policy; supersedes earlier proposals without rewriting them. |
| [W12 acceptance ledger](../../../docs/reviews/2026-11-24-w12-curation-ledger.csv) and [revision](../../../configs/extra4_shank0_curated_v1.json) | Historical accepted shank0 subset. Acceptance fields supersede earlier wording retained in reasons. |
| [Adopted shank0 policy](../../../configs/extra4_shank0_analysis_policy.v1.json) | Accepted boundary/exposure and annotation policy; not automatic acceptance for other shanks |
| [W13 release](../../../configs/extra4_shank0_release.v1.json) and [expansion procedure](../../../docs/development/extra4-expansion.md) | Hash-pinned checkpoint and procedure as of W13. Statements about future W14 work are historical; use the roadmap and W14 contract for subsequent implementation. Do not edit the pinned procedure. |
| [W14 input/proposal metadata](../../../configs/extra4_remaining_shanks_w14.proposed.json) and [channel ledger](../../../docs/reviews/2026-11-24-w14-channel-proposals.csv) | Verified inputs and proposed channel decisions; a commit does not adopt exclusions |
| Earlier [review findings/ledgers](../../../docs/reviews) | Evidence and proposals at their named round, not competing current decisions |
| [Mac setup](../mac-pre-windows/setup.md), [methods](../mac-pre-windows/METHODS.md), [decisions](../mac-pre-windows/DECISIONS.md), [outputs](../mac-pre-windows/OUTPUTS.md), [viewer handoff](../mac-pre-windows/VIEWER_HANDOFF.md), [progress](../mac-pre-windows/PROGRESS.md) | Inherited detector history. Do not execute its `.venv` setup instructions in the Windows sorter environment. The current imported detector is governed by the Windows detector guide and its pinned upstream sources. |
| [User labels](../../../docs/reviews/ma50_user_review.json) and [provenance](../../../docs/reviews/provenance.json) | Preserved expert review evidence, not labels for the current Kilosort units |

Keep existing reference paths and frozen bytes intact. If a pinned reference becomes stale, clarify its scope in an active entry point or add a new revision; never repair its checksum by rewriting the original manifest.

## Reports and sharing

These artifacts describe preserved historical v1. They do not include native-int16 production or the later CP/HR assessments.

| Artifact | Intended use and limits |
| --- | --- |
| [Revised W17 HTML](../../../results/extra4/w17-report-revision02/index.html) | Historical v1 detailed presentation, including all 186 decisions; predates native-input reassessment. Its local links require the project artifacts. |
| [Corrected unit workbook](../../../results/extra4/w17-report-revision02/units.xlsx) and [CSV](../../../results/extra4/w17-report-revision02/units.csv) | Consistent 32-field export for all 41 accepted units. Prefer these to the frozen release's original union-schema unit CSV. Correction affects presentation, not acceptance or event counts; [revision record](../../../docs/development/rounds/2026-11-24-16-w17-report-revision.md). |
| [Eight-page summary PDF](../../../outputs/extra4-team-sharing-v1/extra4-team-summary.pdf) | Standalone team overview, methods, limitations and compact accepted-unit tables. |
| [Sharing ZIP](../../../outputs/extra4-team-sharing-v1.zip) | Summary PDF, corrected workbook/CSV, all-cluster decisions and portable HTML/evidence. Extract the whole ZIP before using relative links. Does not contain the comprehensive PDF, raw recording or event-level release. |
| [63-page comprehensive PDF](../../../outputs/extra4-detailed-report-v1/extra4-comprehensive-report.pdf) | Separate standalone detailed report with all cluster reasons and 48 embedded historical waveform figures. Internal links work without the project; downloadable datasets and interactive filtering are not embedded. |
| [November 30 plateau audit](../../../docs/development/rounds/2026-11-30-01-extra4-rail-audit.md) | Later diagnostic evidence, not a revised scientific release or new exclusion policy. November 24 sharing reports predate it. |

Sharing provenance: [summary/package](../../../configs/extra4_team_sharing.v1.json), [comprehensive PDF](../../../configs/extra4_detailed_pdf.v1.json). These artifacts serve different audiences; they are not competing scientific revisions. They remain ignored local outputs and need preservation separately from Git.

## Update loop

1. Read README, roadmap and the latest linked round before work.
2. Complete and verify the bounded task. Distinguish implementation, validation, proposal and adoption.
3. Update the owning reference only when its meaning changes; put current status and future work in the roadmap.
4. Write one dated record per substantive round, using `YYYY-MM-DD-NN-short-title.md`. Link evidence instead of copying it into multiple summaries.
5. Check links, preservation and the diff. Commit/push only under the user's normal authorization workflow.

Scientific acceptance is explicit and versioned. A plan, automated label, passing software test or source hash does not establish neuronal identity. Retain holds and unavailable quality assessments without converting them to noise or clean time.

For documentation-only work, check local links and anchors, protected hashes and the changed-file scope. Do not rerun expensive recording analysis. Local result links may be unavailable in a fresh clone; the Windows setup guide owns storage/recovery instructions. The supplied documentation-workflow reference and historical round records are not extra current trackers.
