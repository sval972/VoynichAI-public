"""Record the complete direct visual review; no model features or outputs exist."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
O=Path('results/E175/v1');assert not (O/'outputs.jsonl').exists() and not (O/'features.npz').exists() and not (O/'annotations.json').exists()
notes={
'fit01:top_left':(False,True,'Page corner and light scan surround occupy the crop. Faint spots on the paper cannot be identified confidently as ink.'),
'fit01:top_right':(False,True,'Page edge/fold and outside-page area are visible; isolated dark specks are undecidable, not assigned letters.'),
'fit01:bottom_left':(False,True,'Lower page edge meets the light scan surround. Uneven paper texture and faint details remain uncertain.'),
'fit01:bottom_right':(False,True,'Page edges and dark material between leaves dominate; small surface details cannot be resolved as writing.'),
'fit02:top_left':(False,True,'Page corner with outside-page surround and mottled paper; scattered faint details remain undecidable.'),
'fit02:top_right':(False,True,'Paper edges, a fold and dark binding/outside material are visible; no secure blank-paper label is possible.'),
'fit02:bottom_left':(False,True,'Rounded paper corner and broad light scan surround; paper texture and faint marks are not independently adjudicated.'),
'fit02:bottom_right':(False,True,'Page edge and outside-page surround, with a faint diagonal scan or material boundary; possible faint details remain uncertain.'),
'fit03:top_left':(True,True,'A small dark ring-like mark near the lower left is visible, alongside specks, page corner and outside-page surround. Its origin is unknown.'),
'fit03:top_right':(False,True,'Page boundary, fold and dark material are visible. Surface specks cannot confidently be separated from substrate texture.'),
'fit03:bottom_left':(False,True,'Page edge and broad outside-page surround; mottled paper and faint specks remain uncertain.'),
'fit03:bottom_right':(True,True,'A short dark vertical mark is visible on the upper-right paper beside edges and dark inter-leaf material. It is not transcribed or identified.'),
'fit04:top_left':(False,True,'Page corner, outside-page surround and dense mottled paper texture; isolated details remain uncertain.'),
'fit04:top_right':(False,True,'Paper edges and dark binding/inter-leaf material occupy much of the corner. No clean-paper claim is warranted.'),
'fit04:bottom_left':(False,True,'Paper edge and light scan surround are visible. Enlarged crop shows fine fibrous or mottled detail whose origin is not adjudicated.'),
'fit04:bottom_right':(False,True,'Paper edges, fold and dark inter-leaf/outside material are visible, with unresolved surface details.')}
A=[]
for c in load(O/'crop_manifest.json'):
 key=c['source']+':'+c['name'];marks,faint,rationale=notes[key];A.append(dict(key=c['key'],crop_sha256=c['crop_sha256'],annotation=dict(visible_writing_or_marks=marks,edge_binding_or_outside_paper=True,faint_or_undecidable=faint,apparently_writing_free_paper=False,rationale=rationale,independent_adjudication=False)))
assert len(A)==16;dump(O/'annotations.json',A);dump(O/'visual_review_scope.json',dict(reviewed_all_16_in_exact_pixel_contact_sheet=True,individual_crops_enlarged=['fit03_top_left','fit03_bottom_right','fit04_bottom_left','fit01_top_right'],candidate_reader_outputs_seen=False,apparently_writing_free_cases=0,all_cases_retained=True));print(dict(annotations=16,writing_free=0,no_outputs=True))
