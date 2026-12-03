"""Supplement every existing selected-run pair with raw spatial amplitude maps."""
from pathlib import Path
import csv,json,re,os,html
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from review_pilot_round1 import sha,selection,RAW_SHA,write_csv
from review_w9_good import verify
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'results/extra4/pair-spatial-review03'
RUNS=['w7b-exclude248-01','w15a-allchannels01','w15b-exclude54-14801','w15c-exclude25901']
FOLDERS=[['w8-checkpoint01','w9-good-review01','w10-population-review01'],['w16a-review01'],['w16b-review01'],['w16c-review01']]
def rows(p):return list(csv.DictReader(p.open(encoding='utf-8')))
def main():
    assert not OUT.exists();OUT.mkdir(parents=True)
    pins={};pairs={};unitrows=[];pairrows=[];extractions=0
    copy=ROOT/'viewing/selected-shank0-practice';original=ROOT/f'results/extra4_shank0/{RUNS[0]}/kilosort4'
    identity=[]
    for name in ['spike_times.npy','spike_clusters.npy','spike_templates.npy','templates.npy','channel_map.npy','channel_positions.npy','cluster_KSLabel.tsv','params.py']:
        a,b=copy/name,original/name
        identity.append(dict(file=name,practice_sha256=sha(a),selected_sha256=sha(b),matches=sha(a)==sha(b)))
    assert all(r['matches'] for r in identity)
    (OUT/'phy_copy_verification.json').write_text(json.dumps(dict(practice_path=str(copy),selected_run=RUNS[0],files=identity,live_process_inspected=False),indent=2))
    for s,folders in enumerate(FOLDERS):
        for folder in folders:
            base=ROOT/f'results/extra4_shank{s}'/folder
            manifest=base/'report-manifest.json'
            assert manifest.exists();verify(base,manifest.name);pins[manifest.relative_to(ROOT).as_posix()]=sha(manifest)
            for p in base.glob('*.npz'):
                match=re.fullmatch(r'(pair|overlap)_(\d+)_(\d+)\.npz',p.name)
                if match:
                    a,b=sorted(map(int,match.groups()[1:]));pairs.setdefault((s,a,b),[]).append(p.with_suffix('.png'))
    for s,runid in enumerate(RUNS):
        run=ROOT/f'results/extra4_shank{s}'/runid;verify(run,'output-manifest.json');pins[(run/'output-manifest.json').relative_to(ROOT).as_posix()]=sha(run/'output-manifest.json')
        if s==0:binary=ROOT/'data/extra4_shank0_float32.bin';digest=RAW_SHA
        else:
            config=json.loads((run/'config.json').read_text());binary=ROOT/config['binary_path'];digest=config['pinned_files'][config['binary_path']]
        assert sha(binary)==digest;pins[binary.relative_to(ROOT).as_posix()]=digest
        src=run/'kilosort4';t=np.load(src/'spike_times.npy').ravel();cl=np.load(src/'spike_clusters.npy').ravel();cmap=np.load(src/'channel_map.npy').ravel();pos=np.load(src/'channel_positions.npy');templates=np.load(src/'templates.npy')
        peak=np.ptp(templates,axis=1).argmax(1)
        raw=np.memmap(binary,mode='r',dtype='<f4',shape=(3000000,512));rel=np.arange(-100,101);packets={}
        ids_needed=sorted({c for (sh,a,b) in pairs if sh==s for c in [a,b]})
        for cid in ids_needed:
            ids=np.flatnonzero(cl==cid);ids=ids[np.argsort(t[ids],kind='stable')];full=ids[(t[ids]>=100)&(t[ids]<2999900)]
            chosen=selection(full,128);quarters=[selection(full[t[full]//750000==q],32) for q in range(4)]
            union=np.unique(np.concatenate([chosen]+quarters));extractions+=len(union)
            # Read original full binary windows once, then select active channels.
            waves=np.array([np.array(raw[int(t[i])-100:int(t[i])+101,:])[:,cmap] for i in union],dtype=np.float32)
            if len(union):waves*=1e6;waves-=np.median(waves[:,:70,:],axis=1)[:,None,:]
            def mean(selected):return waves[np.searchsorted(union,selected)].mean(0) if len(selected) else np.full((201,len(cmap)),np.nan,dtype=np.float32)
            m=mean(chosen);qm=np.array([mean(q) for q in quarters]);amp=np.ptp(m[80:141],axis=0);qamp=np.ptp(qm[:,80:141],axis=1)
            p=int(np.nanargmax(amp)) if len(chosen) else None
            qpeaks=[int(np.nanargmax(qamp[q])) if len(quarters[q]) else None for q in range(4)]
            np.savez_compressed(OUT/f's{s}_c{cid}.npz',channels=cmap,positions=pos,selected=chosen,mean=m,quarter_means=qm,amplitude=amp,quarter_amplitude=qamp,**{f'q{q}_selected':v for q,v in enumerate(quarters)})
            unitrows.append(dict(shank=s,run_id=runid,cluster_id=cid,original_events=len(ids),complete_events=len(full),pooled_sampled=len(chosen),peak_binary=int(cmap[p]) if p is not None else '',peak_x=float(pos[p,0]) if p is not None else '',peak_y=float(pos[p,1]) if p is not None else '',peak_amplitude=float(amp[p]) if p is not None else '',quarter_sample_counts=';'.join(str(len(q)) for q in quarters),quarter_peak_binary=';'.join(str(int(cmap[x])) if x is not None else 'unavailable' for x in qpeaks)))
            packets[cid]=(amp,qamp,p,qpeaks,chosen,quarters)
        print(f'shank{s}: {len(ids_needed)} clusters extracted',flush=True)
        for (sh,a,b),evidence in sorted(pairs.items()):
            if sh!=s:continue
            aa,qa,pa,qpa,sa,qsa=packets[a];ab,qb,pb,qpb,sb,qsb=packets[b]
            available=[v for v in [aa,ab] if np.isfinite(v).any()];maxamp=max([float(np.nanmax(v)) for v in available]+[1.])
            centerids=[peak[a],peak[b]]+[p for p in [pa,pb] if p is not None]
            lo=max(float(pos[:,1].min())-15,float(pos[centerids,1].min())-120);hi=min(float(pos[:,1].max())+15,float(pos[centerids,1].max())+120)
            visible=(pos[:,1]>=lo)&(pos[:,1]<=hi)
            fig,axes=plt.subplots(2,3,figsize=(13,10),layout='constrained')
            for col,(cid,am,p,qs,selected) in enumerate([(a,aa,pa,qpa,sa),(b,ab,pb,qpb,sb)]):
                for row in range(2):
                    ax=axes[row,col];values=am if row==0 else am/max(float(np.nanmax(am)),1e-12) if len(selected) else am
                    plot=ax.scatter(pos[visible,0],pos[visible,1],c=values[visible],s=85,cmap='viridis',vmin=0,vmax=maxamp if row==0 else 1,edgecolors='#777',linewidths=.3)
                    ax.set(xlim=(pos[:,0].min()-20,pos[:,0].max()+20),ylim=(hi,lo),xlabel='Local x (um)',ylabel='Local y (um)',title=f'c{cid}: '+('shared amplitude scale' if row==0 else 'own maximum = 1'));ax.set_aspect('equal')
                    fig.colorbar(plot,ax=ax,shrink=.65,label='Source x1e6' if row==0 else 'Relative amplitude')
                    if p is not None:ax.scatter(*pos[p],marker='s',s=180,facecolors='none',edgecolors='red');ax.annotate(f'b{cmap[p]}',(pos[p,0],pos[p,1]),xytext=(5,-12),textcoords='offset points',color='red',fontsize=8)
                    if not len(selected):ax.text(.5,.5,'No complete raw windows',transform=ax.transAxes,ha='center',rotation=90)
                axes[0,2].plot(am,pos[:,1],'.',ms=3,label=f'c{cid} n={len(selected)}')
                for q,pq in enumerate(qs):
                    if pq is not None:axes[1,2].scatter(q+1,pos[pq,1],marker='o' if col==0 else 'x',color=f'C{col}',s=70);axes[1,2].annotate(f'b{cmap[pq]} n={len((qsa if col==0 else qsb)[q])}',(q+1,pos[pq,1]),xytext=(3,6 if col==0 else -12),textcoords='offset points',fontsize=6,color=f'C{col}')
            axes[0,2].set(title='All active electrodes: vertical profile',xlabel='Raw mean peak-to-peak (source x1e6)',ylabel='Local y (um)');axes[0,2].invert_yaxis();axes[0,2].legend()
            axes[1,2].set(title='Quarter peaks: blue A / orange B',xlabel='Original quarter',ylabel='Peak local y (um)',xticks=[1,2,3,4],xlim=(.7,4.65));axes[1,2].invert_yaxis()
            fig.suptitle(f'Shank{sh} c{a}/c{b} | raw spatial footprints\nOriginal events; -20..+40 sample peak-to-peak of mean; excluded electrodes absent',fontsize=12)
            filename=f's{sh}_pair_{a}_{b}.png';fig.savefig(OUT/filename,dpi=110,bbox_inches='tight');plt.close(fig)
            distance=float(np.linalg.norm(pos[pa]-pos[pb])) if pa is not None and pb is not None else None
            cosine=float(np.dot(aa,ab)/(np.linalg.norm(aa)*np.linalg.norm(ab))) if pa is not None and pb is not None else None
            pairrows.append(dict(shank=sh,run_id=runid,cluster_a=a,cluster_b=b,peak_binary_a=int(cmap[pa]) if pa is not None else '',peak_binary_b=int(cmap[pb]) if pb is not None else '',peak_separation_um=distance,amplitude_vector_cosine=cosine,figure=filename,prior_evidence=';'.join(p.relative_to(ROOT).as_posix() for p in evidence)))
        assert sha(binary)==digest
    write_csv(OUT/'unit_footprints.csv',unitrows);write_csv(OUT/'pairs.csv',pairrows)
    h=html.escape
    body='<!doctype html><meta charset="utf-8"><title>Selected-run pair spatial waveform maps</title><style>body{font:16px system-ui;max-width:1350px;margin:35px auto;padding:20px;color:#243b49}h1,h2{color:#126e80}table{border-collapse:collapse;width:100%}td,th{padding:9px;border:1px solid #dce4e8;text-align:left}th{background:#e4f0f2}img{max-width:100%}a{color:#087184}details{margin:16px 0}.note{padding:18px;background:#eef5f7}</style><h1>Spatial waveform amplitude: every existing selected-run pair</h1><p>2 December 2026 | Supplement; source figures and accepted results unchanged.</p><p class="note">Spatial separation and within-cluster purity are different questions. Distinct footprints support separate populations and argue against a merge; they do not automatically resolve refractory, contamination or source-attribution concerns inside either cluster.</p><h2>Phy copy identity</h2><p>The selected-shank0-practice copy matches w7b-exclude248-01 for spike times, cluster assignments, spike-template assignments, templates, channel map/positions, original KS labels and params.py. The supplied launch command opens that copy. A live process was not inspected; Phy caches or unsaved UI state were not audited.</p><h2>Methods and scope</h2><p>All within-run pair/overlap packets in W8/W9/W10 and W16A/B/C are included, deduplicated by shank and unordered cluster pair. Alternative-run comparisons and all possible cluster combinations are not added. Raw means use up to 128 complete events, evenly spaced by chronological rank; each original-time quarter uses up to 32. All active channels are read on the same physical grid. Peak-to-peak is measured on the mean over offsets -20..+40 samples; raw context is +/-100 with first-70-sample median subtraction and source x1e6 scaling, not calibrated microvolts. These are raw event-triggered maps, not a claim to reproduce Phy template display values.</p><p>Top maps share one amplitude scale within the pair. Bottom maps normalize each population to its own maximum, revealing shape but potentially magnifying weak/noisy evidence. Geometry uses equal x/y scale and a common local view around both raw/template peaks; the vertical profile shows all active electrodes. Red squares identify raw peaks. Quarter peaks are descriptive, unstable for sparse populations, and absent if context is incomplete. An original sample may contribute to both pooled and quarter means. No masking, new filtering, event deletion, merge or acceptance is applied. Amplitude-vector cosine is descriptive without an adoption threshold.</p>'
    for s in range(4):
        subset=[r for r in pairrows if r['shank']==s];body+=f'<h2>Shank{s}: {len(subset)} pairs</h2><table><tr><th>Pair</th><th>Raw peaks (binary)</th><th>Peak separation (um)</th><th>Evidence</th></tr>'
        for r in subset:
            links=' | '.join('<a href="'+os.path.relpath(ROOT/p,OUT).replace('\\','/')+'">Prior '+str(i+1)+'</a>' for i,p in enumerate(r['prior_evidence'].split(';')))
            body+=f'<tr><td>c{r["cluster_a"]}/c{r["cluster_b"]}</td><td>{r["peak_binary_a"]} / {r["peak_binary_b"]}</td><td>{r["peak_separation_um"] if r["peak_separation_um"] is not None else "Unavailable"}</td><td><a href="{r["figure"]}">Spatial maps</a> | {links}</td></tr>'
        body+='</table>'
    body+='<h2>c0/c2: shank0 selected run</h2><img src="s0_pair_0_2.png"><p><a href="pairs.csv">All pair metrics</a> | <a href="unit_footprints.csv">Unit/quarter peaks</a> | <a href="phy_copy_verification.json">Copy verification</a></p>'
    (OUT/'index.html').write_text(body,encoding='utf-8')
    for p,digest in pins.items():assert sha(ROOT/p)==digest
    summary=dict(pairs=len(pairrows),units=len(unitrows),raw_windows=extractions,pairs_by_shank={s:sum(r['shank']==s for r in pairrows) for s in range(4)},scientific_decisions_changed=False)
    (OUT/'summary.json').write_text(json.dumps(summary,indent=2));(OUT/'source_pins.json').write_text(json.dumps(pins,indent=2));(OUT/'manifest.json').write_text(json.dumps({p.name:sha(p) for p in OUT.iterdir() if p.is_file()},indent=2));print(json.dumps(summary))
if __name__=='__main__':main()
