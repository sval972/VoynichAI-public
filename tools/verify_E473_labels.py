from pathlib import Path
from decimal import Decimal
import sys,json
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
p=load('data/metadata/E473_preregistration.json');f=load('data/metadata/E473_completed_outputs_binding_v1.json')
verify_bindings(p['bindings']);verify_bindings(f['bindings']);check_guard('E473_WEAK_LABELS')
o=Path('results/E473/v1');assert not (o/'independent_weak_label_audit.json').exists()
raw=json.loads(Path(p['source']).read_text(encoding='utf8'),parse_float=Decimal)
r=load(o/'complete_weak_label_ledger.json')
def field(v):
    if v is None:return dict(state='missing',literal=None)
    if type(v)!=str:return dict(state='non_string',literal=None,source_type=type(v).__name__)
    return dict(state='available' if len(v)>0 else 'empty',literal=v)
assert len(raw['tokenVecs'])==len(r['vectors'])==47
assert len(raw['gallows'])==len(r['links'])==19
agreements=0;available=0
for i,(s,v) in enumerate(zip(raw['tokenVecs'],r['vectors'])):
    assert v==dict(source_ordinal=i,tokenIdx=s['tokenIdx'],gallowId=s.get('gallowId'),
                   token=field(s.get('token')),source=field(s.get('source')),
                   a=list(map(str,s['a'])),e=list(map(str,s['e'])))
    available+=type(s.get('token'))==str and len(s['token'])>0
for i,(s,v) in enumerate(zip(raw['gallows'],r['links'])):
    indices=[j for j,t in enumerate(raw['tokenVecs']) if t.get('gallowId')==s['id'] and t['tokenIdx']==s['tokenIdx']]
    equal=False
    if len(indices)==1:
        a,b=s.get('token'),raw['tokenVecs'][indices[0]].get('token')
        equal=type(a)==type(b)==str and len(a)>0 and a==b
    assert v==dict(gallow_source_ordinal=i,id=s['id'],tokenIdx=s['tokenIdx'],
                   gallow_token=field(s.get('token')),matching_vector_ordinals=indices,
                   exact_nonempty_agreement=equal,wordVec=list(map(str,s['wordVec'])))
    agreements+=equal
assert r['exact_nonempty_agreements']==agreements and r['available_vector_tokens']==available
s=load(o/'summary.json');assert s['exact_nonempty_agreements']==agreements and s['available_vector_tokens']==available
assert s['P2']==('SUPPORTED' if agreements>=17 else 'FAIL')
assert load('data/metadata/folio_split.json')['f85_f86']['split']=='train'
assert 'Ran 8 tests' in (o/'fixtures.stderr.txt').read_text(encoding='utf8')
verify_bindings(f['bindings'])
dump(o/'independent_weak_label_audit.json',dict(status='pass',all_vectors=47,all_gallows=19,
 exact_nonempty_agreements=agreements,available_vector_tokens=available,
 literal_and_numeric_fields_reconstructed=True,physical_word_truth=False))
print(load(o/'independent_weak_label_audit.json'))
