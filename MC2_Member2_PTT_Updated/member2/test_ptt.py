import unittest
import numpy as np
from ptt_client import route

class RoutingTests(unittest.TestCase):
    def test_muted(self):
        np.testing.assert_array_equal(route(np.ones(4), np.zeros(4), False, True), np.zeros(4))
    def test_bypass(self):
        np.testing.assert_array_equal(route(np.ones(4), np.zeros(4), True, False), np.ones(4))
    def test_enhanced(self):
        np.testing.assert_array_equal(route(np.ones(4), np.full(4, .5), True, True), np.full(4, .5))
if __name__ == '__main__': unittest.main()
