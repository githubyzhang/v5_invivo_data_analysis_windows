# Stage 3 manual curation protocol v1

**Draft for review — 2026-12-09. Rule-guided manual curation; not yet approved or applied.** Scope: native-int16 extra_4. See the separate [three-stage workflow](CURATION_WORKFLOW.md).

## 1. Evidence packet

Start from a copy of the original Kilosort assignments. Preserve Kilosort and Bombcell labels separately. For every cluster, record event count, calibrated raw mean and spatial map, autocorrelogram, short intervals (<2 ms), four equal-duration quarter means/counts, amplitude/features over time, relevant competitors and quality flags.

Proposed reproducible visual sample: 20 evenly spaced eligible events (all if fewer), plus up to eight evenly spaced examples per flagged category. Save sample indices and all flagged counts. These are sampling choices, not biological thresholds. Record run/configuration, software and protocol versions; reuse valid existing evidence.

## 2. Gate table

**Existing screen** means already implemented, not validated biological truth. **Proposed** values below were evaluated retrospectively on shank0 and await approval; they guide review, not automatic biological classification. Missing evidence is `unavailable`, never a pass. [Calibration report](../results/extra4_shank0/gate-calibration02/index.html) gives definitions, sensitivity and limitations; [parameter file](../configs/extra4_shank0_gate_thresholds.proposed.json) pins exact values.

| Gate | Concrete check / criterion | Pass action | Fail action | Uncertain / unavailable action |
| --- | --- | --- | --- | --- |
| **G0 Input validity** | Verified sample rate, signed calibration, source-channel mapping and event-to-run identity. | Review the cluster. | Stop affected review; correct the input/evidence defect. | Block affected decision until verified; do not label the cluster noise. |
| **G1 Waveform plausibility** | **Proposed:** reuse Bombcell amplitude ≥40 uV, duration 100–1150 us, ≤2 peaks, ≤1 trough, baseline fraction ≤0.3 and second-peak/trough ≤0.8. Within one sample (99.206 us) outside a width bound → uncertain. Main-peak/trough >0.8 → morphology review. Also inspect raw examples; these screens do not establish artifact identity. | Record numerical and raw waveform support. | Withhold if artifact explanation is established; otherwise investigate once. | Hold if waveform identity remains ambiguous. Automated NOISE/NON-SOMA alone is not failure here. |
| **G2 Kilosort refractory screen** | **Existing:** finite R < 0.2 **and** Q < 0.2. Equality or either value above its limit fails the screen. Record <2-ms interval count and examples. | Record support; continue other gates. | Investigate short-event attribution once; no routine acceptance while unexplained. | Missing/undefined R or Q → hold or explicit evidence-based exception. Zero short intervals alone is not a pass. |
| **G3 Bombcell refractory confidence** | **Existing:** installed `RPV_status`: +1 pass, -1 fail, 0 uncertain, nonfinite unavailable. Pinned test: 10% contamination criterion, 90% confidence, 1–10 ms search, 0.25 ms censor. | Record support; continue. | Investigate once; withhold the whole cluster if contamination concern remains supported. | Status 0 is not a failure. Acceptance requires a documented manual exception supported by other evidence. |
| **G4 Temporal stability** | **Proposed routine support:** ≥20 events in each of four quarters; minimum centered waveform correlation ≥0.90; max/min anchor PTP ≤2; maximum local centroid separation ≤30 um. Use fixed eight electrodes and the [-20,+40]-sample window, per-channel temporal centering for correlation, squared PTP centroid weights. This is local footprint stability, not a global drift estimate. | Record support; still inspect central morphology and background variation. | With sufficient quarter counts, any breached numerical limit triggers one review, not automatic rejection. | Any quarter below20 events or missing measurement → uncertain; hold or document an evidence-based exception. |
| **G5 Isolation / duplication** | **Proposed:** top3 raw-shape neighbors within150um; add centered raw r≥0.80 pairs and any pair with ≥3 unique coincident events on each side AND ≥5% participation in either cluster within±2 samples. With ≥3 common PC channels and ≥50 events each, balanced silhouette≥0.25 supports separation, <0.10 triggers review; between these is uncertain. No hard independence/merge cutoff. | Record numerical support plus manual separation evidence. Do not require all neighbor scores to pass automatically. | Confirmed mixture/duplication blocks whole-cluster acceptance; consider a validated change. | Hold unresolved identity. Peak distance, correlation or a CCG feature alone cannot settle it. |
| **G6 Recording-quality exposure** | **Proposed:** inspect every flag category; prioritize peak-guard fraction≥1% OR ≥5 peak-guard events, and any incomplete-context/shared-core event. Keep neighborhood flags visible. No safe or artifact-dominated fraction is established; these are workload triggers, not exclusion limits. | Record why flags do not explain the population, or apply a separately approved policy. | Withhold if activity is established to be artifact-dominated. | Hold if attribution is consequential and unresolved; never silently censor events. |
| **G7 Assignment changes, if proposed** | 100% source-event accounting, disjoint retained membership, explicit duplicate/removal rules and recomputed metrics. **Proposed split stability:** minimum refit ARI≥0.95 and ≤1% of assignments with posterior<0.90 across the documented two-component sensitivity checks. This does not establish two neurons; raw evidence, model-order sensitivity and isolation still apply. | Propose the validated change; assess each resulting population. | Do not adopt the change; preserve original assignments. | Keep exploratory groups unadopted; state missing validation. |

