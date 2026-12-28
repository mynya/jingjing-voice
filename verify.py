from pathlib import Path
import hashlib
import numpy as np
import soundfile as sf
from safetensors.torch import load_file

root=Path(__file__).resolve().parent
for line in (root/'SHA256SUMS').read_text().splitlines():
    digest,name=line.split('  ',1)
    f=root/name
    if hashlib.sha256(f.read_bytes()).hexdigest()!=digest:
        raise RuntimeError(name)
    if name.endswith('.wav'):
        y,sr=sf.read(f)
        max_sec=30 if name.startswith('samples/') else 15
        assert np.isfinite(y).all() and y.std()>.001 and 1<len(y)/sr<max_sec
    elif name.endswith('.safetensors'):
        assert all(v.isfinite().all() for v in load_file(str(f)).values())
    elif name.endswith('.npy'):
        y=np.load(f,allow_pickle=False)
        assert y.shape==(510,256) and np.isfinite(y).all()
print('OK')
