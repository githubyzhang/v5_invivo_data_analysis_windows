import sys,unittest,copy
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from native_production import *

class ProductionTests(unittest.TestCase):
    def test_clock_and_calibration_reject_historical_defaults(self):
        c=dict(data_dtype='int16',channel_order='package_source_ascending',nominal_fs_hz=10080,physical_fs_hz=10080,invert_sign=True)
        s=dict(fs=10080,scale=.6103515625,shift=None);validate_contract(c,s)
        for key,val in [('nominal_fs_hz',10000),('physical_fs_hz',10000),('invert_sign',False),('data_dtype','float32')]:
            bad=copy.deepcopy(c);bad[key]=val
            with self.assertRaises(ValueError):validate_contract(bad,s)
        bad=dict(s,fs=10000)
        with self.assertRaises(ValueError):validate_contract(c,bad)

    def test_duration_final_bin_and_subsample_isi_threshold(self):
        edges=second_edges(3000000)
        self.assertEqual(edges[-1],3000000);self.assertEqual(np.diff(edges)[-1],6240)
        self.assertAlmostEqual(float(seconds(3000000)),297.619047619)
        self.assertAlmostEqual(rate(10,6240),16.1538461538)
        # At 10080 Hz, 20 samples is below 2ms; 21 is not.
        np.testing.assert_array_equal(short_isi([0,20,41],2),[True,False])

    def test_native_waveforms_sign_channels_and_boundaries(self):
        raw=np.zeros((400,3),dtype=np.int16);raw[150,2]=4095
        tt,w=waveforms(raw,[0,150,300],[2,0])
        np.testing.assert_array_equal(tt,[150]);self.assertEqual(w.shape,(1,201,2))
        self.assertAlmostEqual(float(w[0,100,0]),-4095*.6103515625)
        self.assertEqual(w[0,100,1],0)

    def test_guard_union_no_double_count(self):
        np.testing.assert_array_equal(padded_intervals([[0,10],[12,20],[99,100]],100,2),[[0,22],[97,100]])

if __name__=='__main__':unittest.main()
