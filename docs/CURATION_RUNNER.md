# Reusable curation runner

This implements the [three-stage strategy](CURATION_WORKFLOW.md). The [frozen manual protocol](CURATION_PROTOCOL_V1.md) remains the scientific authority. Scope: unchanged-parent, independent 512-channel native-int16 extra_4 sorts at 10,080 Hz with signed input calibration. Joint sorting and derived split/merge populations require separate validated adapters.

## Inputs and outputs

| Record | Owns |
| --- | --- |
| `configs/workflows/extra4_shank*.json` | Selected run, sort configuration, source-keyed quality annotations, evidence/Bombcell references, manual ledger and optional regression baseline |
| `configs/bombcell_native.v1.json` | Complete Bombcell 0.94 parameter snapshot, including negative gain, physical-width settings and no assignment editing |
| `configs/manual_curation_thresholds.v1.json` | Approved numerical gate criteria; read directly by the gate evaluator, hash-checked against the protocol freeze |
| `configs/manual_decisions/extra4_shank*.v1.json` | Manual dispositions, reasons, exceptions, reviewer/date, evidence and explicit internal-structure observations |
| Separate acceptance registry | User-adopted subset and exposure policy; a manual proposal or Git commit cannot grant acceptance |

The ledger contains no copied numerical gates. Its event counts and run identity prevent accidental application to another sort. Every candidate with a non-passing/uncertain gate needs an explicit gate-specific resolution; G0 cannot be waived. G7 here applies only to unchanged parents. A new run without a ledger produces an **unreviewed ledger snapshot** in its output folder. Review it and save a versioned ledger before generating reviewed results.

Each invocation captures the manual ledger once; all stages consume that snapshot. Replay checks evidence cluster counts, source electrodes and positions against the selected run. New-sort execution first verifies that the sort configuration and workflow select the same output directory. Run Python without `-O`, because scientific validation retains assertion checks.

## Commands

Run from the project root using `.venv`. Each invocation requires a fresh output directory. Failures leave their incomplete directory for diagnosis; only `validation.json` with `state: passed` and a manifest indicates a completed workflow.

Replay existing evidence, recompute all numerical gates/pair scores, replay official Bombcell classifications and independently check raw-waveform amplitude/SNR:

```powershell
.\.venv\Scripts\python.exe scripts/run_curation_workflow.py --config configs/workflows/extra4_shank1.json --output results/extra4/my-replay01
```

Build a fresh automated assessment and review packet from an existing sort:

```powershell
.\.venv\Scripts\python.exe scripts/run_curation_workflow.py --config configs/workflows/extra4_shank1.json --output results/extra4/my-build01 --mode build
```

This runs Bombcell in `.venv-bombcell`, extracts calibrated raw means and quarter waveforms, creates unit/pair/spatial/common-PC plots, samples 20 time-spaced events plus flagged examples, calculates v1 gates, renders the separate manual ledger, validates and manifests the output. Historical question-specific investigations are linked through the ledger rather than silently repeated or treated as generic decisions.

For a **separately authorized new sort**, prepare its run/quality configuration and use `--mode build --sort`. This delegates to `run_native_signed.py`, retaining input/version/geometry pins and the actual-reader signed-scale guard. It refuses to replace an existing sort. No sorting is performed by replay or ordinary build. No unattended/background process is installed.

For a new run, omit `baseline_gates` and use a new manual-ledger path. For regression, preserve the supplied baseline references. Standalone deeper comparison:

```powershell
.\.venv\Scripts\python.exe scripts/validate_curation_workflow.py --config configs/workflows/extra4_shank1.json --result results/extra4/my-build01 --output results/extra4/my-regression01.json
```

The comparison checks all official numeric Bombcell metric fields, labels, raw waveform arrays and sampling, gate/pair/quarter tables, and verbatim manual decision migration. The shank0 reference explicitly records its early **uncentered** evidence correlations; both historical and current centered formulas are independently verified. Frozen-v1 gate results are compared directly and must match.

