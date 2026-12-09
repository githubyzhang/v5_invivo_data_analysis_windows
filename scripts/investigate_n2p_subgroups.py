"""Exploratory feature partitions with all-event raw validation; no sorter edits."""
from pathlib import Path
import csv, json, hashlib
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from sklearn.decomposition import PCA
from sklearn.mixture import GaussianMixture
from sklearn.metrics import adjusted_rand_score
from threadpoolctl import threadpool_limits
from curation_review import criteria, acg
from review_pilot_round2 import cross_lags
from run_sorting import verify_manifest

ROOT=Path(__file__).resolve().parents[1]
RUN=ROOT/'results/extra4_shank0/n2p-signed-scale-01'
OUT=ROOT/'results/extra4_shank0/n2p-subgroups01'
TARGETS=[13,29,30,40,45,46]
FS=10080

def save(p,x):
    p.write_text(json.dumps(x,indent=2,default=lambda v:v.tolist() if isinstance(v,np.ndarray) else v.item())+'\n',encoding='utf-8')

def table(p,rows):
    with p.open('w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)

def correlation(a,b):
    return float(np.corrcoef(a.ravel(),b.ravel())[0,1])

def relabel(labels):
    return labels if sum(labels==0)>=sum(labels==1) else 1-labels

def main():
    assert not OUT.exists(); OUT.mkdir()
    verify_manifest(RUN/'output-manifest.json')
    c=json.loads((RUN/'config.json').read_text());n=c['samples']
    raw=np.memmap(ROOT/c['binary_path'],dtype='<i2',mode='r',shape=(n,512))
    probe=json.loads((ROOT/c['probe_path']).read_text());pos=np.c_[probe['xc'],probe['yc']]
    srcids=np.genfromtxt(ROOT/c['mapping_path'],delimiter=',',names=True,dtype=int)['original_channel_id']
    s=RUN/'kilosort4';load=lambda x:np.load(s/(x+'.npy'),allow_pickle=False)
    times=load('spike_times').ravel();cl=load('spike_clusters').ravel();st=load('spike_templates').ravel()
    pcs=load('pc_features');cm=load('channel_map').ravel();pci=load('pc_feature_ind');active=set(cm.tolist())
    guards=np.load(ROOT/'results/extra4/n1-production-preflight01/shank0_quality.npz')['guard_source_start_stop']
    original=np.load(ROOT/'results/extra4_shank0/n2-curation02/means.npz');oldmeans=original['means'];oldids=original['ids']
    allrows=[];models=[];pairs=[];competitors=[];assignments=[]
    for k in TARGETS:
        ii=np.flatnonzero(cl==k);tt=times[ii];assert np.all(st[ii]==k)
        f=pcs[ii].reshape(len(ii),-1).astype('f8')
        pca=PCA(n_components=8,svd_solver='full').fit(f);z=pca.transform(f)
        scale=np.sqrt(np.mean(np.var(z[:,:6],axis=0)));x=z[:,:6]/scale
        def fit(x,seed=0,components=2):
            return GaussianMixture(components,covariance_type='full',reg_covar=1e-5,n_init=5,random_state=seed,max_iter=400).fit(x)
        model=fit(x);lab=relabel(model.predict(x));proba=model.predict_proba(x).max(1)
        variants=[]
        for d in [2,4,6,8]:
            xx=z[:,:d]/np.sqrt(np.mean(np.var(z[:,:d],axis=0)))
            for seed in [0,1,2]:
                mm=fit(xx,seed);ll=mm.predict(xx)
                variants.append(dict(cluster=k,test='dimensions_seed',value=f'{d}/{seed}',ARI=adjusted_rand_score(lab,ll)))
        rng=np.random.default_rng(20261208+k)
        for repeat in range(12):
            train=rng.choice(len(x),int(.8*len(x)),replace=False)
            mm=fit(x[train],repeat);variants.append(dict(cluster=k,test='80percent_refit',value=str(repeat),ARI=adjusted_rand_score(lab,mm.predict(x))))
        for q in range(4):
            train=(tt//750000)!=q
            mm=fit(x[train],q);variants.append(dict(cluster=k,test='leave_quarter_out',value=str(q+1),ARI=adjusted_rand_score(lab,mm.predict(x))))
        models.extend(variants)
        bic={str(j):float(fit(x,components=j).bic(x)) for j in [1,2,3,4]}
        save(OUT/f'c{k}-model.json',dict(method='Exploratory two-component full-covariance GMM on first six unwhitened PCA scores, scalar RMS normalization; seed 0, five initializations. Group A is larger. Not a validated split.',bic=bic,explained_variance=pca.explained_variance_ratio_,uncertain_posterior_below_09=int(sum(proba<.9)),min_ARI=min(v['ARI'] for v in variants)))
        # All events, not selected favorable snippets; stream complete calibrated windows.
        sums=np.zeros((2,201,512),'f8');qsums=np.zeros((2,4,201,512),'f8');counts=np.zeros((2,4),int)
        peakbase=int(cm[np.argmax(np.ptp(oldmeans[int(np.flatnonzero(oldids==k)[0]),80:141][:,cm],axis=0))])
        channels=cm[np.argsort(np.linalg.norm(pos[cm]-pos[peakbase],axis=1))[:12]]
        waves=np.full((len(tt),201,len(channels)),np.nan,dtype='f4')
        valid=(tt>=100)&(tt<n-100)
        for start in range(0,len(tt),24):
            jj=np.arange(start,min(start+24,len(tt)));jj=jj[valid[jj]]
            w=np.asarray(raw[tt[jj,None]+np.arange(-100,101)],dtype='f4')*np.float32(-.6103515625)
            w-=np.median(w[:,:70],axis=1)[:,None,:];waves[jj]=w[:,:,channels]
            for g in [0,1]:
                for q in range(4):
                    mask=(lab[jj]==g)&(tt[jj]//750000==q)
                    sums[g]+=w[mask].sum(0,dtype='f8');qsums[g,q]+=w[mask].sum(0,dtype='f8');counts[g,q]+=sum(mask)
        means=sums/counts.sum(1)[:,None,None]
        qmeans=np.divide(qsums,counts[:,:,None,None],out=np.full_like(qsums,np.nan),where=counts[:,:,None,None]>0)
        np.savez_compressed(OUT/f'c{k}-evidence.npz',indices=ii,times=tt,group=lab,posterior=proba,projection=z,channels=channels,source_ids=srcids,positions=pos,means=means,quarter_means=qmeans,waves=waves,valid=valid,pca_center=pca.mean_,pca_components=pca.components_)
        for i,g,prob in zip(ii,lab,proba): assignments.append(dict(parent_cluster=k,event_index=int(i),sample=int(times[i]),provisional_group='AB'[g],posterior=float(prob)))
        group_rows=[]
        for g in [0,1]:
            gt=tt[lab==g];m=means[g];peak=int(cm[np.argmax(np.ptp(m[80:141][:,cm],axis=0))]);R,Q,label=criteria(gt,FS)
            qm=[correlation(qmeans[g,q,80:141][:,channels],m[80:141][:,channels]) if counts[g,q]>1 else None for q in range(4)]
            flags=np.zeros(len(gt),bool)
            for _,a,b in guards[guards[:,0]==srcids[peak]]: flags|=(gt>=a)&(gt<b)
            r=dict(parent=k,group='AB'[g],events=len(gt),complete_events=int(counts[g].sum()),R=R,Q=Q,ks_rq_screen=label,short_1ms=int(sum(np.diff(gt)<FS*.001)),short_2ms=int(sum(np.diff(gt)<FS*.002)),peak_source=int(srcids[peak]),peak_binary=peak,peak_ptp_uv=float(np.ptp(m[80:141,peak])),quarter_counts=counts[g].tolist(),min_quarter_corr=min(v for v in qm if v is not None),peak_guard_events=int(sum(flags)),posterior_lt09=int(sum((lab==g)&(proba<.9))))
            group_rows.append(r);allrows.append(r)
            scores=[]
            for oid,om in zip(oldids,oldmeans):
                if oid==k or not np.isfinite(om).all():continue
                score=correlation(m[80:141][:,cm],om[80:141][:,cm]);scores.append((score,int(oid)))
            chosen=sorted(scores,reverse=True)[:3]
            if k==46 and 43 not in [oid for _,oid in chosen]:chosen.append((dict((oid,sc) for sc,oid in scores)[43],43))
            for score,oid in chosen:
                other=times[cl==oid];lags=cross_lags(gt,other,radius=101)
                competitors.append(dict(parent=k,group='AB'[g],competitor=oid,raw_mean_corr=score,cross_pairs_within2samples=int(sum(abs(lags)<=2)),cross_pairs_under2ms=int(sum(abs(lags)<FS*.002)),common_pc_channels=len(set(cm[pci[k]])&set(cm[pci[oid]]))))
        lags=cross_lags(tt[lab==0],tt[lab==1],radius=504)
        pairs.append(dict(parent=k,raw_mean_corr=correlation(means[0,80:141][:,cm],means[1,80:141][:,cm]),peak_distance_um=float(np.linalg.norm(pos[group_rows[0]['peak_binary']]-pos[group_rows[1]['peak_binary']])),cross_pairs_within2samples=int(sum(abs(lags)<=2)),cross_pairs_under2ms=int(sum(abs(lags)<FS*.002)),min_refit_ARI=min(v['ARI'] for v in variants),uncertain_assignment_count=int(sum(proba<.9))))
        fig,ax=plt.subplots(3,3,figsize=(17,13),layout='constrained');colors=['#1674b1','#e48022'];xx=np.arange(-100,101)/FS*1000
        for g in [0,1]:
            mask=lab==g;col=colors[g];name='AB'[g]
            ax[0,0].scatter(z[mask,0],z[mask,1],s=8,c=col,label=f'{name}: {sum(mask)}')
            for j,ch in enumerate(channels[:4]):ax[0,1].plot(xx[80:141],means[g,80:141,ch]+j*150,c=col,label=name if j==0 else None)
            ptp=np.ptp(means[g,80:141][:,cm],axis=0);ax[0,2].scatter(pos[cm,0]+g*8,pos[cm,1],s=2+100*ptp/max(ptp),c=col,alpha=.45,label=f'{name} src{group_rows[g]["peak_source"]}')
            amps=np.ptp(waves[mask,80:141,0],axis=1);ax[1,0].scatter(tt[mask]/FS,amps,s=6,c=col,label=name)
            ax[1,1].hist(acg(tt[mask])/FS*1000,bins=np.arange(-50,51,1),histtype='step',color=col,label=f'{name} R={group_rows[g]["R"]:.3g} Q={group_rows[g]["Q"]:.3g}')
            for q in range(4):ax[2,g].plot(xx[80:141],qmeans[g,q,80:141,channels[0]],label=f'Q{q+1}: {counts[g,q]}')
        ax[1,2].hist(lags/FS*1000,bins=np.arange(-50,51,1),color='#698888')
        ax[2,2].hist(proba,bins=20);ax[2,2].axvline(.9,c='red')
        titles=['Saved features: exploratory A/B','Raw means, 4 common electrodes (+150 uV)','Footprints: same geometry; B shifted 8 um for display','Raw PTP on common anchor vs time','Autocorrelograms (all pairs, self removed)','A/B cross-correlogram (all pairs; no chance correction)','A raw quarter means on common anchor','B raw quarter means on common anchor','GMM assignment confidence (not neuron probability)']
        for a,title in zip(ax.ravel(),titles):a.set_title(title,fontsize=10)
        for a in [ax[0,0],ax[0,1],ax[0,2],ax[1,0],ax[1,1],ax[2,0],ax[2,1]]:a.legend(fontsize=8)
        ax[0,0].set(xlabel='PC1',ylabel='PC2');ax[0,1].set(xlabel='ms',ylabel='input uV + offsets');ax[0,2].set(xlabel='x um',ylabel='y um');ax[1,0].set(xlabel='seconds',ylabel='PTP uV')
        for a in [ax[1,1],ax[1,2]]:a.set(xlabel='lag ms',ylabel='pair count')
        fig.suptitle(f'C{k}: exploratory partition, no adopted split. A/B waveform r={pairs[-1]["raw_mean_corr"]:.3f}; min refit ARI={pairs[-1]["min_refit_ARI"]:.3f}')
        fig.savefig(OUT/f'c{k}.png',dpi=120);plt.close(fig)
        print('DONE',k,group_rows,pairs[-1],flush=True)
    table(OUT/'subgroup-metrics.csv',allrows);table(OUT/'partition-stability.csv',models);table(OUT/'pair-metrics.csv',pairs);table(OUT/'competitors.csv',competitors);table(OUT/'provisional-membership.csv',assignments)
    assert len(assignments)==sum(np.isin(cl,TARGETS));assert len(set(r['event_index'] for r in assignments))==len(assignments)
    verify_manifest(RUN/'output-manifest.json')
    save(OUT/'validation.json',dict(state='passed',targets=TARGETS,events=len(assignments),disjoint_complete_partitions=True,original_run_manifest_verified_before_after=True,script_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),no_adoption=True))

if __name__=='__main__':
    with threadpool_limits(limits=2):main()
