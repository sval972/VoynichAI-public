from pathlib import Path
import sys,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
r=read('data/metadata/E963_preregistration.json');assert r['before_implementation_or_search']
for p,h in r['bindings'].items():assert sha(p)==h,p
assert read('data/metadata/E963_tool_plan.json')['calls']==[dict(search_query=[dict(q='"Selenus" "Cryptomenytices"',domains=['e-rara.ch'])],response_length='short')]
paths=sorted(p.relative_to(R).as_posix()for p in(R/'tools').glob('*E963*.py'))
for p in paths:ast.parse((R/p).read_text('utf8'))
write('data/metadata/E963_build_check.json',dict(utc=now(),status='PASS',exact_query_unchanged=True,code_bindings={p:sha(p)for p in paths},no_query_or_sourcebody=True))
print('E963 exact query/code syntax/current preregistration bindings checked; no source operation.')
