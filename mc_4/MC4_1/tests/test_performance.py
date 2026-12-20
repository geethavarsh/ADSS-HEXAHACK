import sys, unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'source_code'))
from performance_test import evaluate
class TestPerformance(unittest.TestCase):
    def test_threshold(self):
        self.assertTrue(evaluate([dict(audio_ms=10,processing_ms=5,latency_ms=40)])['target_met'])
        self.assertFalse(evaluate([dict(audio_ms=10,processing_ms=10,latency_ms=41)])['target_met'])
    def test_empty(self):
        with self.assertRaises(ValueError): evaluate([])
