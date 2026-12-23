from pathlib import Path
import sys,copy,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import write,now
p=R/'tools/E1085_origin_gate.py';old=p.read_text();(R/'tools/E1085_origin_gate_pretyped_v1.py').open('x',encoding='utf8',newline='\n').write(old)
t=old.replace('import copy','import copy,json\ndef typed(value):return json.dumps(value,ensure_ascii=True,sort_keys=True,separators=(\',\',\':\'),allow_nan=False)')
t=t.replace("records[0]['projection']==records[1]['projection']","typed(records[0]['projection'])==typed(records[1]['projection'])")
t=t.replace("rows[0]['projection']==rows[1]['projection']","typed(rows[0]['projection'])==typed(rows[1]['projection'])")
t=t.replace("and p['new_source_requests']==0","and type(p['new_source_requests'])is int and p['new_source_requests']==0")
p.write_text(t,encoding='utf8',newline='\n')
t=(R/'tools/qualify_E1085_origin_OP.py').read_text().replace("'/qualification/origin_v1'","'/qualification/origin_v2'").replace("'data/metadata/E1085_origin_qualification_v1.json'","'data/metadata/E1085_origin_qualification_v2.json'").replace("('proposed_URI_matches',1)","('proposed_URI_matches',1),('new_source_requests',False)")
(R/'tools/qualify_E1085_origin_v2_OP.py').open('x',encoding='utf8',newline='\n').write(t)
from tools import E1085_origin_gate_pretyped_v1 as before
from tools import E1085_origin_gate as after
inputs=dict(literal_supplied_base='https://www.blissymbolics.org/OWNED/index.html',parent_index_URL='https://www.blissymbolics.org/OWNED/index.html',literal_href='/OWNED/rules.pdf',expected_derived_URL='https://www.blissymbolics.org/OWNED/rules.pdf');spec=dict(origin=inputs,url=inputs['expected_derived_URL']);audit=before.evaluate(inputs);bad=copy.deepcopy(audit);bad['records'][1]['projection']['proposed_URI_matches']=1
assert before.admitted_url(bad,spec)==spec['url']
try:after.admitted_url(bad,spec);accepted=True
except Exception:accepted=False
assert not accepted
write('data/metadata/E1085_owned_typed_origin_counterexample.json',dict(utc=now(),owned_inputs=inputs,mutation='B.proposed_URI_matches true changed to numeric1; derivedURIunchanged',original_gate_admitted=True,typed_gate_admitted=False,actual_source_resolutions=0,source_requests=0))
(R/'experiments/E1085_ORIGIN_TYPED_LEDGER_REFINEMENT.md').open('x',encoding='utf8',newline='\n').write('''# E1085 — Typed full-ledger comparison before source

The original owned origin qualification caught numeric1 in B's Boolean match
field passing a Python dictionary equality against A's True. The returned URI
was unchanged, so URI equality alone missed the malformed complete ledger.
Preserve original gate, qualification, fixtures and failed guard. A separate
owned counterexample reproduces the original acceptance and corrected refusal.

Use canonical typed JSON comparison for entire proof projections, plus an exact
integer type on the zero-source-request count. Fresh v2 adds False-for-zero and
True-for-one controls at both record positions in a separate fixture namespace.
No source-reference algorithm, grammar, expected URI or scientific target changes.
No actual source reference was resolved, and no document GET or parse occurred.
''')
for p in(R/'tools').glob('*E1085*.py'):ast.parse(p.read_text())
print('E1085 owned true-versus1 origin hole reproduced/preserved; typed whole-ledger gate and fresh v2 qualifiers ready, zero source resolution/GET.')
