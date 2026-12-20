import runpy
from pathlib import Path

def test_bidirectional_encrypted_transport():
    script = Path(__file__).resolve().parents[1] / "transport_test.py"
    runpy.run_path(str(script), run_name="__main__")
