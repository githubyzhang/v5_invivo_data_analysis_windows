"""Regression checks for the actual installed post-drift constructor path."""
import sys,unittest,importlib,copy
from pathlib import Path
from unittest.mock import patch
import numpy as np,torch
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R/'scripts'))
from native_signed_reader import guard_native_readers
from kilosort import io
class SignedReaderTests(unittest.TestCase):
 def setUp(self):
  self.ops=io.load_ops(R/'results/extra4_shank0/n2-native-10080-01/kilosort4/ops.npy',device=torch.device('cpu'))
  self.ops['invert_sign']=False;self.ops['scale']=-.6103515625;self.ops['settings']['scale']=-.6103515625
 def test_real_post_drift_constructor_preserves_signed_scale(self):
  rk=importlib.import_module('kilosort.run_kilosort');seen=[]
  with guard_native_readers(seen),patch.object(rk.datashift,'run',lambda ops,bfile,**kw:(ops,None)):
   _,b,_=rk.compute_drift_correction(self.ops,torch.device('cpu'))
  self.assertEqual(len(seen),2);self.assertTrue(seen[-1]['has_drift']);self.assertEqual(b.scale,-.6103515625);self.assertFalse(b.invert_sign)
 def test_guard_rejects_old_positive_scale_even_if_inverted(self):
  with guard_native_readers([]),self.assertRaises(ValueError):
   io.BinaryFiltered(self.ops['filename'],512,dtype='int16',device=torch.device('cpu'),scale=.6103515625,invert_sign=True)
 def test_guard_rejects_double_inversion(self):
  with guard_native_readers([]),self.assertRaises(ValueError):
   io.BinaryFiltered(self.ops['filename'],512,dtype='int16',device=torch.device('cpu'),scale=-.6103515625,invert_sign=True)
 def test_all_adc_codes_signed_calibration_and_centering(self):
  raw=np.tile(np.arange(4096,dtype='int16')[:,None],(1,2))
  with guard_native_readers([]):b=io.BinaryFiltered('in-memory',2,dtype='int16',device=torch.device('cpu'),scale=-.6103515625,invert_sign=False,do_CAR=False,file_object=raw)
  actual=b[:].cpu().numpy();expected=raw.T.astype('f4')*np.float32(-.6103515625);expected-=expected.mean(1,keepdims=True)
  np.testing.assert_allclose(actual,expected,atol=.001,rtol=0);self.assertTrue(np.all(np.diff(actual,axis=1)<0))
if __name__=='__main__':unittest.main()
