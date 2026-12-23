from pathlib import Path
from datetime import datetime,timezone
import sys,platform,json
import numpy,PIL
p=Path('results/E165/v1/runtime_environment.json');assert not p.exists();p.write_text(json.dumps(dict(recorded_utc=datetime.now(timezone.utc).isoformat(),Python=sys.version,executable=sys.executable,NumPy=numpy.__version__,Pillow=PIL.__version__,platform=platform.platform(),CPU_only=True,new_environment_created=False,training_threads={'OPENBLAS_NUM_THREADS':'1','OMP_NUM_THREADS':'1'},note='Recorded while inference continues; scorer and trainer use the same primary runtime executable.'),indent=2)+'\n',encoding='utf-8')
