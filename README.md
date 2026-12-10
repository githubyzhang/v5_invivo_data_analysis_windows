# Independent Windows Kilosort4 analysis

This is the single Windows project root. The current direction is native-int16 extra_4 sorting and curation at **10,080 Hz**, independent shanks first, followed by one joint four-shank comparison. Finn is the Windows assistant; Monday is the separate Mac assistant.

Start with the [roadmap](docs/development/roadmap.md) for progress, accepted results, pending decisions and next rounds. The [documentation map](docs/README.md) identifies each reference's responsibility.

| Need | Reference |
| --- | --- |
| Three-stage Kilosort → Bombcell → manual strategy | [Workflow](docs/CURATION_WORKFLOW.md) |
| Approved manual rules | [Frozen protocol v1](docs/CURATION_PROTOCOL_V1.md) |
| Reusable execution and regression checks | [Runner](docs/CURATION_RUNNER.md), [code map](scripts/README.md) |
| Environments, source inputs and preservation | [Windows setup](docs/development/windows-setup.md) |
| Polarity, identity and quality annotations | [Quality reference](docs/WINDOWS_QUALITY.md) |
| GUI/Phy targets | [Viewer guide](docs/development/viewers.md); root launchers target the historical pilot |
| Separate imported Mac detector | [Windows detector guide](docs/CUSTOM_PIPELINE_WINDOWS.md) |
| Old code, documents and reports | [Archive index](archive/README.md), [historical sharing reports](docs/README.md#reports-and-sharing) |

Shanks are zero-based. Original sample indices and source-electrode IDs establish identity; cluster IDs are run-local. Automated `good` and accepted *putative unit* labels are not proof of individual neurons. Keep Kilosort output, automated Bombcell assessment and manual results distinct; never pool alternative sorts.

Original data, frozen outputs/labels, manifests and imported archives remain unchanged. Git tracks code, configuration and documentation; it does not back up ignored recordings, results, viewers or environments. `worker_returns/worker-snapshot/` is historical evidence, not another active checkout.

Superseded code retained at original paths is explicitly cataloged as archived in place when dependencies or provenance require it. Root `analysis/`, `legacy/` and `requirements.txt` are inherited Mac material, not the Windows installation or production entrypoint. Use active guides above rather than replaying old handoff instructions.
