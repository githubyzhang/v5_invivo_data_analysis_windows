# extra_4 two-sided plateau audit

Date: 2026-11-30. Diagnostic follow-up requested in the learning chat; scientific release v1 unchanged.

Scanned all four shanks (6.144 billion stored values), quantified exact-value runs and endpoint occupancy, and compared levels across channels. User clarified that conversion divided by a negative gain. Full methods, findings, tables and validation are in the [audit report](../../../results/extra4/rail-audit-2026-11-30/REPORT.md); [visual report](../../../results/extra4/rail-audit-2026-11-30/index.html).

The original flat-guard criterion already covered nonzero repeated values. Full audit reconciles its flat sample totals and zero fractions across all 2,048 channels. All four input binary hashes matched before and after; selected excerpts matched source HDF5. No sorting, curation or exclusion policy changed.

Reproduce with scripts/audit_extra4_rails.py NEW_OUTPUT_PATH; the reporting script is bound to this dated output and refuses to overwrite the round record. Additional raw ADC/conversion metadata would be needed to establish pre-conversion hardware clipping rails. W18 remains separate and pending.
