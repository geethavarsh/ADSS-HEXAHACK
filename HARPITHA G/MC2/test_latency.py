import unittest
import numpy as np
from latency_test import delay_ms
from realtime_pipeline import identity
class Tests(unittest.TestCase):
    def test_known_delay(self):
        a = np.random.default_rng(1).normal(size=4800)
        b = np.r_[np.zeros(960), a[:-960]]
        self.assertAlmostEqual(delay_ms(a,b,48000),20)
    def test_identity(self):
        a = np.array([.1,-.2]); np.testing.assert_array_equal(identity(a),a)
if __name__ == '__main__': unittest.main()
