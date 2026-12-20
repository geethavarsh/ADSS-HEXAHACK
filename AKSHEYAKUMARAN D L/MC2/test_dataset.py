import unittest
import numpy as np
from dataset_preparation import mix,split
import random
class TestDataset(unittest.TestCase):
    def test_snr(self):
        r=np.random.default_rng(42)
        for target in (-5,0,5,10):
            s,n,y=mix(r.normal(size=1000),r.normal(size=1000),target)
            self.assertAlmostEqual(10*np.log10(np.mean(s*s)/np.mean(n*n)),target,places=6)
            np.testing.assert_allclose(s+n,y)
            self.assertLessEqual(np.max(np.abs(y)),.990001)
    def test_split(self):
        parts=split(list(range(20)),random.Random(42)); all_items=sum(parts.values(),[])
        self.assertEqual(len(set(all_items)),20)
        self.assertTrue(all(parts.values()))
if __name__=='__main__': unittest.main()
