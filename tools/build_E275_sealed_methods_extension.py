from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
O=Path('results/E275/v1');reg=load('data/metadata/E275_preregistration.json')
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h
assert not (O/'claims.json').exists();rows=[]
for c in reg['claims']:
    x=load(c['source'])
    for p in c['path']:x=x[p]
    if c['operation']=='value':v=x
    elif c['operation']=='length':v=len(x)
    elif c['operation']=='count_true':v=sum(r[c['field']] is True for r in x)
    else:raise ValueError(c['operation'])
    assert v==c['expected'];rows.append(dict(**c,value=v,source_sha256=sha(c['source'])))
dump(O/'claims.json',rows)
table='| ID | Exact value | Claim and denominator | Sealed input |\n|---|---:|---|---|\n'+'\n'.join(f"| {r['id']} | {r['value']} | {r['description']} | [{r['source']}](../../../{r['source']}) |" for r in rows)+'\n'
(O/'claim_table.md').write_text(table,encoding='utf-8');paper=Path('papers/component_cipher_controls/v0.2');assert not paper.exists();paper.mkdir(parents=True);(paper/'claim_table.md').write_text(table,encoding='utf-8')
dump(O/'ledger_execution.json',dict(status='pass',claims=len(rows),before_manuscript=True,old_edition_unchanged=True))
print(dict(status='ledger_built',claims=len(rows)))
