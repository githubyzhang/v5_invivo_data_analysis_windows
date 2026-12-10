# Native shank0 subset and exposure-policy acceptance

2026-12-09. User explicitly accepted the nine-candidate subset and proposed exposure policy and authorized N3 shank1 sorting/curation under protocol v1.

[Accepted registry](../../../configs/extra4_shank0_native_curated.v1.json) records clusters **6,7,11,32,33,38,41,48,49** from `n2p-signed-scale-01`. They are accepted **putative** units, not confirmed neuron identities. All reconciliation exceptions and limitations remain applicable. The three exploratory subgroup candidates remain unadopted; other parent dispositions remain held or withheld.

The accepted analysis domain is half-open samples **[100,2999900)** at 10,080 Hz, excluding incomplete waveform context at both boundaries. Other quality flags remain annotations; no additional quality censoring is adopted. Applied to the nine-cluster subset this retains **18,121 events** from18,122, over **2,999,800 samples /297.599206349 seconds**. Both event selection and rate denominator use the same domain.

Derived artifacts: `results/extra4_shank0/protocol-v1-accepted01/accepted-events.npz` preserves original event indices, sample indices and cluster IDs; `units.csv` gives per-unit counts/exposure/rates; `acceptance.json` and `manifest.json` record provenance. Original assignments, labels, proposal ledgers and reports are unchanged. The accepted registry supersedes pending status in prior proposal artifacts, which remain historical evidence.

Checked all selected IDs against source arrays, exact retained count, boundary mask and exposure arithmetic. N3 proceeds separately with frozen protocol v1; shank0 acceptance does not automatically accept shank1 proposals.
