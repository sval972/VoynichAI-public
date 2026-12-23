from pathlib import Path
from datetime import datetime,timezone
import sys,time
import numpy as np
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from src.imaging.verified_checkpoint_io import verified_npz
O=Path('cache/E162_checkpoint_io_probe');O.mkdir(exist_ok=False);source='results/E162/v1/checkpoints/round_420.npz';z=np.load(source);a={k:z[k].copy() for k in z.files};rows=[];t=time.perf_counter()
for i in range(16):
 p=O/f'probe_{i:02d}.npz';r=verified_npz(p,a);rows.append(dict(path=p.as_posix(),**r));assert sha(p)==r['sha256']
dump(Path('results/E162/v1/checkpoint_io_probe.json'),dict(status='pass',created_utc=datetime.now(timezone.utc).isoformat(),source=source,source_sha256=sha(source),roundtrip_archives=rows,seconds=time.perf_counter()-t,cause_of_original_failure='unknown',source_weights_changed=False));print(dict(probes=16,bytes=sum(q['bytes'] for q in rows),seconds=time.perf_counter()-t))
