"""Scientific comparison figures and local feedback from completed acceptance."""
from pathlib import Path
import json,csv,html,hashlib
import numpy as np,h5py
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'results/extra4/conversion-v2-audit01'
RAW=Path('C:/DATA/cnea_data/invivo/26-11-06/0192/extra_4.h5');OLD=RAW.with_name('extra_4_signals.h5')
def flat_mask(x,minimum=10):
    result=np.zeros(x.shape,bool)
    for c,trace in enumerate(x):
        edges=np.r_[0,np.flatnonzero(np.diff(trace)!=0)+1,len(trace)]
        for a,b in zip(edges[:-1],edges[1:]):
            if b-a>=minimum:result[c,a:b]=True
    return result
def main():
    assert (OUT/'complete.json').exists() and not (OUT/'index.html').exists()
    summary=json.loads((OUT/'comparison-summary.json').read_text());levels=np.load(OUT/'adc-levels.npz')
    fig,ax=plt.subplots(1,3,figsize=(15,4),layout='constrained')
    q=(levels['codes']>=3200)&(levels['codes']<3230)
    ax[0].plot(levels['codes'][q],levels['exact'][q]*1e6,'o-',label='ADC calibration / float64',ms=3)
    ax[0].plot(levels['codes'][q],levels['float16'][q]*1e6,'s--',label='Old float16',ms=4)
    ax[0].set(xlabel='ADC code',ylabel='Input-referred voltage (µV)',title='Nearby codes can merge in float16');ax[0].legend(fontsize=8)
    ax[1].plot(levels['codes'],(levels['float16']-levels['exact'])*1e6,lw=.5,label='float16')
    ax[1].plot(levels['codes'],(levels['float32']-levels['exact'])*1e6,lw=.7,label='float32')
    ax[1].set(xlabel='ADC code',ylabel='Storage error (µV)',title='1 V / 4096 / signed gain −400');ax[1].legend()
    ax[2].bar(levels['codes'],levels['observed_histogram'],width=1);ax[2].set(xlabel='Raw ADC code',ylabel='Observed count (log)',yscale='log',title='All 6.144 billion active-channel values')
    fig.savefig(OUT/'precision.png',dpi=150);plt.close(fig)
    # Compare exact same source channels and sample windows, without a sorter.
    selected=[0,353,872,1921,2045];t=100000;length=250
    with h5py.File(RAW,'r') as f,h5py.File(OLD,'r') as g:
        x=f['signals'][:2048,t:t+length];y=g['signals'][:,t:t+length].astype('f8');v=x.astype('f8')/4096/-400
        fig,axs=plt.subplots(len(selected),2,figsize=(14,12),layout='constrained');time=np.arange(length)/10080*1000
        for row,ch in enumerate(selected):
            axs[row,0].plot(time,v[ch]*1e6,label='Raw calibrated (new)',lw=1);axs[row,0].plot(time,y[ch]*1e6,label='Old float16',lw=.8,alpha=.8)
            axs[row,0].set(title=f'Source channel {ch}',ylabel='Input µV');axs[row,0].legend(fontsize=8)
            axs[row,1].plot(time,(y[ch]-v[ch])*1e6,lw=.9);axs[row,1].set(title='Old minus raw-calibrated',ylabel='Error µV')
        for a in axs[-1]:a.set_xlabel('Physical milliseconds from sample 100000')
        fig.suptitle('Matched samples; no baseline subtraction, filtering or resampling')
        fig.savefig(OUT/'matched-traces.png',dpi=130);plt.close(fig)
        # Examine the longest previously defined shared-loss core, not a new mask.
        spans=(994383,1011521);maps=list(csv.DictReader((OUT/'channel-order-crosswalk.csv').open()));ids=[int(r['source_channel']) for r in maps if r['shank_zero_based']=='3']
        a,b=spans;raw=f['signals'][:2048,a:b][ids];old=g['signals'][:,a:b][ids]
    rawflat=flat_mask(raw);oldflat=flat_mask(old)
    diag=dict(interval_start=a,interval_stop_exclusive=b,shank_zero_based=3,source_channels=len(ids),minimum_equal_run_samples=10,interval_is_historical_not_new_policy=True,old_flat_channel_sample_fraction=float(oldflat.mean()),raw_flat_channel_sample_fraction=float(rawflat.mean()),float16_only_flat_fraction=float((oldflat&~rawflat).mean()),raw_zero_channel_sample_fraction=float((raw==0).mean()),raw_at4095_channel_sample_fraction=float((raw==4095).mean()))
    (OUT/'historical-shared-core-check.json').write_text(json.dumps(diag,indent=2))
    fig,ax=plt.subplots(figsize=(11,3),layout='constrained');time=np.arange(b-a)/10080
    ax.plot(time,oldflat.sum(0),label='Old float16 flat channels');ax.plot(time,rawflat.sum(0),label='Raw integer-code flat channels',alpha=.8);ax.set(xlabel='Physical seconds from interval start',ylabel='Channels with ≥10 equal samples',title='Historical shank3 shared-loss core: raw versus converted');ax.legend();fig.savefig(OUT/'shared-core.png',dpi=150);plt.close(fig)
    times=json.loads((OUT/'conversion-timing.json').read_text());mapping=json.loads((OUT/'mapping-checks.json').read_text())
    rows=[('Values independently compared',f"{summary['values_compared']:,}"),('Input-referred ADC LSB',f"{summary['input_adc_lsb_uv']:.9f} µV"),('Distinct stored levels across all 4096 possible codes',f"float16: {summary['all_4096_codes_float16_unique_levels']}; float32: {summary['all_4096_codes_float32_unique_levels']}"),('Old full-recording RMS / max absolute error',f"{summary['old_rms_error_uv']:.6f} / {summary['old_max_abs_error_uv']:.6f} µV"),('New float32 max absolute error',f"{summary['float32_max_abs_error_uv']:.9f} µV"),('Old values differing from exact float16 cast of calibration',str(summary['old_exact_float16_formula_mismatches'])),('Raw-changing adjacent sample pairs hidden by float16',f"{summary['raw_changes_hidden_by_float16']:,} / {summary['raw_changing_adjacent_pairs']:,} ({100*summary['fraction_raw_changes_hidden']:.4f}%)"),('Voltage conversion / four-shank export time',f"{times['voltage_seconds']:.1f} / {times['int16_export_seconds']:.1f} s")]
    table=''.join('<tr><th>'+html.escape(k)+'</th><td>'+html.escape(v)+'</td></tr>' for k,v in rows)
    cross=''.join(f"<tr><td>{r['shank_zero_based']}</td><td>{r['source_channel']}</td><td>{r['old_binary_channel']}</td><td>{r['new_binary_channel']}</td></tr>" for r in mapping['exclusion_crosswalk'])
    body=f'''<!doctype html><meta charset="utf-8"><title>extra_4 conversion acceptance</title><style>body{{font:17px system-ui;max-width:1150px;margin:35px auto;padding:20px;color:#193b46;line-height:1.55}}table{{border-collapse:collapse;width:100%}}td,th{{text-align:left;padding:10px;border:1px solid #c9dcd8}}img{{max-width:100%}}.note{{background:#e7f3ef;padding:18px;border-left:5px solid #24827f}}a{{color:#006f80}}</style><h1>extra_4: converter 2.0.0 Windows acceptance</h1><p>8 December 2026 · Diagnostic acceptance; no new sorting or scientific adoption.</p><p class="note">Float16 precision loss is quantified directly against raw ADC codes. New float32 voltage and four int16 shank exports reproduce the expected values exactly in independent full-recording checks. Existing unit counts and curation evidence require re-evaluation on corrected inputs; this audit does not measure the effect on Kilosort’s unit recovery.</p><h2>Calibration and scope</h2><p>Raw signals: uint16, 4096 × 3,000,000. Active in-vivo source channels 0–2047. Explicit calibration: 12 bits, 1 V range, zero ADC offset, signed gain −400, input-referred float32. Physical sample rate 10,080 Hz is metadata only; samples are not resampled. Arithmetic reference is (float64(code)/4096)/−400. Zero offset matched the old file in the comparison; this does not establish hardware offset calibration. No baseline subtraction, filters, masks or waveform preprocessing were applied.</p><h2>Full-recording comparison</h2><table>{table}</table><img src="precision.png"><p>RMS is over all active-channel samples, including flat intervals; it is not a spike-amplitude or unit-recovery metric. The lost-change statistic measures adjacent raw sample changes that became equal float16 values, not missing spikes. All-code level counts describe the possible transfer function; actual raw-code occupancy is shown separately.</p><img src="matched-traces.png"><h2>Historical shared-loss example</h2><p>The longest previously defined shank3 core, samples {a}–{b} exclusive, was inspected against raw codes. Flatness here means a run of at least ten equal samples within this interval. Old flat occupancy: {100*diag['old_flat_channel_sample_fraction']:.3f}%; raw: {100*diag['raw_flat_channel_sample_fraction']:.3f}%; old-only: {100*diag['float16_only_flat_fraction']:.3f}%. Raw zero-code occupancy: {100*diag['raw_zero_channel_sample_fraction']:.3f}%. This is one targeted historical interval, not a recomputation of every quality guard or proof of a particular hardware cause.</p><img src="shared-core.png"><h2>Mapping and integration</h2><p>All 2048 electrode positions agree with the existing mapping after subtracting each shank’s global x origin. Package shanks are 1–4; project shanks are 0–3. New binary columns are ascending source IDs, unlike the old spatial ordering. Int16 contains unchanged positive ADC counts: negative-gain voltage polarity is not applied. Do not copy old channel exclusions or float32 scale settings into a new sort without translation. Exclusion crosswalk below is identity bookkeeping, not adoption of these exclusions for new data.</p><table><tr><th>Project shank</th><th>Source channel</th><th>Old binary column</th><th>New binary column</th></tr>{cross}</table><h2>Package feedback</h2><p>Installation succeeded in a fresh Python 3.12.10 environment on Windows; NumPy 2.5.5 / h5py 3.16.0. Initial sandbox DNS failure was an environment restriction, not a package defect. 27 synthetic checks passed, including all ADC levels, calibration modes, interruption/resume, and rejection of corrupted outputs. A separate Kilosort CPU reader/probe check is recorded below; no sorting test is claimed.</p><p><strong>Confirmed documentation issue:</strong> the README inside the published wheel says distribution 2.0.0 is locally prepared and unpublished. The installed wheel itself is published and installable. Other important integration notes: defaults are 3.3 V and ADC-referred voltage, source-order binary mapping, one-based public shanks, unchanged count polarity, and chunk-sensitive performance. No numerical conversion defect was found within the tested scope.</p><p>For this source’s (4096,1000) HDF5 chunks, the full conversion used block_channels=2048 and block_samples=1000 with LZF to avoid repeatedly reading the same source chunk for small channel blocks. Timings are one local run, not a benchmark guarantee. Default settings were exercised on synthetic inputs, not benchmarked on the full file.</p><h2>Evidence</h2><p><a href="comparison-summary.json">Full comparison</a> · <a href="per-channel-comparison.csv">Per-channel errors</a> · <a href="synthetic-checks.json">27 synthetic checks</a> · <a href="mapping-checks.json">Geometry and exclusions</a> · <a href="channel-order-crosswalk.csv">All-channel crosswalk</a> · <a href="kilosort-reader-full.json">Kilosort CPU reader</a> · <a href="settings.json">Exact settings</a> · <a href="sources-before.json">Source hashes before</a> · <a href="sources-after.json">Source hashes after</a> · <a href="output-hashes.json">Output hashes</a></p><p>Next: re-audit channel quality on corrected inputs, agree on a controlled sorting contract (dtype, scale/polarity, sample rate and channel order), then rerun and re-curate. Preserve the previous release and survey as historical evidence; do not transfer old cluster IDs or assume every previous candidate is invalid.</p>'''
    (OUT/'index.html').write_text(body,encoding='utf-8')
    def digest(p):
        with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
    evidence={p.relative_to(ROOT).as_posix():digest(p) for p in sorted(OUT.iterdir()) if p.is_file()}
    (OUT/'report-manifest.json').write_text(json.dumps(dict(scope='Top-level audit/report files; synthetic fixtures excluded; converted data covered by output-hashes.json',sha256=evidence),indent=2))
    code=['scripts/audit_conversion_v2.py','scripts/check_conversion_kilosort_reader.py','scripts/report_conversion_v2.py']
    provenance=dict(schema_version=1,date='2026-12-08',status='conversion_validation_passed_not_sorting_or_scientific_adoption',
        report='results/extra4/conversion-v2-audit01/index.html',
        round='docs/development/rounds/2026-12-08-01-conversion-v2-acceptance.md',
        package_feedback='docs/reviews/2026-12-08-converter-v2-package-feedback.md',
        environment=json.loads((OUT/'environment.json').read_text()),
        settings=json.loads((OUT/'settings.json').read_text()),
        source_files=json.loads((OUT/'sources-after.json').read_text()),
        sources_unchanged=json.loads((OUT/'sources-before.json').read_text())==json.loads((OUT/'sources-after.json').read_text()),
        comparison=summary,historical_shared_core=diag,
        converted_output_sha256=json.loads((OUT/'output-hashes.json').read_text()),
        scripts_sha256={p:digest(ROOT/p) for p in code},
        report_manifest_sha256=digest(OUT/'report-manifest.json'),
        synthetic_checks_passed=len(json.loads((OUT/'synthetic-checks.json').read_text())),
        kilosort_reader_bundles_passed=len(json.loads((OUT/'kilosort-reader-full.json').read_text())['checks']),
        new_sorting_performed=False,original_release_modified=False)
    config=ROOT/'configs/extra4_conversion_v2_acceptance.v1.json'
    assert not config.exists()
    config.write_text(json.dumps(provenance,indent=2),encoding='utf-8')
    print(json.dumps(diag,indent=2))
if __name__=='__main__':main()
