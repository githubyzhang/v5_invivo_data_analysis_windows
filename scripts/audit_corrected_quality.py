"""Full-recording exact plateau comparison on lossless ADC exports; diagnostic only."""
from pathlib import Path
import csv,json,hashlib,time
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'results/extra4/corrected-quality01'
N=3000000
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def save(p,x):p.write_text(json.dumps(x,indent=2),encoding='utf-8')
def table(p,rows):
    with p.open('w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def spans(x,k=10):
    e=np.r_[0,np.flatnonzero(x[1:]!=x[:-1])+1,len(x)];good=np.diff(e)>=k
    return np.column_stack((e[:-1][good],e[1:][good]))
def mask(sp,n=N,pad=0):
    m=np.zeros(n,bool)
    for a,b in sp:m[max(0,a-pad):min(n,b+pad)]=True
    return m
def boolsp(m):
    e=np.diff(np.r_[False,m,False].astype('i1'))
    return np.column_stack((np.flatnonzero(e==1),np.flatnonzero(e==-1)))
def main():
    assert not OUT.exists();OUT.mkdir(parents=True);started=time.perf_counter()
    # Check complete-vector runs, boundaries, padding, and a known float16 collision.
    np.testing.assert_array_equal(spans(np.r_[np.ones(10),np.zeros(9),np.ones(11)]),[[0,10],[19,30]])
    assert mask(np.array([[2,4],[6,8]]),n=10,pad=2).all()
    codes=np.arange(4096);half=(codes/4096/-400).astype('f2')
    collision=int(np.flatnonzero(half[1:]==half[:-1])[0]);x=np.tile([collision,collision+1],10)
    assert len(spans(x))==0 and spans(half[x]).tolist()==[[0,20]]
    prior=ROOT/'results/extra4/conversion-v2-audit01'
    assert json.loads((prior/'complete.json').read_text())['status']=='passed'
    expected=json.loads((prior/'output-hashes.json').read_text())
    cross=list(csv.DictReader((prior/'channel-order-crosswalk.csv').open()))
    historical={int(r['global_channel']):r for r in csv.DictReader((ROOT/'results/extra4/rail-audit-2026-11-30/channels.csv').open())}
    w14={int(r['global_channel']):r for r in csv.DictReader((ROOT/'results/extra4/w14-quality01/channels.csv').open())}
    rows=[];intervalrows=[];shared=[];summaries=[];hashes={};arrays={}
    for s in range(4):
        p=ROOT/f'data/conversion-v2-extra4-01/kilosort-int16/shank-{s+1}.bin'
        digest=sha(p);assert digest==expected[p.relative_to(ROOT).as_posix()]
        mm=np.memmap(p,mode='r',dtype='<i2',shape=(N,512));data=np.array(mm.T,order='C');del mm
        oldconc=np.zeros(N,dtype='i2');rawconc=oldconc.copy();zeroconc=oldconc.copy()
        ordered=sorted([r for r in cross if int(r['shank_zero_based'])==s],key=lambda r:int(r['new_binary_channel']))
        for b,r in enumerate(ordered):
            g=int(r['source_channel']);x=data[b];assert x.min()>=0 and x.max()<=4095
            # Previous audit proved this reconstruction equals every old HDF5 value.
            y=half[x];rawsp=spans(x);oldsp=spans(y)
            rm=mask(rawsp);om=mask(oldsp);rg=mask(rawsp,pad=500);og=mask(oldsp,pad=500)
            assert not (rm&~om).any() # rounding can merge, but cannot split exact raw runs
            rawconc+=rm;oldconc+=om;zeroconc+=rm&(x==0)
            hr=historical[g]
            assert int(om.sum())==int(hr['zero_samples_ge10'])+int(hr['negative_samples_ge10'])
            assert int((x==0).sum())==int(hr['zero_samples'])
            if g in w14:assert int(og.sum())==int(w14[g]['guard_samples'])
            row=dict(shank=s,source_channel=g,old_binary=int(r['old_binary_channel']),new_binary=b,
                raw_min=int(x.min()),raw_max=int(x.max()),zero_samples=int((x==0).sum()),adc4095_samples=int((x==4095).sum()),
                old_flat_samples=int(om.sum()),raw_flat_samples=int(rm.sum()),float16_only_flat_samples=int((om&~rm).sum()),
                old_guard_samples=int(og.sum()),raw_guard_samples=int(rg.sum()),float16_only_guard_samples=int((og&~rg).sum()),
                raw_zero_flat_samples=int((rm&(x==0)).sum()),raw_nonzero_flat_samples=int((rm&(x!=0)).sum()),
                raw_longest_flat=int(np.diff(rawsp,axis=1).max(initial=0)),raw_flat_runs=len(rawsp),old_flat_runs=len(oldsp),
                raw_nonzero_runs=int(sum(x[a]!=0 for a,z in rawsp)),old_nonzero_runs=int(sum(y[a]!=0 for a,z in oldsp)))
            rows.append(row)
            for label,sp in [('raw',rawsp),('old',oldsp)]:
                for a,z in sp:intervalrows.append(dict(shank=s,source_channel=g,representation=label,start=int(a),stop=int(z),raw_code_at_start=int(x[a]),old_input_volts_at_start=float(y[a])))
            if (b+1)%128==0:print(f'Shank{s} {b+1}/512 checked',flush=True)
        del data
        for label,conc in [('raw',rawconc),('old',oldconc)]:
            for a,z in boolsp(conc>=256):shared.append(dict(shank=s,representation=label,start=int(a),stop=int(z),samples=int(z-a),physical_seconds=float((z-a)/10080),peak_flat_channels=int(conc[a:z].max())))
        rawcore=rawconc>=256;oldcore=oldconc>=256
        if s==3:
            fixed=np.load(ROOT/'results/extra4_shank3/w15c-shared-review02/fixed_masks.npz')
            np.testing.assert_array_equal(oldcore,fixed['core'])
        summaries.append(dict(shank=s,old_core_samples=int(oldcore.sum()),raw_core_samples=int(rawcore.sum()),old_only_core_samples=int((oldcore&~rawcore).sum()),raw_only_core_samples=int((rawcore&~oldcore).sum()),raw_peak_flat_channels=int(rawconc.max()),raw_peak_zero_flat_channels=int(zeroconc.max()),raw_core_episodes=len(boolsp(rawcore))))
        arrays[f'shank{s}_raw_flat']=rawconc;arrays[f'shank{s}_old_flat']=oldconc;arrays[f'shank{s}_zero_flat']=zeroconc
        assert sha(p)==digest;hashes[p.relative_to(ROOT).as_posix()]=digest
        table(OUT/'channels.csv',rows)
    table(OUT/'flat_intervals.csv',intervalrows);table(OUT/'shared_intervals.csv',shared)
    np.savez_compressed(OUT/'concurrency.npz',**arrays)
    total={key:sum(r[key] for r in rows) for key in ['zero_samples','adc4095_samples','old_flat_samples','raw_flat_samples','float16_only_flat_samples','old_guard_samples','raw_guard_samples','float16_only_guard_samples','raw_zero_flat_samples','raw_nonzero_flat_samples','raw_nonzero_runs','old_nonzero_runs']}
    summary=dict(status='passed_diagnostic_only',channels=2048,samples_per_channel=N,physical_fs=10080,flat_minimum_samples=10,padding_each_side_samples=500,shared_threshold=256,shared_population_per_shank=512,totals=total,shanks=summaries,hashes_unchanged=hashes,
        historical_flat_and_zero_counts_match_all_channels=True,historical_w14_guard_counts_match=True,historical_shank3_core_reproduced=True,
        old_reconstruction_basis='Prior full comparison proved old == float16(raw/4096/-400) for every value; current export hashes match that audit.',
        corrected_voltage_basis='Prior full comparison proved float32 preserves all ADC code distinctions; exact-run masks on raw counts equal corrected float32 masks.',
        no_sorting_or_exclusions_adopted=True,script_sha256=sha(Path(__file__)),elapsed_seconds=time.perf_counter()-started)
    save(OUT/'summary.json',summary);print(json.dumps(summary,indent=2),flush=True)
if __name__=='__main__':main()
