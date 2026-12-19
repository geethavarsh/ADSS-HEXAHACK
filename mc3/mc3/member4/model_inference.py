import os, importlib
import numpy as np
# Existing DFN3 adapter must expose process(frame) and preserve model state.
_adapter=None
def process(frame):
    global _adapter
    if _adapter is None: _adapter=importlib.import_module(os.environ['DFN_ADAPTER'])
    x=np.asarray(frame,dtype=np.float32)
    if x.shape!=(512,): raise ValueError('Expected 512 samples')
    y=np.asarray(_adapter.process(x),dtype=np.float32)
    if y.shape!=x.shape or not np.isfinite(y).all(): raise ValueError('Invalid model output')
    return y
