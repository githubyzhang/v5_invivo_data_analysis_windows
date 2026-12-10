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

## What remains manual

The software prepares evidence and enforces record consistency; it does not decide neuron identity. Review waveform/feature structure, resolve ambiguities, write reasons and any gate exceptions, and obtain explicit subset/policy acceptance. Hold is a valid endpoint. Split/merge lineage, population-specific investigations, and accepted-event exports remain separate tasks; this runner does not fabricate them.

Use only fresh outputs; preserve historical scripts as round provenance. The reusable modules under `scripts/curation_workflow/` are the implementation to extend for later independent shanks. Package/protocol changes require revalidation. The polarity protection applies through this entrypoint and the guarded sorter, not arbitrary Kilosort GUI launches.

Validation and current readiness are recorded in the [consolidation round](development/rounds/2026-12-09-08-workflow-consolidation.md); the [roadmap](development/roadmap.md) owns next actions.