For a new shank without a prior baseline, independently replay raw samples, source ADC windows, quality counts, quarter correlations and all-pair coincidences:

```powershell
.\.venv\Scripts\python.exe scripts/validate_curation_evidence.py --config results/extra4_shank2/n4-review01/effective-config.json --workflow results/extra4_shank2/n4-review01 --source-h5 C:/DATA/cnea_data/invivo/26-11-06/0192/extra_4.h5 --output results/extra4/my-independent-check01.json
```

This validates the completed workflow manifest and matching effective configuration. Original-HDF5 checks sample one201-sample window on four selected electrodes per eligible cluster; they are not a second exhaustive conversion audit. The native input remains hash-pinned to the earlier export verification.

For a declared bounded question, `build_manual_followup.py` accepts the same workflow configuration plus a JSON plan containing `run_id` and explicit `pc1_contrasts` ranges. It renders every saved flag example and raw/spatial means for the declared PC ranges, saves original event indices, and validates/pins its inputs. Ranges can leave a middle region unexamined; they are diagnostic contrasts, not a validated partition or split. Other plan fields can document questions reviewed using existing evidence. Use a fresh results directory. An optional ledger `followup_path` links the packet and pins its manifest in the reviewed workflow.

The shared report now provides decision-count/ID summaries and an all-cluster evidence page linking raw samples, internal features, flags and selected pairs. Optional ledger `review_sections` contain authored interpretation and proposed policy; rendering does not adopt them.

For a declared shared-loss question, `review_shared_exposure.py --config ... --output ... --padding-samples 500` compares interior, core, shoulder, away and core-only-clear domains with matching event/duration counts and fixed-channel raw means. Padding is explicit and is not adopted merely by running the diagnostic. `validate_shared_exposure.py --config ... --report ... --output ...` independently reconstructs the mask by prefix-sum membership and checks counts, rates and saved raw means. Preserve fresh output paths.

Optional ledger `supporting_reports` entries (`title`, `path`) link standalone reports with `index.html`; their manifests are verified and pinned by the workflow. They carry diagnostic evidence, not implicit scientific acceptance.

## Accepted independent-shank release

After explicit subset **and** exposure-policy acceptance for all four shanks, `build_native_release.py --config configs/extra4_native_release.v1.json --output results/extra4/NEW-RELEASE` assembles derived events and a combined three-stage report. Its configuration selects one run, reviewed ledger and separate acceptance registry per shank. It does not change assignments or modify frozen proposal reports. The current output and manifest are pinned by `configs/extra4_native_release.v1.registry.json`.

Run `validate_native_release.py --result results/extra4/NEW-RELEASE --output results/extra4/NEW-VALIDATION.json` to independently reconstruct sample masks, replay all event lineage, compare original labels and manual reasons, and check report links. Use `.venv`, Python without `-O`, and fresh paths for both commands. Counts and durations follow the accepted half-open sample intervals; seconds use 10,080Hz. Each unit's rate uses its own shank exposure, never a pooled denominator.

The release provides uniform JSON tables and per-shank NPZ arrays with original event indices/samples/clusters. Holds remain valid dispositions and have no accepted-unit event export. The [N6 round](development/rounds/2026-12-09-12-n6-independent-shank-release.md) describes field semantics, validation and current limitations.

## What remains manual

The software prepares evidence and enforces record consistency; it does not decide neuron identity. Review waveform/feature structure, resolve ambiguities, write reasons and any gate exceptions, and obtain explicit subset/policy acceptance. Hold is a valid endpoint. Split/merge lineage and population-specific investigations remain separate tasks; the accepted-release builder supports unchanged parents only.

Use only fresh outputs; preserve historical scripts as round provenance. The reusable modules under `scripts/curation_workflow/` are the implementation to extend for later independent shanks. Package/protocol changes require revalidation. The polarity protection applies through this entrypoint and the guarded sorter, not arbitrary Kilosort GUI launches.

Validation and current readiness are recorded in the [consolidation round](development/rounds/2026-12-09-08-workflow-consolidation.md); the [roadmap](development/roadmap.md) owns next actions.