Bombcell settings and metric limitations are pinned in the [trial record](development/rounds/2026-12-08-11-n2-bombcell-trial.md). Its low-count metric skips and uncertain contamination values must not be interpreted as demonstrated noise or measured 100% contamination. Refractory-only subgroup checks are not full Bombcell classifications.

## 3. Combine gates into a decision

- **Propose accept:** G0 verified; required evidence reviewed; no unresolved material artifact, mixture or duplicate concern. Explain every failed screen, uncertainty or missing measurement being overridden, with supporting evidence. Numerical review triggers can be resolved by explicit manual evidence; record the original numerical outcome and the explanation separately.
- **Propose withhold:** evidence supports exclusion from the current single-unit subset; name the reason. This does not mean all events are non-neuronal.
- **Propose unresolved / hold:** evidence cannot support acceptance or a sufficiently established exclusion reason. Name the unresolved question.

No majority vote or automatic intersection of GOOD labels. An unexplained failed screen cannot be overridden merely to increase yield. G0 integrity defects and G7 event-accounting defects cannot be waived. User adoption of the final ledger is separate from protocol approval.

## 4. Stop and record

Allow **one focused follow-up per cluster or connected issue**, with a question declared first. Then decide or leave unresolved and stop. Completed investigations count; reopen only for new evidence, a method defect or an agreed new question.

Record identity/counts, original labels, gate findings, decision/reason, evidence links, exceptions, reviewer/date and versions. For edits, preserve exact event lineage and recompute metrics; do not inherit parent labels. Keep original files unchanged. Approve exposure policy separately: time exclusion removes matching events and rate-denominator duration; feature partitioning does not remove duration.

Completion means every cluster has a disposition and all adopted changes are validated. Unresolved is a valid endpoint.

## 5. Review and freeze

All previously TBD areas now have proposed numerical screens or escalation rules. Biological waveform identity, independence and artifact causation still require explicit manual judgment; shank0 cannot establish universal cutoffs for them. In particular, amplitude40uV, amplitude-ratio2 and centroid30um limits were not challenged by eligible shank0 examples, so they remain provisional safeguards.

Review the calibration report before approval. It flags C33/C38 for stability, C41 for borderline width, and C1/C7 for coincidence without changing their prior proposals. No threshold was chosen to make every previous candidate pass. After agreement, freeze the rules for prospective shank1 and version later changes. The [roadmap](development/roadmap.md) keeps threshold/protocol review as the next checkpoint; this retrospective evaluation does not adopt units or authorize shank1 sorting.
