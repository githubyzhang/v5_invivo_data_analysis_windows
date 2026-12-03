"""Read-only full extra_4 plateau/rail audit. Outputs are diagnostics, not clipping labels."""
import csv, hashlib, json, sys, time
from pathlib import Path
import numpy as np
ROOT=Path(r'C:\Projects\invivo_extracellular_data_analysis')
sys.path.insert(0,str(ROOT/'scripts'))
from shank_input import channel_ids
OUT=Path(sys.argv[1]); OUT.mkdir(parents=True,exist_ok=False)
N=3000000
ids=channel_ids()
levels=np.arange(65536,dtype=np.uint16).view(np.float16).astype(np.float32)
hist=np.zeros((2048,65536),dtype=np.uint32)
agg={k:np.zeros((3,65536),dtype=np.int64) for k in (2,3,5,10)}
rows=[]; examples=[]; provenance=[]
def savecsv(name,rows):
 if not rows:return
 with (OUT/name).open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
meta=json.loads((ROOT/'configs/extra4_remaining_shanks_w14.proposed.json').read_text())
expected={0:'11cd033eb0bda858f7598123a795f198078cc227d98d92543e8ea88f9e12eff0'}
for r in meta['shanks'] if 'shanks' in meta else []:expected[r['shank_zero_based']]=r['sha256']
for s in range(4):
 p=ROOT/('data/extra4_shank0_float32.bin' if s==0 else f'data/w14-extra4-inputs01/extra4_shank{s}_float32.bin')
 assert p.stat().st_size==N*512*4
 before=sha(p)
 # Remaining-shank hashes are also looked up recursively in the pinned metadata.
 def findhash(o):
  if isinstance(o,dict):
   if o.get('binary')==p.name:return o.get('sha256')
   for v in o.values():
    z=findhash(v)
    if z:return z
  if isinstance(o,list):
   for v in o:
    z=findhash(v)
    if z:return z
 exp=expected.get(s) or findhash(meta)
 assert exp and before==exp,(s,before,exp)
 raw=np.memmap(p,dtype='<f4',mode='r',shape=(N,512))
 data=np.array(raw.T,order='C');del raw
 print(f'Shank {s}: loaded, hash verified',flush=True)
 for b,x in enumerate(data):
  g=int(ids[s,b]); assert np.isfinite(x).all()
  half=x.astype(np.float16); assert np.array_equal(half.astype(np.float32),x)
  codes=half.view(np.uint16).copy();codes[x==0]=0
  h=np.bincount(codes,minlength=65536);hist[g]=h
  edges=np.r_[0,np.flatnonzero(x[1:]!=x[:-1])+1,N];lens=np.diff(edges);v=x[edges[:-1]];code=codes[edges[:-1]]
  neg=v<0; zero=v==0;pos=v>0
  mn=float(x.min());mx=float(x.max())
  row=dict(shank=s,binary_channel=b,global_channel=g,minimum=mn,maximum=mx,min_samples=int((x==mn).sum()),max_samples=int((x==mx).sum()),zero_samples=int((x==0).sum()),positive_samples=int((x>0).sum()),negative_samples=int((x<0).sum()),longest_negative_run=int(lens[neg].max()) if neg.any() else 0,longest_zero_run=int(lens[zero].max()) if zero.any() else 0)
  for k in agg:
   sel=lens>=k
   counts=np.bincount(code[sel],minlength=65536)
   samples=np.bincount(code[sel],weights=lens[sel],minlength=65536).astype(np.int64)
   agg[k][0]+=counts;agg[k][1]+=samples;agg[k][2]+=(counts>0)
   for nm,mask in [('negative',neg),('zero',zero),('positive',pos)]:
    keep=sel&mask;row[f'{nm}_runs_ge{k}']=int(keep.sum());row[f'{nm}_samples_ge{k}']=int(lens[keep].sum())
  # Exact minimum runs and occupancy near the observed minimum, descriptive only.
  row['longest_min_run']=int(lens[v==mn].max())
  row['within_1pct_range_of_min_samples']=int((x<=mn+.01*(mx-mn)).sum())
  ni=np.flatnonzero(neg&(lens>=2));ni=ni[np.argsort(lens[ni])[::-1]][:3]
  for i in ni:
   examples.append(dict(shank=s,binary_channel=b,global_channel=g,start_sample=int(edges[i]),stop_sample=int(edges[i+1]),samples=int(lens[i]),value=float(v[i]),at_channel_min=bool(v[i]==mn)))
  rows.append(row)
  if (b+1)%128==0:print(f'Shank {s}: {b+1}/512 channels scanned',flush=True)
 del data
 after=sha(p);assert before==after
 provenance.append(dict(shank=s,path=str(p),sha256=before,unchanged_after_scan=True))
 savecsv('channels.csv',rows);savecsv('negative_run_examples.csv',examples)
np.savez_compressed(OUT/'value_counts_by_global_channel.npz',counts=hist,values=levels)
for k,a in agg.items():
 vv=np.flatnonzero(a[0]);savecsv(f'plateau_values_ge{k}.csv',[dict(value=float(levels[i]),runs=int(a[0,i]),samples=int(a[1,i]),channels=int(a[2,i])) for i in vv])
nonzero_min=[r for r in rows if r['minimum']<0]
mins={}
for r in nonzero_min:mins.setdefault(r['minimum'],[]).append(r)
savecsv('shared_channel_minima.csv',[dict(value=v,channels=len(rr),global_channels=';'.join(str(r['global_channel']) for r in rr),total_samples_at_min=sum(r['min_samples'] for r in rr),max_min_run=max(r['longest_min_run'] for r in rr)) for v,rr in sorted(mins.items(),key=lambda kv:-len(kv[1]))])
summary=dict(total_channels=len(rows),samples_per_channel=N,total_values=len(rows)*N,nominal_fs=10000,physical_fs=10080,positive_samples=sum(r['positive_samples'] for r in rows),zero_samples=sum(r['zero_samples'] for r in rows),unique_channel_minima=len(mins),global_minimum=min(r['minimum'] for r in rows),largest_channel_minimum=max(r['minimum'] for r in rows),channels_with_negative_ge10=sum(r['negative_runs_ge10']>0 for r in rows),negative_ge10_runs=sum(r['negative_runs_ge10'] for r in rows),negative_ge10_samples=sum(r['negative_samples_ge10'] for r in rows),maximum_negative_run=max(r['longest_negative_run'] for r in rows),negative_ge10_values=[dict(value=float(levels[i]),runs=int(agg[10][0,i]),samples=int(agg[10][1,i]),channels=int(agg[10][2,i])) for i in np.flatnonzero((levels<0)&(agg[10][0]>0))],provenance=provenance,interpretation='Exact plateaus and endpoint occupancy are diagnostics; no artifact labels or masks adopted. Float16 quantization limits exact-value interpretation.')
(OUT/'summary.json').write_text(json.dumps(summary,indent=2))
print(json.dumps({k:v for k,v in summary.items() if k not in ('provenance','negative_ge10_values')},indent=2),flush=True)

