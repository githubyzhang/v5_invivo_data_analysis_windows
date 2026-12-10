# Project-wide code and documentation cleanup

Date: 2026-12-09. User requested a full old-code/documentation audit and deletion or archival of obsolete material. This round changes navigation, archive classification and unused active-code imports; it does not alter scientific methods, adopted subsets, data or frozen results. The user subsequently authorized committing and pushing the cleanup.

## Scope and decisions

The baseline inventory contains **453 tracked files**, including **111 Markdown documents and 225 Python files**. All were inventoried; authored Markdown/imports/links were scanned across active references, all old rounds/reviews, root Mac code, imported detector code and handoffs. Original local transfer/worker Markdown was also read outside environments, caches and generated outputs. Third-party library documentation and generated recordings/reports were not treated as authored code to prune.

No exact byte-duplicate tracked source/document files were found. Most apparent duplication is distinct scientific history or similar round implementations. Deleting it would remove provenance rather than redundant copies. [The catalog](../../../archive/catalog.json) now assigns every baseline tracked file a role, including **319 archived-in-place files**, **46 immutable imported files**, retained tests/helpers and explicit active entrypoints/configurations. Two old N4/N5 preparations are marked historical preflights, not current launch configurations.

Ten old document bodies were physically archived: six pre-Windows Mac references and the former long Windows quality/setup/roadmap/documentation-map pages. [Relocations](../../../archive/relocations.json) preserve before/after hashes; changes within archived text are restricted to an archive notice and relocated relative Markdown links. Old Mac paths retain compatibility pointers and section anchors. Round records, frozen protocol/acceptance files, imported packages and scientific code provenance remain at their original paths and bytes.

## Ambiguities and duplication resolved

- Removed the stale claim that no native production launcher exists. The reusable runner is now the clear production entrypoint; GUI launchers remain historical pilot viewers.
- Removed blanket “subset acceptance pending” wording from the active quality guide. The roadmap distinguishes accepted shank0 from proposed shank1, without updating old records to pretend they described today's state.
- Replaced repeated round narratives in the roadmap with the current acceptance state and one N1-N6/J1-J4 schedule. Old W/HR/CP plans remain historical.
- Separated current polarity/quality rules from pilot/W7-W17 output schemas; old section links still resolve to archived contracts.
- Removed duplicated historical release/report tables from the root entrypoint. The documentation map owns sharing/report navigation; the roadmap owns current acceptance/status.
- Added the [code map](../../../scripts/README.md) and archive catalog. Historical modules used as helpers are identified explicitly. The obsolete `native_production.validate_contract` is documented as historical and excluded from new-sort guidance; current signed validation remains unchanged.
- Removed unused imports from current workflow modules, including the unnecessary `compare_sorting_runs` import. Superseded pinned scripts are archived in place instead of relocated in a way that would break imports/manifests.

## Validation and limits

The reusable [layout audit](../../../scripts/audit_project_layout.py) checks archive bytes, relocated-document hashes, protocol freeze and links while reading all authored code/docs. It distinguishes unavailable historical Mac/imported references from broken active links. [Audit output](../../../results/project-cleanup01/layout02/validation.json) records the final counts and findings. Targeted workflow and signed-reader tests verify that import cleanup does not change current execution. No expensive sorting or recording analysis is needed for this cleanup.

Existing local archives, source recordings, frozen outputs/labels/manifests and imported upstream bytes remain unchanged. Scientific acceptance is unchanged; N4 has not started. The remaining 17 unavailable historical/imported links describe omitted upstream context or Mac-generated outputs, not broken active Windows instructions. Git still does not preserve ignored data/results.

Final checks: the five main entry/reference guides shrank from 620 to 255 lines, with historical bodies preserved in the archive. The audit read 124 Markdown files, parsed 226 Python files and read 53 local transfer documents. It verified 367 cataloged archive/import/preflight file hashes and found no broken active links or Markdown section targets. All 17 workflow tests and four signed-reader tests passed. A [preservation check](../../../results/project-cleanup01/preservation-validation.json) confirms all 294 pre-existing configuration, review/round, handoff, imported, Mac-code/test and frozen-contract files in its protected set are unchanged. The new cleanup round is additional, not a rewrite of earlier records.
