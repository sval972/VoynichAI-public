from pathlib import Path
from datetime import datetime,timezone
import sys,ast
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers import registration_commit
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
for s in ['data/metadata/E568_preregistration.json','data/metadata/E568_acquisition_binding.json','data/metadata/E568_acquisition_output_freeze.json']:verify_bindings(load(s)['bindings'])
assert load('results/E568/independent_acquisition_audit.json')['P2'];original=Path('tools/run_E564_native_pair.py');text=original.read_text(encoding='utf8');start=text.index('bundle=prepare_pair(source,target)');end=text.index("dump(out/'exposure_log.json'",start);body=text[start:end].rstrip(';');prefix='''from pathlib import Path
from datetime import datetime,timezone
import numpy as np
from tools.run_positional_inventory import dump,sha
from src.imaging.affine_frame_registration import prepare_pair,evaluate,apply,resized_frame_matrix,original_frame_matrix
def run_pair(source,target,frames,out):
''';fixed=prefix+'\n'.join('    '+line for line in body.splitlines())+'\n    return dict(accepted=accepted,metrics=metrics,comparison=comparison)\n';ast.parse(fixed);a=Path('tools/E568_fixed_pair_core.py');assert not a.exists();a.write_text(fixed,encoding='utf8')
audit_origin=Path('tools/verify_E564_native_pair.py');text=audit_origin.read_text(encoding='utf8');start=text.index('replay=prepare_pair(*arrays)');end=text.index("summary=load(o/'summary.json')",start);body=text[start:end].rstrip(';');prefix='''from pathlib import Path
import math
import numpy as np
from tools.run_positional_inventory import load,sha
from src.imaging.affine_frame_registration import prepare_pair
def audit_geometry(out,frames,arrays):
    o=Path(out)
''';independent=prefix+'\n'.join('    '+line for line in body.splitlines())+'\n    return dict(candidate_geometry_accepted=accepted,array_replays=len(b),scalar_pair_residuals=len(res),check_median=med,check_p95=p95,cyclic_gap=gap)\n';ast.parse(independent);b=Path('tools/E568_independent_geometry_core.py');assert not b.exists();b.write_text(independent,encoding='utf8')
ref=dict(load('results/E564/v1/working_frames.json')[0]);sources=[]
for row in load('results/E568/acquisition_summary.json')['rows']:sources.append(dict(identity=row['identity'],raw_path=row['raw_path'],dimensions=[8176,6132],root='results/E568/geometry/'+row['identity']))
paths=['tools/prepare_E568_geometry_binding.py','tools/run_E568_geometry.py','tools/freeze_E568_geometry.py','tools/verify_E568_geometry.py',a.as_posix(),b.as_posix(),original.as_posix(),audit_origin.as_posix(),'src/imaging/single_strip_u16.py','src/imaging/bounded_classic_tiff_directory.py','src/imaging/affine_frame_registration.py','tools/E442_image_frames.py','tests/test_single_strip_u16.py','tests/test_affine_frame_registration.py','tests/test_E442_image_frames.py','data/metadata/E563_runtime.json','data/metadata/E568_preregistration.json','data/metadata/E568_acquisition_output_freeze.json','results/E568/independent_acquisition_audit.json','results/E568/acquisition_summary.json','results/E564/v1/working_frames.json',ref['working_path'],ref['source_path']]+[s['raw_path'] for s in sources];target=Path('data/metadata/E568_geometry_binding.json');assert not target.exists();dump(target,dict(frozen_utc=datetime.now(timezone.utc).isoformat(),before_first_new_label_pixel_decode=True,bindings={s:sha(s) for s in paths},sources=sources,reference=ref,code_transfer_origins=[dict(path=original.as_posix(),SHA256=sha(original),segment='Unchanged pair fit/evaluation block; function parameters supply exact source/target/frames/output'),dict(path=audit_origin.as_posix(),SHA256=sha(audit_origin),segment='Unchanged array replay/scalar geometry block; native sample/tone audit supplied outside function')],manual_views=0,no_parameter_sweep=True));registration_commit('E568_GEOMETRY',[s for s in paths if not s.startswith('data/raw/')]+[target.as_posix()],'Freeze unchanged two-label frame geometry and inherited independent scalar audit before new optical pixels')
