"""Bounded declared questions: C4 branch, C9/10 timing shift, C24 stability."""
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from review_n3_native import ROOT,RUN,OUT,read,save
from native_production import waveforms,FS
def main():
    dest=OUT/'questions02';dest.mkdir(exist_ok=False)
    cfg=read(RUN/'config.json');raw=np.memmap(ROOT/cfg['binary_path'],mode='r',dtype='<i2',shape=(3000000,512))
    times=np.load(RUN/'kilosort4/spike_times.npy').ravel();mapping=np.load(OUT/'means.npz');sources=mapping['source_channels'];pos=mapping['positions_um']
    d=np.load(OUT/'focused/c4_pc.npz');z=d['projection'];ii=d['original_event_indices'];branch=z[:,1]<-2
    fig,ax=plt.subplots(2,3,figsize=(15,8),layout='constrained');stats=[]
    np.savez_compressed(dest/'c4-diagnostic-selection.npz',original_event_indices=ii,branch=branch,projection=z)
    for mask,label,col in [(~branch,'main PC region','C0'),(branch,'PC2 < -2 diagnostic region','C1')]:
        selected=ii[mask];tt=times[selected];_,w=waveforms(raw,tt[np.linspace(0,len(tt)-1,min(128,len(tt))).astype(int)],np.arange(512));mean=w.mean(0);ptp=np.ptp(mean[80:141],axis=0);pk=int(ptp.argmax());chs=np.load(OUT/'unit_4.npz')['binary_channels'][:4]
        ax[0,0].scatter(z[mask,0],z[mask,1],s=3,color=col,label=label)
        for j,ch in enumerate(chs):ax[0,1].plot(np.arange(-20,41)/10.08,mean[80:141,ch]+j*140,color=col)
        ax[0,2].scatter(pos[:,0],pos[:,1],s=np.maximum(1,ptp),facecolors='none',edgecolors=col)
        ax[1,0].scatter(tt/FS,np.ptp(z[mask],axis=1),s=3,color=col)
        ax[1,1].plot(np.arange(-20,41)/10.08,mean[80:141,chs[0]]/np.ptp(mean[80:141,chs[0]]),label=label)
        stats.append(dict(group=label,events=len(tt),peak_source=int(sources[pk]),peak_ptp_uv=float(ptp[pk])))
    ax[0,0].legend(fontsize=7);ax[0,1].set(title='Four fixed electrodes; raw uV +140 offsets',xlabel='ms');ax[0,2].set(title='Mean PTP footprint',ylim=(pos[pk,1]-180,pos[pk,1]+180),aspect='equal');ax[1,0].set(xlabel='seconds',ylabel='projection coordinate range');ax[1,1].set(title='Anchor amplitude-normalized raw means',xlabel='ms');ax[1,1].legend(fontsize=7);ax[1,2].axis('off');ax[1,2].text(0,1,'\n'.join(f'{x["group"]}: n={x["events"]}, source{x["peak_source"]}, PTP={x["peak_ptp_uv"]:.1f}uV' for x in stats)+'\nDiagnostic cut only; not a proposed split.',wrap=True,va='top')
    fig.suptitle('C4: does the visible PC branch change raw identity?');fig.savefig(dest/'c4-branch.png',dpi=115);plt.close(fig)
    # Shift sensitivity is descriptive, not a new gate or membership rule.
    means=mapping['means'];a=means[9];b=means[10];r=[]
    for shift in range(-8,9):
        x=a[80:141];y=b[80+shift:141+shift];x=x-x.mean(0);y=y-y.mean(0);r.append(dict(shift_samples=shift,r=float(np.corrcoef(x.ravel(),y.ravel())[0,1])))
    best=max(r,key=lambda x:x['r']);chs=np.load(OUT/'unit_10.npz')['binary_channels'][:4]
    fig,ax=plt.subplots(1,2,figsize=(13,5),layout='constrained')
    for j,ch in enumerate(chs):
        ax[0].plot(np.arange(-20,41)/10.08,a[80:141,ch]+j*120,color='C0');ax[0].plot(np.arange(-20,41)/10.08,b[80+best['shift_samples']:141+best['shift_samples'],ch]+j*120,color='C1')
    ax[0].set(title=f'C9 versus shifted C10; best shift={best["shift_samples"]} samples',xlabel='ms',ylabel='raw uV +120 offsets');ax[1].plot([x['shift_samples'] for x in r],[x['r'] for x in r],'-o');ax[1].set(xlabel='shift in samples',ylabel='centered all-channel correlation',title='Not an independence or merge test')
    fig.savefig(dest/'c9-c10-shift.png',dpi=120);plt.close(fig)
    d=np.load(OUT/'unit_24.npz');fig,axes=plt.subplots(2,4,figsize=(15,7),layout='constrained')
    for j,ax in enumerate(axes.ravel()):
        for quarter in range(4):ax.plot(np.arange(-20,41)/10.08,d['quarter_means'][quarter,80:141,j],label=f'Q{quarter+1}')
        ax.set(title=f'C24 source{d["source_channels"][j]}',xlabel='ms',ylabel='raw input uV')
    axes[0,0].legend();fig.savefig(dest/'c24-quarters.png',dpi=115);plt.close(fig)
    save(dest/'findings-data.json',dict(c4_groups=stats,c4_cut='PC2 < -2 in saved all-event two-PC diagnostic projection; no assignment change or split claim',c9_c10_shift_sensitivity=r,question_scope=['C4 branch raw morphology','C9/C10 alignment ambiguity','C24 quarter background versus central morphology']))
    print(stats,best)
if __name__=='__main__':main()
