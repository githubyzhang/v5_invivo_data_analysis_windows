# Stage 3 manual curation protocol v1

**Draft for review — 2026-12-09. Rule-guided manual curation; not yet approved or applied.** Scope: native-int16 extra_4. See the separate [three-stage workflow](CURATION_WORKFLOW.md).

## 1. Evidence packet

Start from a copy of the original Kilosort assignments. Preserve Kilosort and Bombcell labels separately. For every cluster, record event count, calibrated raw mean and spatial map, autocorrelogram, short intervals (<2 ms), four equal-duration quarter means/counts, amplitude/features over time, relevant competitors and quality flags.

Proposed reproducible visual sample: 20 evenly spaced eligible events (all if fewer), plus up to eight evenly spaced examples per flagged category. Save sample indices and all flagged counts. These are sampling choices, not biological thresholds. Record run/configuration, software and protocol versions; reuse valid existing evidence.

## 2. Gate table

**Existing screen** means already implemented, not validated biological truth. **TBD** means no numerical acceptance threshold has been established: record the measurement and a reasoned manual finding; do not invent a cutoff. Missing evidence is `unavailable`, never a pass.

| Gate | Concrete check / criterion | Pass action | Fail action | Uncertain / unavailable action |
| --- | --- | --- | --- | --- |
| **G0 Input validity** | Verified sample rate, signed calibration, source-channel mapping and event-to-run identity. | Review the cluster. | Stop affected review; correct the input/evidence defect. | Block affected decision until verified; do not label the cluster noise. |
| **G1 Waveform plausibility** | Review raw examples and the exact Bombcell morphology/amplitude failures. Numerical manual morphology/amplitude limits: **TBD**. Manual pass requires repeatable spike-like activity; fail requires demonstrated artifact/step/background explanation. | Record supporting waveform evidence. | Withhold if artifact explanation is established; otherwise investigate once. | Hold if waveform identity remains ambiguous. Automated NOISE/NON-SOMA alone is not failure here. |
| **G2 Kilosort refractory screen** | **Existing:** finite R < 0.2 **and** Q < 0.2. Equality or either value above its limit fails the screen. Record <2-ms interval count and examples. | Record support; continue other gates. | Investigate short-event attribution once; no routine acceptance while unexplained. | Missing/undefined R or Q → hold or explicit evidence-based exception. Zero short intervals alone is not a pass. |
| **G3 Bombcell refractory confidence** | **Existing:** installed `RPV_status`: +1 pass, -1 fail, 0 uncertain, nonfinite unavailable. Pinned test: 10% contamination criterion, 90% confidence, 1–10 ms search, 0.25 ms censor. | Record support; continue. | Investigate once; withhold the whole cluster if contamination concern remains supported. | Status 0 is not a failure. Acceptance requires a documented manual exception supported by other evidence. |
| **G4 Temporal stability** | Four quarter counts, waveform correlations on fixed common electrodes and amplitude/feature time courses. Minimum quarter count, correlation and allowable drift: **TBD**. | Manual support if central morphology remains consistent; explain background variation. | Investigate a concrete waveform/population change once. | Missing quarters/low counts are uncertainty, not artifact proof; hold or document an exception. |
| **G5 Isolation / duplication** | Compare plausible neighbors using source-aligned waveforms, spatial maps, common-channel features and CCGs. Neighbor-selection rule and numerical separation/coincidence limits: **TBD**. Save why each competitor was selected. | Record supported separation from the tested competitors. | Confirmed mixture/duplication blocks whole-cluster acceptance; consider a validated change. | Hold unresolved identity. Peak distance, correlation or a CCG feature alone cannot settle it. |
| **G6 Recording-quality exposure** | Count incomplete-context and quality-flagged events; inspect flagged examples. Any flag triggers review, not rejection. Acceptable affected fraction: **TBD**. | Record why flags do not explain the population, or apply a separately approved policy. | Withhold if activity is established to be artifact-dominated. | Hold if attribution is consequential and unresolved; never silently censor events. |
| **G7 Assignment changes, if proposed** | 100% source-event accounting, disjoint retained membership, explicit duplicate/removal rules, before/after evidence and recomputed applicable metrics. Numerical split-stability criterion: **TBD**. | Propose the validated change; assess each resulting population. | Do not adopt the change; preserve original assignments. | Keep exploratory groups unadopted; state missing validation. |

Bombcell settings and metric limitations are pinned in the [trial record](development/rounds/2026-12-08-11-n2-bombcell-trial.md). Its low-count metric skips and uncertain contamination values must not be interpreted as demonstrated noise or measured 100% contamination. Refractory-only subgroup checks are not full Bombcell classifications.

## 3. Combine gates into a decision

- **Propose accept:** G0 verified; required evidence reviewed; no unresolved material artifact, mixture or duplicate concern. Explain every failed screen, uncertainty or missing measurement being overridden, with supporting evidence. A TBD gate can have explicit manual support; it cannot be called a numerical pass.
- **Propose withhold:** evidence supports exclusion from the current single-unit subset; name the reason. This does not mean all events are non-neuronal.
- **Propose unresolved / hold:** evidence cannot support acceptance or a sufficiently established exclusion reason. Name the unresolved question.

No majority vote or automatic intersection of GOOD labels. An unexplained failed screen cannot be overridden merely to increase yield. G0 integrity defects and G7 event-accounting defects cannot be waived. User adoption of the final ledger is separate from protocol approval.

## 4. Stop and record

Allow **one focused follow-up per cluster or connected issue**, with a question declared first. Then decide or leave unresolved and stop. Completed investigations count; reopen only for new evidence, a method defect or an agreed new question.

Record identity/counts, original labels, gate findings, decision/reason, evidence links, exceptions, reviewer/date and versions. For edits, preserve exact event lineage and recompute metrics; do not inherit parent labels. Keep original files unchanged. Approve exposure policy separately: time exclusion removes matching events and rate-denominator duration; feature partitioning does not remove duration.

Completion means every cluster has a disposition and all adopted changes are validated. Unresolved is a valid endpoint.

## 5. Establish the remaining thresholds

The open items are G1 morphology/amplitude, G4 stability/support, G5 competitor selection/isolation, G6 exposure, and G7 split stability. Evaluate candidate rules on shank0 without targeting a desired unit count. Document supported cutoffs or retain an explicit manual gate where no defensible cutoff emerges. Freeze the reviewed rules before prospective shank1 application; later changes require a versioned rationale.

No new curation or threshold calibration is authorized by this draft. The [roadmap](development/roadmap.md) keeps protocol review as the next checkpoint.
