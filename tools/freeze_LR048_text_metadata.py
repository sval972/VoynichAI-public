from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import dump,sha
from tools.research_checkpoint_helpers import registration_commit
paths=['data/metadata/LR048_preregistration.json','tools/fetch_LR048_primary_metadata.py','tools/freeze_LR048_text_metadata.py'];p=Path('data/metadata/LR048_text_metadata_freeze_v1.json');assert not p.exists();dump(p,dict(frozen_utc=datetime.now(timezone.utc).isoformat(),bindings={v:sha(v) for v in paths},endpoints=[dict(name='zenodo_15030337',url='https://zenodo.org/api/records/15030337'),dict(name='pypi_kraken_6_0_0',url='https://pypi.org/pypi/kraken/6.0.0/json')],version_selection_reason='Official6.0.0documentation legacyCoreMLroute noted; metadata probe only, not runtime compatibility assertion',ordinary_GET_requests=2,timeout_seconds_each=20,maximum_bytes_each=1048576,no_redirects_or_retries=True,no_model_weights_or_package_binary_downloads=True));registration_commit('LR048_METADATA_V1',paths+[p.as_posix()],'Freeze two exact primary metadata GETs and Kraken6.0.0 candidate readiness without installation');print('LR048 metadata endpoints frozen')
