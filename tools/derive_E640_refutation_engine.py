"""Derive immutable E627 traversal with postorder refutation recording only."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
verify_bindings(load('data/metadata/E640_preregistration.json')['bindings']);source=Path('src/statistics/finite_support_table_bitset_decision.py');target=source.with_name('finite_support_table_refutation_decision.py');assert not target.exists();s=source.read_text(encoding='utf8');changes=[]
def replace(old,new):
    global s
    assert s.count(old)==1,(old,s.count(old));s=s.replace(old,new);changes.append(dict(old=old,new=new))
replace('import math,time','''import math,time,json,hashlib

def _predicate_digest(units,alphabet,groups,base,L):
    payload=dict(unit_inventory=list(units),atom_alphabet=list(alphabet),groups=[[[u,v] for u,v in row] for group in groups for row in []])
    payload['groups']=[[[[u,v] for u,v in row] for row in group] for group in groups]
    payload.update(base_bindings=[[u,v] for u,v in base],max_codeword_length=L)
    return hashlib.sha256(json.dumps(payload,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode('utf8')).hexdigest()
''')
replace('start=time.monotonic();units=unit_inventory;alphabet=atom_alphabet;L=max_codeword_length','''start=time.monotonic();units=unit_inventory;alphabet=atom_alphabet;L=max_codeword_length
    proof_nodes=[];proof_by_signature={};proof_bytes=0;refutation=None;digest=None''')
replace('original_unused_capacity_preserved=True)','original_unused_capacity_preserved=True,refutation=refutation,proof_nodes_created=len(proof_nodes),proof_bytes=proof_bytes)')
replace("if D<len(units):return finish('IMPOSSIBLE',certificate='ORIGINAL_COMMON_DOMAIN_CAPACITY')","""digest=_predicate_digest(units,alphabet,groups,base_bindings,L)
        if D<len(units):
            refutation=dict(format='FINITE_SUPPORT_REFUTATION_V1',kind='CAPACITY',predicate_sha256=digest,original_domain=D,unit_count=len(units))
            return finish('IMPOSSIBLE',certificate='ORIGINAL_COMMON_DOMAIN_CAPACITY')""")
replace('def restrict(masks,assignments):','''def prove(signature,factor,children):
            nonlocal proof_bytes,reason
            node=dict(bindings=[[u,values[v]] for u,v in signature],factor_index=factor,children=children)
            size=len(json.dumps(node,ensure_ascii=False,separators=(',',':')).encode('utf8'))
            if len(proof_nodes)>=100000 or proof_bytes+size>67108864:
                reason='PROOF_STORAGE_CAP';raise _Censor()
            proof_by_signature[signature]=len(proof_nodes);proof_nodes.append(node);proof_bytes+=size
        def restrict(masks,assignments):''')
replace('if signature in seen:return None','''if signature in seen:
                assert signature in proof_by_signature
                return None''')
replace('if not m:return None','''if not m:
                    prove(signature,g,[])
                    return None''')
replace('bits=masks[selected]','bits=masks[selected];children=[]')
replace('if w is not None:return w\n            return None','''if w is not None:return w
                child=proof_by_signature[tuple(sorted(new.items()))]
                children.append([original_indices[selected][i],child])
            prove(signature,selected,children)
            return None''')
replace("return finish('POSSIBLE',w) if w is not None else finish('IMPOSSIBLE',certificate='COMPLETE_FINITE_SUPPORT_TABLE_SEARCH')","""if w is None:
            refutation=dict(format='FINITE_SUPPORT_REFUTATION_V1',kind='DAG',predicate_sha256=digest,root_id=proof_by_signature[tuple(sorted(initial.items()))],nodes=proof_nodes)
        return finish('POSSIBLE',w) if w is not None else finish('IMPOSSIBLE',certificate='COMPLETE_FINITE_SUPPORT_TABLE_SEARCH')""")
s='''# E640 derivative: qualified E627 predicate/traversal plus checkable refutations.
# Original source remains immutable; exact edit receipt retained.
'''+s;target.write_text(s,encoding='utf8');dump(Path('data/metadata/E640_derivation_receipt.json'),dict(source=source.as_posix(),source_sha256=sha(source),target=target.as_posix(),target_sha256=sha(target),changes=changes,original_predicate_and_traversal_preserved=True));print(dict(derived=target.as_posix(),edits=len(changes)))
