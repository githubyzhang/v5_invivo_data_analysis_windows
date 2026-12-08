"""All-cluster correspondence evidence report; no scientific label changes."""
import csv,json,html,sys
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from run_sorting import ROOT,read,save,sha
OUT=ROOT/'results/extra4_shank0/cp3-comparison02'
def rows(name):return list(csv.DictReader((OUT/name).open()))
def htable(data,keys):
    return '<table><thead><tr>'+''.join('<th>'+html.escape(k)+'</th>' for k in keys)+'</tr></thead><tbody>'+''.join('<tr>'+''.join('<td>'+str(r[k])+'</td>' for k in keys)+'</tr>' for r in data)+'</tbody></table>'
def main():
    assert (OUT/'summary.json').exists() and (not (OUT/'index.html').exists() or '--refresh' in sys.argv)
    data=[np.load(OUT/f'{k}_means.npz') for k in ['old','native']];ids=[d['ids'].tolist() for d in data]
    pos=data[0]['positions_um'];source=data[0]['source_channels'];active=np.delete(np.arange(512),481)
    inventory={(r['run'],int(r['cluster_id'])):r for r in rows('clusters.csv')}
    corr=rows('correspondence.csv');best={(r['side'],int(r['cluster'])):r for r in corr}
    pairs=rows('all_pairs.csv');pairmap={(int(r['old_cluster']),int(r['native_cluster'])):r for r in pairs}
    times=[]
    for folder in ['w7b-exclude248-01','cp2-native-int16-01']:
        p=ROOT/'results/extra4_shank0'/folder/'kilosort4';t=np.load(p/'spike_times.npy').ravel();c=np.load(p/'spike_clusters.npy').ravel();times.append({int(k):t[c==k] for k in np.unique(c)})
    groups=rows('pair_event_groups.csv')
    for n,g in enumerate([] if '--html-only' in sys.argv else groups):
        a,b=int(g['old_cluster']),int(g['native_cluster']);r=pairmap[a,b];ia,ib=ids[0].index(a),ids[1].index(b)
        means=[data[0]['means'][ia],data[1]['means'][ib]];stats=[inventory['old',a],inventory['native',b]]
        if any(s['raw_waveform_available']=='False' for s in stats):
            fig,ax=plt.subplots(figsize=(10,4),layout='constrained');ax.axis('off')
            ax.text(.05,.9,f'Historical C{a} versus native C{b}: boundary-only evidence',fontsize=16)
            ax.text(.05,.7,'At least one cluster has no complete [-100,+100] raw context window.\nWaveform, peak location and spatial guard proxies are unavailable.\nCoincident boundary events do not establish neuronal correspondence.\nRetain as unresolved/withheld evidence; do not transfer a unit label.',va='top',fontsize=12)
            fig.savefig(OUT/f'pair_{a}_{b}.png',dpi=115);plt.close(fig);continue
        amps=[np.ptp(m[80:141],axis=0) for m in means];peaks=[int(s['peak_new_binary']) for s in stats]
        dist=np.minimum(np.linalg.norm(pos-pos[peaks[0]],axis=1),np.linalg.norm(pos-pos[peaks[1]],axis=1));near=active[np.argsort(dist[active],kind='stable')[:12]]
        strongest=near[np.argsort(np.maximum(amps[0][near],amps[1][near]))[-4:]]
        fig,axs=plt.subplots(2,3,figsize=(16,9),layout='constrained');colors=['#2278ac','#e58224'];tt=np.arange(-20,41)/10080*1000
        offset=max(max(v[strongest]) for v in amps)*1.3
        for j,ch in enumerate(strongest):
            for m,col,label in zip(means,colors,['old','native']):axs[0,0].plot(tt,m[80:141,ch]+j*offset,color=col,label=label if j==0 else None)
            axs[0,0].text(tt[-1],j*offset,f' src{source[ch]}',fontsize=7)
        axs[0,0].set(title='Same-source raw means (offset for display)',xlabel='Physical ms from event',ylabel='Input µV + display offset');axs[0,0].legend()
        vmax=max(max(v[active]) for v in amps);lo=min(pos[p,1] for p in peaks)-180;hi=max(pos[p,1] for p in peaks)+180
        for ax,amp,p,title in zip(axs[0,1:],amps,peaks,['Old spatial amplitude','Native spatial amplitude']):
            im=ax.scatter(pos[active,0],pos[active,1],c=amp[active],vmin=0,vmax=vmax,cmap='viridis',s=35)
            ax.scatter(*pos[p],s=100,facecolors='none',edgecolors='red');ax.set(title=title,xlabel='Local x µm',ylabel='y µm',ylim=(lo,hi));fig.colorbar(im,ax=ax,label='Raw peak-to-peak µV')
        bins=np.linspace(0,3000000,31)
        for k,col,label in [(0,colors[0],'old'),(1,colors[1],'native')]:
            counts=np.histogram(times[k][[a,b][k]],bins)[0];axs[1,0].plot((bins[:-1]+bins[1:])/2/10080,counts,label=label,color=col)
        axs[1,0].set(title='Event distribution: identical time bins',xlabel='Physical seconds',ylabel='Events per 100,000 samples');axs[1,0].legend()
        groupsdata=np.load(OUT/f'pair_{a}_{b}_means.npz');ch=peaks[0]
        for key,col,style in [('old_matched',colors[0],'-'),('native_matched',colors[1],'-'),('old_unmatched',colors[0],'--'),('native_unmatched',colors[1],'--')]:
            m=groupsdata[key];nn=len(groupsdata[key+'_samples'])
            if nn:axs[1,1].plot(tt,m[80:141,ch],color=col,ls=style,label=f'{key} (sampled {nn})')
        axs[1,1].set(title=f'Matched/unmatched means on source{source[ch]}',xlabel='Physical ms',ylabel='Input µV');axs[1,1].legend(fontsize=7)
        lines=[f'Old {a} → native {b}',f"Matched ±2: {r['matched_2']}; exact: {r['matched_exact']}",f"Overlap: old {float(r['old_fraction']):.1%}; native {float(r['native_fraction']):.1%}",f"Dice {float(r['dice']):.3f}; waveform r {float(r['raw_correlation']):.3f}",f"Peak distance {float(r['peak_distance_um']):.0f} µm",'']
        for label,s in zip(['Old','Native'],stats):lines.extend([f"{label}: {s['events']} events; {s['automated_label']}",f"KS contamination {s['ks_contamination_percent']}%; ISI<20 samples {s['isi_lt20samples']}",f"Quarter min correlation {float(s['min_quarter_correlation']):.3f}",f"Core centers {s['core_center_events']}; peak-guard centers {s['peak_guard_center_events']}"])
        axs[1,2].axis('off');axs[1,2].text(0,1,'\n'.join(lines),va='top',fontsize=10)
        fig.suptitle(f'Cross-run correspondence: historical C{a} versus native C{b} — not a merge recommendation')
        fig.savefig(OUT/f'pair_{a}_{b}.png',dpi=115);plt.close(fig)
        if (n+1)%20==0:print('Pair figures',n+1,'/',len(groups),flush=True)
    # Complete overlap matrix includes weak/unmatched candidates, not only best pairs.
    mat=np.zeros((len(ids[0]),len(ids[1])))
    for r in pairs:mat[ids[0].index(int(r['old_cluster'])),ids[1].index(int(r['native_cluster']))]=float(r['dice'])
    fig,ax=plt.subplots(figsize=(12,10),layout='constrained');im=ax.imshow(mat,vmin=0,vmax=1,cmap='viridis',aspect='auto');fig.colorbar(im,ax=ax,label='Pair-local event Dice (±2 samples)');ax.set(xlabel='Native cluster ID',ylabel='Historical cluster ID',title='All historical/native cluster pairs');ax.set_xticks(range(len(ids[1])),ids[1],fontsize=6);ax.set_yticks(range(len(ids[0])),ids[0],fontsize=6);fig.savefig(OUT/'overlap-matrix.png',dpi=145);plt.close(fig)
    accepted=set(read(ROOT/'configs/extra4_shank0_curated_v1.json')['accepted_cluster_ids'])
    rendered=[]
    for r in corr:
        side=r['side'];k=int(r['cluster']);s=inventory[side,k];other=int(r['native_cluster'] if side=='old' else r['old_cluster'])
        if r['screen']=='no_timing_counterpart':other='none supported by timing'
        rendered.append(dict(run=side,cluster=k,prior_decision=html.escape(s['historical_decision']),auto_label=s['automated_label'],events=s['events'],best_counterpart=other,overlap_old_native=f"{float(r['old_fraction']):.1%} / {float(r['native_fraction']):.1%}",raw_r=f"{float(r['raw_correlation']):.3f}" if r['raw_correlation'] else 'unavailable',screen=r['screen'],evidence=f'<a href="{r["evidence"]}">waveforms / maps / timing</a>'))
    keys=list(rendered[0]);acceptedrows=[r for r in rendered if r['run']=='old' and r['cluster'] in accepted]
    summary=read(OUT/'summary.json');summary['accepted_candidate_screens']=[r for r in corr if r['side']=='old' and int(r['cluster']) in accepted]
    save(OUT/'report-summary.json',summary)
    text='''<!doctype html><meta charset="utf-8"><title>CP3 historical/native comparison</title><style>body{font:16px system-ui;line-height:1.6;max-width:1450px;margin:30px auto;padding:20px;color:#193b46}td,th{padding:7px;border:1px solid #ccd}table{border-collapse:collapse;width:100%;font-size:13px}img{max-width:100%}.note{padding:18px;background:#e6f1ed}</style><h1>CP3: historical versus native-int16 shank0</h1><p>8 December 2026 · Scientific comparison; no new curation adoption</p><p class="note">Correspondence is a comparison between runs, not a recommendation to merge them. Both event populations are evaluated against the same corrected raw voltage. Historical labels remain unchanged; every native cluster is still uncurated.</p><h2>Reviewer findings</h2><p><a href="findings.md">Read the authored findings and recommendations</a></p><h2>Previously accepted candidates</h2>'''+htable(acceptedrows,keys)+'''<h2>All-cluster overlap</h2><img src="overlap-matrix.png"><p>Matches are one-to-one within each pair. Pair counts must not be summed across different pairs: an event can participate in competing correspondences. The complete matrix reveals possible redistribution.</p><h2>All 117 clusters</h2>'''+htable(rendered,keys)+'''<h2>Methods and limitations</h2><p>Raw means use up to 128 chronological-rank complete windows per event group, [-100,+100] samples, per-event/channel baseline median [-100,-31], calibrated input µV. Quarter means use up to 32 events each. Waveform correlation uses [-20,+40] on 12 active channels nearest either raw peak; excluded source1921 does not participate. Raw averaging has no highpass or CAR. Spatial maps use the same amplitude color scale within a pair. Displayed four traces represent four different source electrodes.</p><p>Strong correspondence is a screening description: reciprocal best Dice, at least 80% timing overlap in both directions and raw correlation at least 0.9. It is not a single-unit acceptance criterion. All pairs and secondary overlaps remain in the supporting tables. Population timing ignores spatial identity and is not a neuron-level match.</p><p>ISI counts use adjacent events separated by less than 20 samples (2 nominal ms, 1.984 physical ms); they are not a fitted contamination estimate. Kilosort contamination percent is the sorter's automated measure. Generic full-2048-channel coincidence warnings were not recomputed. Fixed shank0 flat guards and shared-core annotations are identical across conditions; interior-domain events use [100,2999900), with matched denominators. Peak/nearest8 guard proxies may differ because cluster footprints differ. Guard overlap is not proof of artifact or lost neuronal exposure.</p><p>Single historical/new runs cannot separate rounding effects, channel ordering effects or execution variability. No label transfer, cross-run pooling, channel exclusion change or temporal censoring was adopted.</p><h2>Supporting tables</h2><p>'''+ ' · '.join(f'<a href="{f}">{label}</a>' for f,label in [('clusters.csv','Cluster metrics and exposure'),('all_pairs.csv','All 3422 pair metrics'),('correspondence.csv','Best correspondences'),('historical_pairs.csv','Prior pair-review follow-up'),('population_timing.csv','Timing tolerance sensitivity'),('population.csv','Matched analysis domains'),('pair_event_groups.csv','Matched/unmatched group counts'),('waveform_selections.csv','All-mean selected event samples'),('summary.json','Methods/provenance')])+ '</p>'
    text=text.replace('<h2>Previously accepted candidates</h2>','<p><strong>Main findings:</strong> 37,590 events match within two samples (97.16% of historical / 95.03% of native events). Nine of 11 historical accepted candidates have strong reciprocal counterparts. C1 to native C3 needs changed-event review; native C47 combines historical held C46 and accepted C47, so acceptance cannot transfer.</p><p><a href="native47_subgroups.json">Native C47 subgroup accounting</a>: 866 old-C46-only, 180 old-C47-only, zero both, 22 neither.</p><img src="native47-subgroups.png"><h2>Previously accepted candidates</h2>')
    (OUT/'findings.md').write_text((ROOT/'docs/reviews/2026-12-08-cp3-native-comparison-findings.md').read_text(encoding='utf-8'),encoding='utf-8')
    (OUT/'index.html').write_text(text,encoding='utf-8');print('Report prepared',flush=True)
if __name__=='__main__':main()
