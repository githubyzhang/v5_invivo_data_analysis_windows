"""Runtime guard for native ADC input calibrated with signed scale."""
from contextlib import contextmanager
from unittest.mock import patch
import numpy as np
from kilosort import io

@contextmanager
def guard_native_readers(records):
    original = io.BinaryFiltered
    class CheckedReader(original):
        def __init__(self,*args,**kwargs):
            super().__init__(*args,**kwargs)
            if self.scale != -0.6103515625 or self.invert_sign or self.shift is not None:
                raise ValueError('Native production requires signed scale -0.6103515625, invert_sign=False, shift=None at EVERY reader stage')
            records.append(dict(scale=float(self.scale),invert_sign=bool(self.invert_sign),shift=self.shift,has_whitening=self.whiten_mat is not None,has_drift=self.dshift is not None))
    with patch.object(io,'BinaryFiltered',CheckedReader):
        yield
