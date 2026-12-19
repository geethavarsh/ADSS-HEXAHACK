import unittest
import numpy as np
from evaluate_metrics import snr
class TestSNR(unittest.TestCase):
    def test_known_ratio(self):
        self.assertAlmostEqual(snr(np.ones(100),np.zeros(100)),0)
    def test_improvement(self):
        x=np.ones(100)
        self.assertAlmostEqual(snr(x,x+0.5)-snr(x,x+1),6.020599913,places=6)
    def test_silent_reference(self):
        with self.assertRaises(ValueError): snr(np.zeros(10),np.ones(10))
if __name__=='__main__': unittest.main()
