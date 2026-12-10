# Three-stage curation workflow

Date: 2026-12-09. **Agreed project strategy.** Scope: native-int16 extra_4, 10,080 Hz, initially independent shank sorts. This document defines the three result sets, their relationship, and the overall deliverable. The separate [Stage 3 manual curation protocol v1](CURATION_PROTOCOL_V1.md) defines the review method and was approved and frozen on 2026-12-09. Protocol approval and adoption of scientific results are separate decisions.

## 1. Objective and completion

Produce three traceable result sets: original Kilosort output, automated Bombcell assessment, and protocol-based manual curation. Compare their conclusions and account for every cluster and event. The objective is a reproducible assessment of putative single units for unit-level spike-train analysis, not discovery of a uniquely correct neuron count.

Biological ground truth exists but is not independently available for these recordings. Neither agreement between methods nor manual acceptance establishes ground truth. Metrics computed from the same spikes are complementary evidence, not independent biological replication.

Completion means the three result sets and their comparison are preserved with settings, provenance, complete dispositions and any event lineage. Manual decisions and analysis/exposure policy must be explicitly adopted before publishing them as accepted results. Unresolved clusters are an allowed final outcome; zero unresolved clusters and a target unit count are not completion criteria. The manual protocol specifies how Stage 3 reaches this endpoint.

## 2. Three result sets, one starting sort

| Stage | Starting point and output | Preservation and interpretation |
| --- | --- | --- |
| S1 — Kilosort | Validated input and sorter configuration → event times, cluster membership, templates, metrics and automatic labels | Freeze original arrays, settings, labels and manifest. This is uncurated sorting output, not raw recording data or known neuron identities. |
| S2 — Bombcell | A disposable copy/adapter of S1 → complete automated metrics and classifications under a pinned configuration | Preserve exactly what the configured tool returns, including failures/missing metrics. Do not overwrite labels with manual opinions. Record any representation/calibration adaptation and verify equivalence. |
| S3 — Manual protocol | A derived copy of S1 membership, with S1/S2 evidence available → documented dispositions and, only when justified, derived membership changes | Keep original Kilosort and Bombcell labels as separate fields. Record manual decisions, reasons, reviewer and event lineage. S3 need not agree with S2. |

S2 is an automated classification/quality-assessment result; it does not imply that spike assignments were improved. Classification changes and membership changes are separate operations. A new Bombcell parameter set produces a new S2 assessment, not a silent revision. Sensitivity runs remain diagnostic unless explicitly selected.

After a manual split/merge, a fresh automated assessment of the derived populations is an **S3 validation assessment**, not a replacement of original S2. Do not transfer parent labels or quality metrics to children. If an adapter cannot supply scientifically valid subgroup templates/features, record that assessment as unavailable; do not fabricate inputs or call refractory-only checks a full Bombcell run.

No pooling of alternative sorts. Identify a unit by recording, run, shank and cluster/derived ID. Source-electrode IDs, not binary columns, establish cross-format correspondence. Never add a parent and its children to the same unit count.

## 3. Comparison and release records

The stage comparison must show original cluster/label totals, cross-tabulations before assignment changes, all manual changes with reasons, and a parent-to-derived mapping after changes. Report both cluster and event accounting, accepted/unresolved/withheld totals, exposure rules, and disagreement/exception counts. Do not use raw agreement as measured accuracy or compare parent and child counts as if identities were unchanged.

Freeze the approved protocol, S1/S2/S3 metadata and final ledger. Later revisions get new versions and a stated retrospective/prospective scope. Never overwrite old outputs, manifests or decisions. Git tracks methods and ledgers; generated results require their own preservation.

## 4. Responsibilities and sequence

Finn prepares evidence and recommendations, recording AI assistance explicitly. The user approves the manual protocol and separately adopts scientific decisions and the exposure policy. Committing files does not imply scientific acceptance.

Apply the approved Stage 3 protocol to existing shank0 work retrospectively, preserving its original proposals, then apply the method prospectively to shank1. Existing exploratory groups are not automatically adopted. The [roadmap](development/roadmap.md) owns the current schedule; the [manual protocol](CURATION_PROTOCOL_V1.md) owns detailed review rules, metric interpretation, escalation limits and stopping criteria.

Each later shank and the joint-run comparison retain these three distinguishable stages. A different sorting run or Bombcell configuration is a separately identified result, not a silent replacement. The [Windows quality reference](WINDOWS_QUALITY.md) retains implementation contracts and earlier round-scoped methods.

Implementation: the [reusable runner](CURATION_RUNNER.md) owns execution commands, separate decision-ledger inputs and regression checks. It implements this strategy without replacing the frozen manual protocol or granting scientific acceptance.
