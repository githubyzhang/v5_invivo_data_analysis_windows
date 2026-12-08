# CNEA conversion 2.0.0 — Windows first-user feedback

Date: 2026-12-08. Local feedback draft for Monday/maintainers; not posted externally. Private recording contents and absolute recording paths are intentionally omitted here.

## Environment and install

Windows, Python 3.12.10, published distribution `cnea-v5-data-conversion==2.0.0`, NumPy 2.5.5 and h5py 3.16.0. Fresh environment; `pip check` passed. The installed implementation identifies itself as converter 3.0.0 / checkpoint schema 3, distinct from distribution 2.0.0 as explained in the guide.

```powershell
python -m venv .venv-conversion-v2
.venv-conversion-v2\Scripts\python.exe -m pip install cnea-v5-data-conversion==2.0.0
```

Initial installation inside the agent network sandbox failed DNS resolution and ended with pip's misleading generic “No matching distribution found.” The identical installation with network permission succeeded. This is an environment limitation, not a package defect.

## Confirmed issue: stale publication statement in the wheel's guide

**Severity:** documentation / low. **Reproduction:** install 2.0.0 from PyPI and read `cnea_v5_data_conversion/README.md` in site-packages. It says distribution 2.0.0 is prepared locally and not published to PyPI, and leads with `pip install .`. **Expected:** the installed guide acknowledges the published distribution and shows its pinned PyPI command. **Observed:** the released wheel retains pre-publication wording. No data corruption follows. Update the guide in the next release; distinguish distribution and implementation versions as the guide already does.

## Important integration differences (documented behavior, not defects)

- Default voltage reference is ADC volts; our input-referred extracellular use must explicitly set `input_referred=True, gain=-400`.
- Default ADC range is 3.3 V; this recording requires explicit `adc_range_v=1.0`. Offset 0 reproduces the prior conversion formula; that agreement does not establish an independently calibrated hardware offset.
- Public shanks are numbered 1–4; our project uses 0–3.
- Exported binary columns use ascending source IDs rather than our former spatial ordering. All 2,048 coordinates agree after accounting for per-shank global x origins, including routing reversals. Existing exclusion column numbers must be translated by source ID.
- Int16 exports preserve positive ADC counts. They do not apply negative-gain voltage polarity, centering or filtering. Existing float32-voltage sorter scale/polarity settings must not be copied blindly. Gain/range metadata in `export.json` is not automatically consumed by Kilosort.
- Physical sampling rate here is 10,080 Hz; the old analysis also used a 10,000-Hz nominal axis. Conversion changes metadata only, with no resampling. A future matched sorting comparison must explicitly control this distinction.
- HDF5 source chunks are (4096,1000). Full voltage conversion used channel blocks of 2048 and sample blocks of 1000 with LZF. Small default channel blocks can repeatedly touch large source chunks; a chunk-aware recommendation or warning would improve first-use ergonomics. Default-block full-file performance was not benchmarked.

## Acceptance checks

27 synthetic checks passed: all 4,096 code levels in float32/float64; ADC versus input-referred voltage; zero and nonzero offsets; negative gain; completion/resume; cooperative interruption; calibration-mismatch rejection; committed-output corruption rejection; invalid structure/range/dtype rejection; source-overwrite protection; unchanged source hash; four Kilosort export modes; exact binary order; and uncommitted-tail recovery. Structural verification correctly does not scan ADC values; conversion/export rejects an out-of-range code.

Kilosort 4.1.7's installed CPU reader and probe loader passed seven synthetic binary/probe pairs, then all four full-recording shank exports. The lightweight converter environment was kept separate from Kilosort/PyTorch. These are reader tests, not a sorting-quality or GPU test.

The actual conversion uses:

```python
convert_adc(
    "extra_4.h5", "fresh/extra_4_input_volts_float32.h5",
    dataset="signals", layout="channels-samples", fs=10080,
    adc_bits=12, adc_range_v=1.0, offset=0.0,
    input_referred=True, gain=-400.0, output_dtype="float32",
    channel_start=0, channel_stop=2048,
    block_channels=2048, block_samples=1000, compression="lzf",
)
export_kilosort(
    "extra_4.h5", "fresh/kilosort-int16", array="in-vivo",
    split_shanks=True, fs=10080, adc_range_v=1.0,
    gain=-400.0, offset=0.0, block_samples=1000,
)
```

Full voltage conversion took 180.6 s and four-shank export 38.9 s on this machine, with internal readback enabled. These are single local timings, not general throughput guarantees. The package's numerical behavior passed the tested cases; no functional conversion defect was identified in that scope. See the [local full-recording comparison](../../results/extra4/conversion-v2-audit01/index.html) for independent validation and measured old/new differences.
