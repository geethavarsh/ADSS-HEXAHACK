import sys, unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'source_code'))
from model_benchmark import benchmark
class TestBenchmark(unittest.TestCase):
    def test_frames(self):
        r=benchmark(lambda frame: frame, [[0]*512]*3)
        self.assertEqual(r['frames'],3); self.assertGreaterEqual(r['rtf'],0)
    def test_empty(self):
        with self.assertRaises(ValueError): benchmark(lambda x:x,[])
