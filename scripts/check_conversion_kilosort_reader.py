"""CPU reader/probe acceptance only; does not sort or alter exported data."""
from pathlib import Path
import json,importlib.metadata as md
import numpy as np,h5py,torch
from kilosort.io import BinaryRWFile,load_probe
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'results/extra4/conversion-v2-audit01'
def main():
    checks=[]
    folders=[OUT/'synthetic'/p for p in ['vitro','vivo','single','split']]
    real=ROOT/'data/conversion-v2-extra4-01/kilosort-int16'
    if (real/'export.json').exists() and json.loads((real/'export.json').read_text())['export_complete']:folders.append(real)
    for folder in folders:
        meta=json.loads((folder/'export.json').read_text());contract=meta['contract'];assert meta['export_complete']
        with h5py.File(contract['source'],'r') as f:
            n=f['signals'].shape[1]
            for bundle in contract['bundles']:
                channels=bundle['source_channel_indices'];probe=load_probe(folder/(bundle['name']+'.probe.json'))
                np.testing.assert_array_equal(probe['chanMap'],np.arange(len(channels)))
                for key in ['xc','yc','kcoords']:np.testing.assert_array_equal(probe[key],bundle['probe'][key])
                reader=BinaryRWFile(folder/(bundle['name']+'.bin'),n_chan_bin=len(channels),fs=contract['fs'],dtype='int16',device=torch.device('cpu'))
                for start in [0,n//2,n-31]:
                    expected=f['signals'][channels,start:start+31].T
                    np.testing.assert_array_equal(reader[start:start+31],expected)
                checks.append(dict(folder=folder.relative_to(ROOT).as_posix(),bundle=bundle['name'],channels=len(channels),samples=n,reader_dtype='int16',probe_loaded=True,three_windows_exact=True))
                del reader
    path=OUT/('kilosort-reader-full.json' if real in folders else 'kilosort-reader-synthetic.json');assert not path.exists()
    path.write_text(json.dumps(dict(kilosort=md.version('kilosort'),device='cpu',sorting_performed=False,checks=checks),indent=2));print('Kilosort CPU reader passed',len(checks),'bundles')
if __name__=='__main__':main()
