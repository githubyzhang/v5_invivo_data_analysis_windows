"""Full-array equality/sign regression after the corrected production sort."""
from pathlib import Path
import json,numpy as np
R=Path(__file__).resolve().parents[1];A=R/'results/extra4_shank0/n2-native-10080-01/kilosort4';B=R/'results/extra4_shank0/n2p-signed-scale-01/kilosort4';O=R/'results/extra4_shank0/n2p-exact-validation01.json'
assert not O.exists();equal=[];negative=[]
for name in ['spike_times','spike_clusters','spike_templates','amplitudes','channel_map','channel_positions','pc_feature_ind','whitening_mat','whitening_mat_inv','similar_templates']:
 x=np.load(A/(name+'.npy'));y=np.load(B/(name+'.npy'));assert np.array_equal(x,y),name;equal.append(name)
for name in ['templates','pc_features']:
 assert np.array_equal(-np.load(A/(name+'.npy')),np.load(B/(name+'.npy'))),name;negative.append(name)
# Complete saved preprocessing, not just selected windows. Negation compared in int16 representation.
a=np.memmap(A/'temp_wh.dat',dtype='<i2',mode='r',shape=(3000000,512));b=np.memmap(B/'temp_wh.dat',dtype='<i2',mode='r',shape=a.shape)
for start in range(0,len(a),60000):assert np.array_equal(-a[start:start+60000],b[start:start+60000]),start
assert (A/'cluster_KSLabel.tsv').read_bytes()==(B/'cluster_KSLabel.tsv').read_bytes()
# The earlier Bombcell polarity-aligned input template is exactly the new real-sort export.
c=R/'results/extra4_shank0/n2-bombcell02/input-sort-copy';same_bc=[]
for name in ['templates','spike_times','spike_clusters','amplitudes','channel_map','channel_positions','whitening_mat_inv']:
 assert np.array_equal(np.load(c/(name+'.npy')),np.load(B/(name+'.npy'))),name;same_bc.append(name)
v=dict(state='passed',exact_equal_arrays=equal,exact_negated_arrays=negative,automated_labels_byte_identical=True,all_1536000000_saved_values_sign_reversed=True,bombcell_aligned_input_equal_arrays=same_bc,interpretation='For this paired rerun, detected events, cluster identities, amplitudes and automated labels are unchanged. Templates, PC coordinates and saved preprocessing reverse sign. No claim of invariance for other recordings.')
O.write_text(json.dumps(v,indent=2)+'\n',encoding='utf-8');print(v)
