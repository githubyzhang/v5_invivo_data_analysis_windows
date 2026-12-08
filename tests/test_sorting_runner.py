import copy
from pathlib import Path
import sys
import unittest
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from shank_input import ROOT,probe
from run_sorting import validate_geometry,validate_native,prepare,read


class RunnerTests(unittest.TestCase):
    def test_package_source_order_geometry_all_shanks(self):
        for s in range(4):
            path=ROOT/('configs/pilot01/geometry/channel_map.csv' if s==0 else f'data/w14-extra4-inputs01/channel_map_shank{s}.csv')
            mapping=np.genfromtxt(path,delimiter=',',names=True,dtype=int)
            order=np.argsort(mapping['original_channel_id']);mapping=mapping[order].copy()
            mapping['binary_channel']=np.arange(512);mapping['x_um']+=350*s
            geometry=read(ROOT/f'data/conversion-v2-extra4-01/kilosort-int16/shank-{s+1}.probe.json')
            c=dict(binary_channels=512,shank_zero_based=s,excluded_binary_channels=[481] if s==0 else [],channel_order='package_source_ascending')
            validate_geometry(c,geometry,mapping)
            swapped=mapping.copy();swapped['original_channel_id'][[0,1]]=swapped['original_channel_id'][[1,0]]
            with self.assertRaises(AssertionError):validate_geometry(c,geometry,swapped)
            wrong=copy.deepcopy(geometry);wrong['xc'][0]+=30
            with self.assertRaises(AssertionError):validate_geometry(c,wrong,mapping)

    def test_native_calibration_and_exclusion_rejection(self):
        c=read(ROOT/'configs/extra4_shank0_cp2_native.proposed.json');geometry=read(ROOT/c['probe_path'])
        mapping=np.genfromtxt(ROOT/c['mapping_path'],delimiter=',',names=True,dtype=int)
        settings=copy.deepcopy(read(ROOT/c['settings_reference'])['settings']);settings.update(c['settings_overrides'])
        validate_native(c,geometry,mapping,settings)
        for key,value in [('invert_sign',False),('excluded_source_channels',[248]),('excluded_binary_channels',[248]),('channel_order','historical_spatial')]:
            bad=copy.deepcopy(c);bad[key]=value
            with self.assertRaises(ValueError):validate_native(bad,geometry,mapping,settings)
        for key,value in [('scale',1000000),('scale',-.6103515625),('shift',1)]:
            bad=copy.deepcopy(settings);bad[key]=value
            with self.assertRaises(ValueError):validate_native(c,geometry,mapping,bad)
        with self.assertRaises(ValueError):prepare(ROOT/'configs/extra4_shank0_cp2_native.proposed.json')

    def test_reference_and_each_shank_geometry(self):
        for s in range(4):
            path=ROOT/('configs/pilot01/geometry/channel_map.csv' if s==0 else f'data/w14-extra4-inputs01/channel_map_shank{s}.csv')
            mapping=np.genfromtxt(path,delimiter=',',names=True,dtype=int)
            c=dict(binary_channels=512,shank_zero_based=s,excluded_binary_channels=[248] if s==0 else [])
            active=validate_geometry(c,probe(s),mapping)
            np.testing.assert_array_equal(active,np.delete(np.arange(512),c['excluded_binary_channels']))
            broken=copy.deepcopy(probe(s));broken['kcoords']=[s+1]*512
            with self.assertRaises(AssertionError):validate_geometry(c,broken,mapping)
            swapped=mapping.copy();swapped['original_channel_id'][[0,1]]=swapped['original_channel_id'][[1,0]]
            with self.assertRaises(AssertionError):validate_geometry(c,probe(s),swapped)
            c['excluded_binary_channels']=[512]
            with self.assertRaises(ValueError):validate_geometry(c,probe(s),mapping)

    def test_w15a_contract_does_not_inherit_exclusion(self):
        c=read(ROOT/'configs/extra4_shank1_w15a.json');old=read(ROOT/c['settings_reference'])
        self.assertEqual(c['excluded_binary_channels'],[])
        self.assertEqual(c['settings_overrides'],{})
        self.assertEqual(old['settings']['fs'],c['nominal_fs_hz'])
        self.assertEqual(c['shank_zero_based'],1)
        self.assertEqual(c['expected_versions'],old['versions'])


if __name__=='__main__':unittest.main()
