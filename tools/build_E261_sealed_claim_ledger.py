from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
O=Path('results/E261/v1');reg=load('data/metadata/E261_preregistration.json')
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h
assert not (O/'claims.json').exists();rows=[]
for claim in reg['claims']:
    x=load(claim['source'])
    for p in claim['path']:x=x[p]
    if claim['operation']=='value':value=x
    elif claim['operation']=='length':value=len(x)
    elif claim['operation']=='count_true':value=sum(r[claim['field']] is True for r in x)
    elif claim['operation']=='sum_field':value=sum(r[claim['field']] for r in x)
    else:raise AssertionError('undeclared claim operation')
    assert value==claim['expected'],(claim['id'],value,claim['expected']);rows.append(dict(**claim,value=value,source_sha256=sha(claim['source'])))
dump(O/'claims.json',rows);text='| ID | Exact value | Claim and denominator | Input |\n|---|---:|---|---|\n'+'\n'.join(f"| {r['id']} | {r['value']} | {r['description']} | [{r['source']}](../../../{r['source']}) |" for r in rows)+'\n';(O/'claim_table.md').write_text(text,encoding='utf-8');paper=Path('papers/component_cipher_controls/v0.1');assert not paper.exists();paper.mkdir(parents=True);(paper/'claim_table.md').write_text(text,encoding='utf-8');dump(O/'ledger_execution.json',dict(claims=len(rows),all_frozen_values_exact=True,active_outcomes_excluded=True));print(dict(status='ledger_built',claims=len(rows)))
