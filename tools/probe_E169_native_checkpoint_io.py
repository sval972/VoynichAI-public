from pathlib import Path
from datetime import datetime,timezone
import sys,numpy as np
sys.path.insert(0,str(Path.cwd()))
from src.imaging.native_checkpoint_io import native_verified_npz
from tools.run_positional_inventory import load,dump,sha
p=Path('results/E169/v1/checkpoints/round_140.npz');expected=load('results/E169/v1/checkpoint_manifest.json')[-1]['sha256'];assert sha(p)==expected;archive=np.load(p,allow_pickle=False);arrays={k:archive[k].copy() for k in archive.files};O=Path('cache/E169_native_checkpoint_probe');assert not O.exists();O.mkdir(parents=True);rows=[]
for i in range(8):
 q=O/f'probe_{i:02d}.npz';result=native_verified_npz(q,arrays)
 with np.load(q,allow_pickle=False) as a:assert set(a.files)==set(arrays) and all(np.array_equal(a[k],arrays[k]) for k in arrays)
 rows.append(dict(path=q.as_posix(),**result,original_serialized_sha_match=sha(q)==expected))
dump(Path('results/E169/v1/native_checkpoint_probe.json'),dict(created_utc=datetime.now(timezone.utc).isoformat(),status='pass',source_checkpoint=p.as_posix(),source_sha256=expected,probes=rows,bytes=sum(z['bytes'] for z in rows),no_overwrites_or_retries=True,filesystem_health_certified=False,fsync_failure_cause='unknown'));print(dict(status='pass',probes=len(rows),bytes=sum(z['bytes'] for z in rows),all_original_serialized_hashes_match=all(z['original_serialized_sha_match'] for z in rows)))
