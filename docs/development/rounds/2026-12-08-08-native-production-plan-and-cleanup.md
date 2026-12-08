# Native production plan and documentation cleanup

Date: 2026-12-08. State: user-agreed direction recorded; documentation cleanup completed. No new sort, runtime/configuration change or scientific subset adoption.

## Agreed direction

The user accepted individual-shank native-int16 sorting and full curation, followed by **one joint Kilosort run with all 2,048 recording channels and appropriate exclusions**. This means one combined-input run, not four independent concurrent jobs. The user explicitly confirmed **10,080 Hz** as the physical rate; use it for all new production sorting and derived time calculations. Historical runs and CP2 used 10,000 Hz in the sorter and remain unchanged. Shank0 therefore needs a fresh production run before final native curation.

The [single current roadmap](../roadmap.md#agreed-production-sequence) now owns N1 production setup; N2–N5 individual-shank sorting/curation; N6 the accepted individual-shank release; J1 joint preparation; J2 joint sorting/comparison; J3 joint curation; and J4 workflow comparison and primary-release selection. Large shank rounds may split into sorting/evidence and curation/decision increments.

The next task is N1. Standalone CP5 and the old-input HR3–HR7 schedule no longer lead the work. Their unresolved questions and historical reviewer assessments carry into native production curation. CP4 cluster IDs must be rematched to production populations rather than assumed stable. The plan does not accept new units, merge/split proposals, exposure policies or a preferred joint result. Every cluster needs a documented disposition; unresolved holds remain legitimate when missing evidence is explicit.

## Review findings and cleanup

| Finding | Resolution |
| --- | --- |
| Roadmap contained multiple future schedules, a long repeated round-history paragraph and a completed W15–W17 schedule alongside current work. | Replaced with one N/J sequence, compact current-state evidence table and links to preserved dated records. Retained old explicit anchors so historical links still resolve. |
| Active setup called the float32 pilot binary current, and did not distinguish converter environment/native inputs from the old reproduction commands. | Marked historical inputs/commands, added native export and `.venv-conversion-v2` navigation, clarified original raw `extra_4.h5` versus converted `extra_4_signals.h5`, and retained the old binary/hash unchanged. |
| Documentation map described W12/W17 acceptance and reports as current without the conversion qualification. | Scoped them to historical float16-derived v1 and added compact native acceptance/comparison references. |
| Root launchers could be mistaken for native production entry points. | Viewer guide now explicitly identifies their historical float32 targets. No launchers were changed or run. |
| New production clock and joint direction were not distinguished from implemented functionality. | Added a scope note to the quality reference and setup guide. Inspection confirms `run_sorting.py` currently supports four separate 512-channel shanks; J1 still needs combined-input support/validation. N1 must audit settings and downstream hard-coded time assumptions. |

Reviewed the project instructions, root/documentation entry points, setup/viewer/quality references, latest CP4 record, current run configuration, runner and GUI launcher, and versioned configuration references for preservation scope. This was a targeted documentation and implementation-boundary audit, not a claim of exhaustive scientific/code review. No source files, environments, original data, scientific results, frozen records, manifests or configurations were deleted or changed.

## Validation and handoff

Checked local links/anchors in all changed documentation and retained roadmap anchors referenced by historical rounds. Compared before/after hashes of existing versioned and untracked source/configuration/document files: only the six intended active Markdown documents changed, with this new dated record added. Pre-existing uncommitted CP4 files remain unchanged. `git diff --check` passes. Audit receipts are under `results/documentation-audit-2026-12-08/`; no expensive recording analysis or sorter run was repeated.

Documentation and prior CP4 work remain uncommitted. N1 will turn the agreed production settings into new validated configurations and fresh run destinations; this cleanup does not imply that those configurations or joint support already exist.
