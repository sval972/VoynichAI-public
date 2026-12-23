from pathlib import Path
from fractions import Fraction as F
import sys
sys.path.insert(0,str(Path.cwd()));sys.set_int_max_str_digits(0)
from tools.run_positional_inventory import load,dump,sha
from src.statistics.respacing_accounting import *
from tools.run_E211_context_graph import serialize
O=Path('results/E213/v1');r=load('data/metadata/E213_preregistration.json')
for p,h in {**r['inputs'],**r['code']}.items():assert sha(p)==h
assert sha(r['protocol'])==r['sha256'] and not (O/'distributions.json').exists()
q=F(17,36);rows=[]
for n in range(33):
 for rate in (F(0),F(3,100)):
  ordinary=ordinary_distribution(n,q);visible=visible_distribution(n,q,rate)
  rows.append(dict(length=n,rate=serialize(rate),ordinary={str(k):serialize(p) for k,p in sorted(ordinary.items())},visible={str(k):serialize(p) for k,p in visible.items()},moments=serialize(moment_accounting(n,q,rate)),single_visible_probability=serialize(single_visible_probability(n,q,rate))))
dump(O/'distributions.json',rows)
dump(O/'long.json',[dict(length=n,moments=serialize(moment_accounting(n,q,F(3,100))),single_visible_probability=serialize(single_visible_probability(n,q,F(3,100)))) for n in (64,120,256,512)])
print(dict(status='generated',distribution_cases=len(rows),long_cases=4))
