from pathlib import Path
from datetime import datetime,timezone
import sys,json,platform
import numpy as np
import PIL
p=Path('results/E161/v1/runtime_environment.json');assert not p.exists();p.write_text(json.dumps(dict(recorded_utc=datetime.now(timezone.utc).isoformat(),recorded_after_execution=True,python=sys.version,numpy=np.__version__,Pillow=PIL.__version__,platform=platform.platform(),machine=platform.machine(),OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',float_dtype='float64',purpose='local reproducibility record; no cross-runtime identity claim'),indent=2)+'\n')
print(sys.version.split()[0],np.__version__,PIL.__version__)
