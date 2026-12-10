"""Release gates: interval edges, malformed policies and explicit acceptance identity."""
import sys
from pathlib import Path
import unittest
from unittest.mock import patch
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from build_native_release import retained_intervals,membership,release_identity


class ReleaseContractTests(unittest.TestCase):
    def test_half_open_edges_and_adjacent_exclusions(self):
        policy={'retained_half_open_samples':[2,12],'additional_excluded_intervals':[[4,6],[6,8],[10,12]]}
        intervals=retained_intervals(policy,14)
        self.assertEqual(intervals,[[2,4],[8,10]])
        np.testing.assert_array_equal(np.flatnonzero(membership(np.arange(14),intervals)),[2,3,8,9])

    def test_reject_overlap_out_of_bounds_and_unsorted(self):
        for gaps in [[[3,6],[5,8]],[[0,3]],[[9,13]],[[8,9],[4,5]],[[4,4]]]:
            with self.subTest(gaps=gaps),self.assertRaises(ValueError):
                retained_intervals({'retained_half_open_samples':[2,12],'additional_excluded_intervals':gaps},14)

    def test_proposal_is_not_acceptance(self):
        a={'state':'pending','run_id':'run','accepted_cluster_ids':[1],'assignment_edits':False}
        ledger={'run_id':'run','decisions':[{'cluster_id':1,'decision':'propose_putative'}]}
        with self.assertRaises(ValueError):release_identity(a,ledger,'run')

    def test_wrong_run_extra_candidate_and_assignment_edit_rejected(self):
        ledger={'run_id':'run','decisions':[{'cluster_id':1,'decision':'propose_putative'}]}
        for patch_value in [{'run_id':'other'},{'accepted_cluster_ids':[1,2]},{'accepted_cluster_ids':[1,1]},{'assignment_edits':True}]:
            a={'state':'user_accepted','run_id':'run','accepted_cluster_ids':[1],'assignment_edits':False,**patch_value}
            with self.subTest(change=patch_value),self.assertRaises(ValueError):release_identity(a,ledger,'run')

    def test_accepted_proposal_hash_must_match(self):
        a={'state':'user_accepted','run_id':'run','accepted_cluster_ids':[1],'assignment_edits':False,'proposal':'configs/test.json','proposal_sha256':'expected'}
        ledger={'run_id':'run','decisions':[{'cluster_id':1,'decision':'propose_putative'}]}
        with patch('build_native_release.sha',return_value='changed'),self.assertRaises(ValueError):release_identity(a,ledger,'run')


if __name__=='__main__':unittest.main()
