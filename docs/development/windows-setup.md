# Windows setup and evidence recovery

The active root is `C:\Projects\invivo_extracellular_data_analysis`. Run commands from this folder. The [roadmap](roadmap.md) owns status; the [curation runner](../CURATION_RUNNER.md) owns production execution. Old bootstrap and pilot commands are in the [archived setup guide](../../archive/docs/pre-cleanup-2026-12-09/windows-setup.md).

## Local runtime

| Environment | Purpose and version evidence |
| --- | --- |
| `.python` | Local Python 3.12.10 runtime |
| `.venv` | Kilosort 4.1.7, Torch 2.11.0+cu128, FAISS 1.13.2; [lock](../../requirements-windows-lock.txt) and each run's environment/contract |
| `.venv-bombcell` | Bombcell 0.94; [reviewed parameter profile](../../configs/bombcell_native.v1.json), per-assessment environment lock and provenance |
| `.venv-conversion-v2` | Tested conversion package 2.0.0; [acceptance record](rounds/2026-12-08-01-conversion-v2-acceptance.md) |
| `.venv-gui` / `.venv-phy` | Qt6 Kilosort GUI / separate Qt5 Phy; [viewer guide](viewers.md) |
| `.venv-detector` | Separate imported Mac detector; [setup and lock](../CUSTOM_PIPELINE_WINDOWS.md#source-and-environment) |

Do not install root historical `requirements.txt` into the Windows sorter environment. Do not execute environments inside `worker_returns`. FAISS 1.13.2 resolves the documented Windows DLL failure while retaining Smart App Control; [repair record](rounds/2026-11-22-03-windows-dll-repair.md). A fresh environment recreation must honor matching package/CUDA versions and pass the signed-reader checks before sorting. Historical bootstrap helpers restore old packages and are archived operational tools, not current setup recipes.

Routine checks (no sorting):

```powershell
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe -m unittest discover -s tests -p test_native_signed_reader.py
.\.venv\Scripts\python.exe -m unittest discover -s tests -p test_curation_workflow.py
```

For execution/replay, use the [runner commands](../CURATION_RUNNER.md#commands). Separate shanks are supported; joint 2,048-channel execution remains J1 work. The GUI defaults are historical and bypass the guarded production path.

## Source recordings located on Windows

Read-only source directory: `C:\DATA\cnea_data\invivo\26-11-06\0192`. `extra_4.h5` is the original uint16 ADC recording; `extra_4_signals.h5` is the older float16-derived file. They are not interchangeable. Use the raw-derived native-int16 exports for new sorting, retaining both originals.

`data/conversion-v2-extra4-01/kilosort-int16/` contains native binaries, probes and `export.json`. Package shank1 corresponds to project shank0. Binary columns use ascending source-electrode IDs. The [conversion acceptance](../../configs/extra4_conversion_v2_acceptance.v1.json) owns source/export hashes. Calibration is supplied by the signed reader; ADC counts are not input-referred voltage. The [quality reference](../WINDOWS_QUALITY.md) explains polarity and masks.

## Storage and preservation

- `data/`, `results/`, `outputs/`, `viewing/`, environments, `get_started/` and `worker_returns/` are ignored by Git. Commit/push does not back them up.
- `worker_returns/worker-snapshot/` is the complete archived former worker, including its original history/environments/paths. It is not a second active checkout. Keep it unchanged.
- `worker_returns/extra4_shank0/pilot01/` preserves the pilot return, verified extraction and recovery evidence. `data/extra4_shank0_float32.bin` and `data/w14-extra4-inputs01/` are historical float16-derived inputs.
- `custom_pipeline/mac_2026_11_23/` is an immutable imported subset, verified by `UPSTREAM_FILES.json`. The complete detector package remains in `worker_returns/mac-current-pipeline-2026-11-23/received/`.
- Mutable viewer copies belong under `viewing/`; frozen sorter outputs/labels are never edited in place. Native run metadata and the current ledgers identify the relevant sort.
- Reproduction uses new result paths, explicit configs and original input identities. Verify a backup destination and copied hashes before calling it a backup.

The old sibling worker directory is not required. Frozen absolute paths describe earlier operations, not current dependencies. The [archive catalog](../../archive/README.md) explains why historical code and contracts retain their paths.

## Historical reproduction links

<a id="native-input-workflow-and-historical-commands"></a>
<a id="reproduce-targeted-round-1-evidence"></a>
<a id="reproduce-round-2-evidence"></a>
Pilot bootstrap, FAISS repair commands, Round 1/2 reproduction and original storage details remain in the [archived setup guide](../../archive/docs/pre-cleanup-2026-12-09/windows-setup.md). They are scoped to those results and cannot be substituted for native production instructions.
