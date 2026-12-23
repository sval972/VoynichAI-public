"""Persist one human observation after one registered view; no image analysis."""
from pathlib import Path
from datetime import datetime,timezone
import json,sys
R=Path(__file__).resolve().parents[1];out=R/'results/E778/v1/views';out.mkdir(exist_ok=True)
assert json.loads((R/'results/E778/v1/pixel_audit.json').read_text())['before_views']
kind=sys.argv[1];description=sys.argv[2];complete=sys.argv[3]=='yes';margin=sys.argv[4]=='yes'
reg=json.loads((R/'data/metadata/E778_preregistration.json').read_text())
if kind=='full':
    assert len(list(out.glob('*.json')))==0
    path='results/E778/v1/pages/page-127.png';dimensions=[2116,3580];labels={str(r['row']):r['label'] for r in reg['rows']} if complete else {'status':'UNKNOWN'}
else:
    row=int(kind);assert 59<=row<=65 and (out/'full.json').exists() and len(list(out.glob('*.json')))==row-58
    plan=next(r for r in reg['rows'] if r['row']==row);x,y,a,b=plan['crop'];path=f'results/E778/v1/crops/row-{row}.png';dimensions=[a-x,b-y];labels=None
v=dict(recorded_utc=datetime.now(timezone.utc).isoformat(),kind=kind,image=path,views_in_E778=1,source_dimensions=dimensions,delivered_dimensions=dimensions,tool_resized=False,requested_detail='original',full_image_visible=complete,complete_sign_or_labels_readable=complete,margin_at_least_8_pixels=margin,neighboring_label_or_row_ink=False if margin else 'UNKNOWN',description=description,literal_labels=labels,unblinded_same_observer=True,independent_human_reader=False,numerical_component_analysis=False)
with (out/(kind+'.json')).open('x',encoding='utf-8') as f:json.dump(v,f,indent=2);f.write('\n')
print('View checkpointed: '+kind)
