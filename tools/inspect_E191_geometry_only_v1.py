from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from src.imaging.export_ctc32 import encode32
from src.imaging.qualified_lines import ctc_minimum_steps
rows=load('results/E172/v1/training_manifest.json');donors=load('results/E172/v1/preflight.json')['cyclic_donors'];bykey={z['key']:z for z in rows};out=[]
for row in rows:
 k=row['key'];target=encode32(row['target_codepoints']);d=encode32(bykey[donors[k]]['target_codepoints']);minimum=max(ctc_minimum_steps(target),ctc_minimum_steps(d));T=row['T'];out.append(dict(key=k,T=T,target_length=len(target),donor_target_length=len(d),minimum_frames_both=minimum,aug_shrink_frames=max(minimum,min(512,round(T*4/5))),aug_expand_frames=max(minimum,min(512,round(T*6/5)))))
dump(Path('logs/research_continuation_to_5pct/E191_geometry_only_preflight_v1.json'),dict(source='sealedE172training_manifest/cyclicdonors',rows=len(out),minimum_T=min(z['T'] for z in out),maximum_T=max(z['T'] for z in out),minimum_target=min(z['target_length'] for z in out),maximum_target=max(z['target_length'] for z in out),both_targets_feasible=all(z['minimum_frames_both']<=z['T'] for z in out),shrink_clamps=sum(round(z['T']*4/5)<z['minimum_frames_both'] for z in out),expand_clamps=sum(round(z['T']*6/5)>512 for z in out),metadata_only_no_fit_no_new_source_exposure=True,all_rows=out,script_sha256=sha(__file__)));print({k:v for k,v in load('logs/research_continuation_to_5pct/E191_geometry_only_preflight_v1.json').items() if k!='all_rows'})
