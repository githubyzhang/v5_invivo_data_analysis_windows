"""Bounded follow-up for newly calibrated gates; original inputs read-only."""
from pathlib import Path
import csv, json
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'results/extra4_shank0/protocol-v1-reconciliation01'
REVIEW=ROOT/'results/extra4_shank0/n2-curation02'
RUN=ROOT/'results/extra4_shank0/n2p-signed-scale-01/kilosort4'

def main():
    OUT.mkdir(exist_ok=False)
    t=np.load(RUN/'spike_times.npy').ravel(); c=np.load(RUN/'spike_clusters.npy').ravel()
    raw=np.memmap(ROOT/'data/conversion-v2-extra4-01/kilosort-int16/shank-1.bin',dtype='<i2',mode='r',shape=(3000000,512))
    quality=np.load(ROOT/'results/extra4/n1-production-preflight01/shank0_quality.npz')
    means=np.load(REVIEW/'means.npz'); sources=means['source_channels']
    examples=[]; additional=[]
    # Saved, reproducible visual selections for all parents. Existing unit packets
    # contain up to128 raw examples and all four quarter means; do not alter them.
    for k in range(56):
        d=np.load(REVIEW/f'unit_{k}.npz'); eligible=t[(c==k)&(t>=100)&(t<2999900)]
        for s in eligible[np.linspace(0,len(eligible)-1,min(20,len(eligible))).astype(int)]:
            examples.append(dict(cluster=k,category='time_spaced',sample=int(s)))
        tt=t[c==k]; ch=d['binary_channels']; masks=[]
        for channel in ch:
            mask=np.zeros(3000000,dtype=bool)
            for src,lo,hi in quality['guard_source_start_stop']:
                if src==sources[channel]:mask[int(lo):int(hi)]=True
            masks.append(mask)
        categories={'boundary':tt[(tt<100)|(tt>=2999900)],'shared_core':tt[quality['shared_core'][tt]],
                    'peak_guard':tt[masks[0][tt]] if len(masks) else [],
                    'near8_guard':tt[np.any(masks,axis=0)[tt]] if len(masks) else []}
        for cat,ss in categories.items():
            ss=np.asarray(ss,dtype=int)
            for s in ss[np.linspace(0,len(ss)-1,min(8,len(ss))).astype(int)]:
                examples.append(dict(cluster=k,category=cat,sample=int(s)))
                if k in [6,7,11,32,33,38,41,48,49] and cat in ['shared_core','near8_guard']:
                    additional.append((k,cat,int(s),ch[:4]))
    with (OUT/'visual-sample-indices.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=['cluster','category','sample']);w.writeheader();w.writerows(examples)
    # Quarter diagnostic: same approved window, each of the eight electrodes.
    fig,ax=plt.subplots(4,4,figsize=(16,13),sharex=True)
    for row,k in enumerate([33,38]):
        d=np.load(REVIEW/f'unit_{k}.npz')
        for j in range(8):
            a=ax[row*2+j//4,j%4]
            for q in range(4):a.plot(np.arange(-20,41)/10.08,d['quarter_means'][q,80:141,j],label=f'Q{q+1}')
            a.set_title(f'C{k} source{d["source_channels"][j]}');a.set_ylabel('input uV');a.set_xlabel('ms')
    ax[0,0].legend();fig.suptitle('C33 / C38: unchanged approved [-20,+40] sample window; raw quarter means')
    fig.tight_layout();fig.savefig(OUT/'quarter-followup.png',dpi=130);plt.close(fig)
    # C1/C7 all near-coincidences; sample eight uniformly for raw inspection.
    a=t[c==1];b=t[c==7];pairs=[(int(s),int(v)) for s in a for v in b[np.searchsorted(b,s-2):np.searchsorted(b,s+2,side='right')]]
    channels=[int(np.load(REVIEW/f'unit_{k}.npz')['binary_channels'][0]) for k in [1,7]]
    selected=[pairs[i] for i in np.linspace(0,len(pairs)-1,min(8,len(pairs))).astype(int)]
    fig,ax=plt.subplots(4,2,figsize=(14,13))
    for axis,(s,v) in zip(ax.ravel(),selected):
        for ch in channels:
            w=np.asarray(raw[s-40:s+61,ch],dtype=np.float32)*np.float32(-.6103515625);w-=np.median(w[:20])
            axis.plot(np.arange(-40,61)/10.08,w,label=f'source{sources[ch]}')
        axis.axvline(0,color='C0',ls=':');axis.axvline((v-s)/10.08,color='C1',ls='--')
        axis.set(title=f'C1 @{s}; C7 @{v}',xlabel='ms relative C1',ylabel='input uV');axis.legend()
    fig.tight_layout();fig.savefig(OUT/'c1-c7-coincidences.png',dpi=130);plt.close(fig)
    # Additional core/neighborhood flags: all categories selected above, not only peak flags.
    for page,start in enumerate(range(0,len(additional),8)):
        fig,ax=plt.subplots(4,2,figsize=(14,13))
        for axis,entry in zip(ax.ravel(),additional[start:start+8]):
            k,cat,s,chs=entry
            for ch in chs:
                w=np.asarray(raw[s-100:s+101,ch],dtype=np.float32)*np.float32(-.6103515625);w-=np.median(w[:70])
                axis.plot(np.arange(-100,101)/10.08,w,label=f'src{sources[ch]}')
            axis.set(title=f'C{k} {cat} @{s}',xlabel='ms',ylabel='input uV');axis.legend(fontsize=7)
        for axis in ax.ravel()[len(additional[start:start+8]):]:axis.set_visible(False)
        fig.tight_layout();fig.savefig(OUT/f'quality-followup-{page}.png',dpi=110);plt.close(fig)
    (OUT/'followup.json').write_text(json.dumps(dict(question='Resolve new C33/C38 quarter and C1/C7 coincidence triggers; inspect previously uncovered candidate core/neighborhood flags.',all_c1_c7_pairs=pairs,selected_c1_c7_pairs=selected,quality_pages=(len(additional)+7)//8,quality_examples=[dict(cluster=k,category=cat,sample=s) for k,cat,s,_ in additional],assignment_changes=False),indent=2)+'\n')
    print(json.dumps(dict(pairs=len(pairs),quality_examples=len(additional),quality_pages=(len(additional)+7)//8)))

if __name__=='__main__':main()
