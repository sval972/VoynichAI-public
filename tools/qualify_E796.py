from pathlib import Path
import sys,json,copy
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E796_contract import tree
from tools.E796_reference import structure
from tools.E796_fixture_data import cases
from tools.read_E796_index import payload
(R/'results/E796/v1').mkdir(parents=True,exist_ok=False)
rows=[]
for name,v,ready in cases():
    before=json.dumps(v,ensure_ascii=True);a=tree(v);b=structure(v);assert a==b,name
    assert before==json.dumps(v,ensure_ascii=True),name
    assert (a['P2']=='TREE_PAGE_SCHEMA_WITH_EMPTY_NODE_LABEL_ONLY')==ready,name
    rows.append(dict(name=name,expected_ready=ready,expected=a))
assert rows[30]['expected']['nodes'][0]['nodetitle']=={} and rows[30]['expected']['nodes'][0]['empty_object_label'] and rows[30]['expected']['nodes'][0]['literal_casefold_phrase_counts'] is None
assert rows[-1]['expected']['exact_typed_duplicate_indices']['pageptr']==[]
assert payload({})==(None,'SCHEMA_NOT_READY')
assert payload(dict(P2='TREE_PAGE_SCHEMA_WITH_EMPTY_NODE_LABEL_ONLY',complete_index=True,pages=[{}]*5001,nodes=[]))==(None,'READING_BOUND_EXCEEDED')
assert payload(dict(P2='TREE_PAGE_SCHEMA_WITH_EMPTY_NODE_LABEL_ONLY',complete_index=True,pages=[dict(pagetitle='x'*400001)],nodes=[]))==(None,'READING_BOUND_EXCEEDED')
t,reason=payload(rows[-1]['expected']);assert reason is None and json.loads(t)[3]['nodetitle']=={}
chunks=[t[i:i+8000] for i in range(0,len(t),8000)];assert ''.join(chunks)==t and all(len(c)<=8000 for c in chunks)
p=R/'results/E796/v1/exclusive_fixture.json'
with p.open('x',encoding='utf8') as f:json.dump(dict(no_source=True),f)
try:
    with p.open('x',encoding='utf8'):pass
except FileExistsError:pass
else:raise AssertionError('exclusive')
x=dict(status='PASS',source_free=True,no_network=True,cases=rows,source_mutation_checked=False,source_free_fixture_nonmutation_checked=True,reading_controls=5,exclusive_path_control=True)
with (R/'results/E796/v1/qualification.json').open('x',encoding='utf8') as f:json.dump(x,f,indent=2);f.write('\n')
print(json.dumps(dict(status='PASS',tree_cases=len(rows),reading_controls=5,network=0)))
