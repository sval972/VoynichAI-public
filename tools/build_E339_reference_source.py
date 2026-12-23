from pathlib import Path
import ast
source=Path('tools/E338_independent_causal_reference.py').read_text(encoding='utf-8')
body=source[source.index('def alignment(previous,target):'):]
for old,new in [('3*F(1,10)','(len(ALPHABET)+1)*F(1,10)'),('2*EMISSION_ALPHA','len(ALPHABET)*EMISSION_ALPHA')]:
 assert body.count(old)==1,old;body=body.replace(old,new)
text='"""Independent 26-letter reference, preserving the E338 backwards algorithms."""\nfrom fractions import Fraction as F\nfrom collections import Counter,defaultdict\nfrom functools import lru_cache\nfrom tools.E339_natural_causal_spec import *\n\n'+body
ast.parse(text);out=Path('tools/E339_independent_causal_reference.py');assert not out.exists();out.write_text(text,encoding='utf-8');print('E339 independent reference prepared before source outcomes')
