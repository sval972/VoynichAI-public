from pathlib import Path
from datetime import datetime,timezone
import sys,ast
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers import registration_commit
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
verify_bindings(load('data/metadata/E554_preregistration.json')['bindings']);verify_bindings(load('data/metadata/E552_preregistration.json')['bindings']);old=load('results/E552/v1/native_paths.json');paths=['tools/bind_E554_code_stage.py','tools/qualify_E554_wrapper.py','tools/freeze_E554_qualification.py','tools/bind_E554_native_inputs.py','tools/run_E554_native.py','tools/freeze_E554_native.py','tools/verify_E554_native.py','src/imaging/fixed_mark_connection.py','tests/test_fixed_mark_connection.py','src/imaging/minimax_pixel_path.py','src/imaging/box_moat_contrast.py','src/imaging/fixed_base_tiff.py','src/imaging/exact_tiff_crop.py','data/metadata/E554_preregistration.json','results/E552/v1/native_paths.json','results/E553/retention_validation.json','results/E553/pairs/independent_pair_audit.json']+[r['source']['path'] for r in old['rows']]
for s in paths:
    if s.endswith('.py'):ast.parse(Path(s).read_text(encoding='utf8'),filename=s)
target=Path('data/metadata/E554_code_stage_binding.json');assert not target.exists();dump(target,dict(frozen_utc=datetime.now(timezone.utc).isoformat(),before_additional_target_crop_path_outputs=True,bindings={s:sha(s) for s in paths},sourcefree_fixtures=6,required_exact_old_cases=3,underlying_E552_parameters_unchanged=True));registration_commit('E554_CODE_STAGE',paths+[target.as_posix()],'Freeze connection-transfer wrapper, unchanged parameters and old-case parity requirement before additional target paths')
