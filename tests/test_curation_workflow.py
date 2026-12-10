"""Regression safeguards for mutable judgment records and immutable run contracts."""
import copy,sys,tempfile,unittest
from unittest.mock import patch
import numpy as np
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from curation_workflow.core import validate_ledger,signed_contract,freeze_check,compare_tables,local,fresh,sort_destination,validate_evidence_identity

class Contracts(unittest.TestCase):
    def test_sort_destination_mismatch(self):
        with patch('curation_workflow.core.read',return_value={'output_path':'results/other'}):
            with self.assertRaisesRegex(ValueError,'destination'):
                sort_destination({'sort_config':'configs/example.json','run':'results/intended'})
    def test_evidence_wrong_counts_and_order(self):
        rows=[dict(cluster=0,events=12),dict(cluster=1,events=3)]
        validate_evidence_identity(rows,[0,1],[12,3],[0,1])
        with self.assertRaises(ValueError):validate_evidence_identity(rows,[0,1],[11,4],[0,1])
        with self.assertRaises(ValueError):validate_evidence_identity(rows,[0,1],[12,3],[1,0])
    def test_zero_correlation_ranks_above_negative(self):
        from curation_workflow.evidence import pair_rank
        rows=[dict(a=0,b=1,raw_correlation=-.1),dict(a=0,b=2,raw_correlation=0.)]
        self.assertEqual(sorted(rows,key=pair_rank)[0]['b'],2)
    def test_constant_centered_waveform_is_unavailable(self):
        from curation_workflow.evidence import correlation
        from curation_workflow.gates import corr
        a=np.tile([1.,2.],(61,1))
        self.assertIsNone(correlation(a,a));self.assertIsNone(corr(a,a))
    def setUp(self):
        self.ledger=dict(schema='manual-decision-ledger-v1',run_id='run',protocol='v1',decisions=[dict(cluster_id=0,events=10,decision='hold',reason='Insufficient isolation evidence',reviewer='Reviewer',internal_structure_review=False)])
    def test_valid_hold(self): validate_ledger(self.ledger,'run',{0:10})
    def test_duplicate_id(self):
        self.ledger['decisions']*=2
        with self.assertRaises(ValueError):validate_ledger(self.ledger,'run',{0:10})
    def test_wrong_run(self):
        with self.assertRaises(ValueError):validate_ledger(self.ledger,'different',{0:10})
    def test_missing_cluster(self):
        with self.assertRaises(ValueError):validate_ledger(self.ledger,'run',{0:10,1:20})
    def test_wrong_event_count(self):
        with self.assertRaises(ValueError):validate_ledger(self.ledger,'run',{0:11})
    def test_reason_required(self):
        self.ledger['decisions'][0]['reason']=''
        with self.assertRaises(ValueError):validate_ledger(self.ledger,'run',{0:10})
    def test_cannot_self_accept(self):
        self.ledger['decisions'][0]['decision']='accepted'
        with self.assertRaises(ValueError):validate_ledger(self.ledger,'run',{0:10})
    def test_observation_is_not_string(self):
        self.ledger['decisions'][0]['internal_structure_review']='False'
        with self.assertRaises(ValueError):validate_ledger(self.ledger,'run',{0:10})
    def test_freeze(self): freeze_check()
    def test_escape(self):
        with self.assertRaises(ValueError):local('../outside')
    def test_no_overwrite(self):
        with self.assertRaises(ValueError):fresh('results')
    def test_reader_guard(self):
        cfg=dict(polarity_contract='signed-scale-v1',invert_sign=False,physical_fs_hz=10080,binary_channels=512)
        contract=dict(settings=dict(scale=-.6103515625,fs=10080))
        receipt=dict(readers=[dict(scale=-.6103515625,invert_sign=False,shift=None,has_drift=True) for _ in range(3)])
        signed_contract(cfg,contract,receipt)
        for key,value in [('scale',.6103515625),('invert_sign',True),('shift',0)]:
            bad=copy.deepcopy(receipt);bad['readers'][-1][key]=value
            with self.assertRaises(ValueError):signed_contract(cfg,contract,bad)
    def test_numeric_regression_not_just_labels(self):
        with tempfile.TemporaryDirectory() as d:
            a,b=Path(d)/'a.csv',Path(d)/'b.csv';a.write_text('R,Q\n0.1,nan\n');b.write_text('R,Q\n0.1000000001,nan\n')
            self.assertEqual(compare_tables(a,b),2)
            b.write_text('R,Q\n0.2,nan\n')
            with self.assertRaises(ValueError):compare_tables(a,b)

if __name__=='__main__':unittest.main()
