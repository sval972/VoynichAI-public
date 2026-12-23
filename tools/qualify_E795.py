from pathlib import Path
import sys,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E795_contract import preview
from tools.E795_reference import diagnose
from tools.E795_fixture_data import cases
(R/'results/E795/v1').mkdir(parents=True,exist_ok=False)
rows=[]
for label,v in cases():
    a=preview(v);b=diagnose(v);assert a==b,label
    encoded=json.dumps(a,ensure_ascii=True);assert 'SECRET_SCALAR_VALUE_SENTINEL' not in encoded and 'secret.jpg' not in encoded
    assert a['preview_rows']<=2048 and a['compact_ASCII_characters']<=200000
    rows.append(dict(name=label,expected=a))
assert rows[5]['expected']['rows'][1]['path']=='/a~1b~0c'
assert rows[12]['expected']['rows'][0]['omitted_children']==2
assert rows[13]['expected']['rows'][0]['omitted_children']==2
assert rows[14]['expected']['rows'][0]['keys'][0]['key'] is None
assert rows[15]['expected']['rows'][1]['path'] is None
assert not rows[-1]['expected']['bounded_preview_finished']
out=dict(status='PASS',source_free=True,no_network=True,cases=rows,scalar_value_nonleakage_checked=True)
with (R/'results/E795/v1/qualification.json').open('x',encoding='utf8') as f:json.dump(out,f,indent=2);f.write('\n')
print(json.dumps(dict(status='PASS',cases=len(rows),network=False,scalar_values=False)))
