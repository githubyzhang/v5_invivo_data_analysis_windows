# Documentation map

Start with [README](../README.md) and the [roadmap](development/roadmap.md). Current state belongs only in the roadmap; dated rounds are historical observations, not competing trackers.

## Active references

| Question | Owner |
| --- | --- |
| What is next, and what has been accepted? | [Roadmap](development/roadmap.md) |
| What are the three result sets? | [Curation strategy](CURATION_WORKFLOW.md) |
| What rules guide manual review? | [Frozen protocol v1](CURATION_PROTOCOL_V1.md) |
| How do we run and validate the pipeline? | [Reusable runner](CURATION_RUNNER.md), [code map](../scripts/README.md) |
| Which environment/input should I use? | [Windows setup](development/windows-setup.md) |
| What do polarity and quality warnings mean? | [Quality/calibration reference](WINDOWS_QUALITY.md) |
| Which data do the viewers display? | [Viewer guide](development/viewers.md) |
| How does the separate imported detector run? | [Windows detector guide](CUSTOM_PIPELINE_WINDOWS.md) |
| What is archived, and why does it remain here? | [Archive index and per-file catalog](../archive/README.md) |

## Decisions and preserved evidence

Current native manual ledgers live in `configs/manual_decisions/`; acceptance requires a separate registry. Native acceptance registries use `configs/extra4_shank*_native_curated.v1.json`; proposals remain separate. The roadmap owns their status and links. Never infer acceptance from a commit, an automated label or a passed validation.

[Dated rounds](development/rounds/) and [review ledgers](reviews/) preserve original reasoning and historical decisions at their existing paths. The [W13 expansion procedure](development/extra4-expansion.md) is pinned historical procedure, not the native production roadmap. The pre-Windows Mac methods/setup pages are compatibility pointers to archived documents; immutable imported detector docs remain within `custom_pipeline/`.

## Reports and sharing

The accepted native independent-shank release is indexed by `configs/extra4_native_release.v1.registry.json`; see the [roadmap](development/roadmap.md) for its report and next joint-run checkpoint. Historical sharing reports below remain separate releases.

Historical float16-derived v1 had 41 accepted putative units, 89 held clusters and 56 withheld clusters. It is separate from native-int16 production.

| Historical artifact | Use |
| --- | --- |
| [W17 revised HTML](../results/extra4/w17-report-revision02/index.html) | Full decisions, reasons and waveform evidence for the historical release |
| [Corrected workbook](../results/extra4/w17-report-revision02/units.xlsx) | Consistent unit columns; supersedes the original release's presentation, not its scientific decisions |
| [Team ZIP](../outputs/extra4-team-sharing-v1.zip) | Summary PDF plus portable supporting tables/evidence; extract before opening |
| [Comprehensive PDF](../outputs/extra4-detailed-report-v1/extra4-comprehensive-report.pdf) | Standalone detailed report; separate from the team ZIP |
| [Collaborator survey ZIP](../outputs/extra4-pair-survey-v1.zip) | Historical held-pair assessments; no automatic transfer to native units |

The [archived documentation map](../archive/docs/pre-cleanup-2026-12-09/documentation-map.md) retains the detailed historical reference tables. Native report/acceptance links belong in the current roadmap. Reports/data are ignored local artifacts and need preservation separately from Git.

## Update loop

Follow the [documentation workflow](documentation-workflow.md): update the owning reference, write one dated round record, link it from the roadmap, and validate links/protected bytes. Historical statements remain correct at their recorded date. Check the [layout audit](../scripts/audit_project_layout.py) before reorganizing pinned files. Commit/push follows explicit authorization.
