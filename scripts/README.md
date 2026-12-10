# Code map

Use configuration-driven entrypoints for new work. The [archive catalog](../archive/catalog.json) gives every pre-cleanup tracked file an explicit role; historical round scripts are archived **in place**, not alternate production commands.

| Role | Entrypoint / owner |
| --- | --- |
| Native independent-shank workflow | `run_curation_workflow.py`; shared implementation in `curation_workflow/`; [commands](../docs/CURATION_RUNNER.md) |
| Full comparison with preserved baseline | `validate_curation_workflow.py` |
| Independent checks without a historical baseline | `validate_curation_evidence.py` (raw ADC/windows, quality counts, quarter correlations and pair timing) |
| Declared manual follow-up | `build_manual_followup.py --config ... --plan ... --output ...` (saved flag contact sheets and explicit diagnostic PC contrasts; never adopts a split) |
| Shared-exposure diagnostic | `review_shared_exposure.py --config ... --output ... --padding-samples ...`; independent checks with `validate_shared_exposure.py` (no adoption or event edits) |
| Accepted independent-shank release | `build_native_release.py --config ... --output ...`; independent full-event/mask checks with `validate_native_release.py --result ... --output ...` (requires explicit acceptances; no assignment edits) |
| Guarded signed-scale sorting | `run_native_signed.py`, `native_signed_reader.py`; normally invoked through the workflow |
| Separate imported detector | `run_custom_pipeline.py`, `annotate_kilosort_from_custom.py`, `validate_custom_pipeline.py`; [scope](../docs/CUSTOM_PIPELINE_WINDOWS.md) |
| Runtime check / historical GUI | `check_sorting_runtime.py`, `launch_kilosort.py`; the GUI uses pilot defaults, not guarded native production |
| Repository layout/archival audit | `audit_project_layout.py --output results/NEW-LAYOUT-AUDIT` |

## Shared helpers retained at old paths

The reusable workflow imports numerical/plotting helpers from `native_production.py`, `curation_review.py`, `review_pilot_round1.py`, `review_pilot_round2.py` and `run_sorting.py`. Sorting also uses `shank_input.py`, which reads the original mapping literals from `legacy/utility/shank.py`. These imports are intentional; a historical filename does not mean the entire file is unused. Their standalone historical runners/defaults are not the current native interface.

In particular, `native_production.validate_contract` retains the superseded positive-scale/`invert_sign=True` N1 contract for historical reproduction. **Do not call it for new sorts.** Current validation uses `curation_workflow.core.signed_contract` and the guarded `run_native_signed.py`; only calibration/time/waveform helpers are reused from `native_production.py`.

## Archived code and tests

Round-specific W/HR/CP/N2/N3 generators, validators and old detector research code remain at their original paths for manifests, report links, tests and import dependencies. Their status is `archived_in_place` in the catalog unless retained as a shared helper or operational tool. Do not copy another round script for later shanks: extend the reusable workflow and explicit ledger instead. Historical script reproduction requires its original inputs and a deliberate new-output adaptation; many scripts contain fixed completed destinations.

`analysis/` and most `legacy/` code belong to the earlier Mac detector. `custom_pipeline/mac_2026_11_23/` is the separately imported, immutable package. Never merge these import roots. Root tests include historical reproduction tests as well as active workflow tests; the focused production checks are documented in [Windows setup](../docs/development/windows-setup.md#local-runtime).

The cleanup removes unused imports from the active modules; historical source bytes and scientific algorithms remain unchanged. Archive status is not permission to delete a file that still participates in provenance or imports.
