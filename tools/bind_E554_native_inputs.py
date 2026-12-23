from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
p=load('data/metadata/E554_preregistration.json');verify_bindings(p['bindings']);verify_bindings(load('data/metadata/E554_code_stage_binding.json')['bindings']);verify_bindings(load('data/metadata/E554_qualification_output_binding.json')['bindings']);assert load('results/E554/qualification/summary.json')['status']=='pass';check_guard('E553_INDEPENDENT_ADDITIONAL_FRAME_PAIR_AUDIT');assert load('results/E553/pairs/independent_pair_audit.json')['status']=='pass';pairs={r['image_id']:r for r in load('results/E553/pairs/summary.json')['cases']};assets={r['image_id']:r for r in load('results/E553/assets/summary.json')['cases']};sources=[]
for identity in sorted({r['image_id'] for r in p['cases']},key=int):
    pair=pairs[identity];asset=assets[identity];assert pair['status']=='COMPLETE_FIXED_PHOTOGRAPHIC_COMPUTATION' and pair['P_limited'] is True and asset['status']=='ASSETS_READY_METADATA_ONLY';sources.append(dict(image_id=identity,raw_path=asset['TIFF_receipt']['raw_path'],SHA256=asset['TIFF_receipt']['sha256']))
paths=['results/E553/retention_validation.json','results/E553/pairs/summary.json','results/E553/pairs/independent_pair_audit.json','results/E553/assets/summary.json','results/E553/assets/independent_source_asset_audit.json','data/metadata/E553_asset_output_binding.json','data/metadata/E554_qualification_output_binding.json']+[s['raw_path'] for s in sources];target=Path('data/metadata/E554_native_input_binding.json');assert not target.exists();dump(target,dict(frozen_utc=datetime.now(timezone.utc).isoformat(),before_additional_target_crops_paths_or_views=True,bindings={s:sha(s) for s in paths},sources=sources))
