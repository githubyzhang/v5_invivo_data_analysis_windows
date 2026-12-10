# Project archive

This is the archive index, not another roadmap. Use the [current roadmap](../docs/development/roadmap.md) and [code map](../scripts/README.md) for new work.

## Relocated documents

- `docs/mac-pre-windows/`: six superseded Mac methods, decisions, outputs, progress, viewer and setup documents. Old paths contain short compatibility pointers so historical links still resolve.
- `docs/pre-cleanup-2026-12-09/`: the former long quality guide, setup guide, roadmap and documentation map. Their historical material is preserved while the active guides have one responsibility each.
- [Relocation record](relocations.json): original/archive paths and hashes. Archived prose is unchanged except for a dated archive notice and relative Markdown link relocation. Missing Mac-generated outputs are historical references, not missing Windows deliverables.

## Archived in place

The [per-file catalog](catalog.json) classifies all 453 files tracked before cleanup, including all old code and documents. It records reasons and preservation hashes for archived records. New cleanup infrastructure is listed in [the round record](../docs/development/rounds/2026-12-09-09-project-cleanup.md).

| Material | Policy |
| --- | --- |
| Dated rounds, review ledgers and old result/configuration records | Historical evidence at original paths; their pending/next statements apply at the recorded date |
| Superseded round scripts and old Mac research | Archived in place because scientific provenance, tests or imports still refer to their paths; not production entrypoints |
| Shared helpers with historical names | Retained dependencies; see code map rather than assuming the whole module is obsolete |
| Imported detector source/docs/tests and handoffs | Immutable upstream/provenance archives; Windows adaptations remain outside them |
| Frozen protocol and acceptance registries | Authoritative records, not obsolete merely because dated |
| `get_started/`, `worker_returns/` | Existing ignored transfer/worker archives; reviewed for scope, left unchanged, never active environments |

No byte-identical duplicate tracked source/document files were found. Unique scientific records were archived rather than deleted. Generated recordings/results, package environments, caches and frozen archives were not pruned. Third-party environment documentation is outside the authored-project cleanup scope.

## Verification

`scripts/audit_project_layout.py` checks archived-in-place bytes, relocated document hashes, active Markdown links and the protocol freeze. It reports missing historical/imported links separately, without rewriting upstream archives to hide them. Its read-only inventory reads all authored tracked code/docs and original-transfer Markdown outside environments/caches. Run with a fresh output directory; see the cleanup round for the actual validation result.
