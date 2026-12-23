"""Capture new software roles and record completed owned visual inspection."""
from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E1103_operations import *
guard('OP_E1103_owned_authoring_v1')
author=read('data/metadata/E1103_owned_authoring_v1.json')
assert author['all_owned_children_ended'] and author['successful_markers']==1
for p,h in author['canonical_PNGs'].items():assert sha(p)==h
write('data/metadata/E1103_owned_visual_QA_v1.json',dict(utc=now(),role='OWNED_PRESENTATION_CHECK_ONLY',
      inspected=list(author['canonical_PNGs']),page_count=3,all_registered_lines_visible_and_legible=True,
      no_clipping_or_overlap_observed=True,not_historical_glyph_truth=True))
root=BASE+'/context_capture';local(root).mkdir(parents=True,exist_ok=False)
spec=read(SPEC);entries={}
for role in ('controller','pypdf','mupdf'):
    runtime=spec['controller'] if role=='controller' else spec['bundled']
    t=run(root,role,[runtime,'-I','-B','-X','utf8',str(R/'tools/E1103_context.py'),role])
    assert t['returncode']==0 and not t['timeout']
    p='data/metadata/E1103_context_'+role+'_v1.json'
    entries[role]=dict(path=p,sha256=sha(p),terminal=root+'/'+role+'_terminal.json')
write(INDEX,dict(utc=now(),controller=entries.pop('controller'),readers=entries,
       actual_source_budget=0,prior_controller_reference='data/metadata/E1102_stage_profile_v1.json',
       no_old_full_PDF_capsule_or_denied_launcher_access=True))
controller_gate()
print('E1103 three fresh finite role capsules captured; zero document callbacks.')
