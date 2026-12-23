from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
r=load('results/E118/v1/summary.json');rows=load('results/E118/v1/figure_points.json');manifest=load('results/E118/v1/figure_manifest.json');assert len(rows)==40
for p,key in [('results/E118/v1/summary.json','source_sha256'),('results/E118/v1/figure_points.json','points_sha256'),('results/E118/v1/learning_curve.png','figure_sha256'),('tools/plot_arabic_curve.py','plotter_sha256')]:assert sha(p)==manifest[key]
seen=set()
for x in rows:
 key=(x['view'],x['panel'],x['model'],x['budget']);assert key not in seen;seen.add(key);c=r[x['view']]['curve'][str(x['budget'])];assert x['value']==(c['gain'] if x['panel']=='gain' else c['losses'][x['model']])
dump(Path('results/E118/v1/figure_validation.json'),dict(status='pass',numeric_points=40,figure_sha256=sha('results/E118/v1/learning_curve.png'),visual_review='All four panels reviewed: readable axes/legend, displayed means match source; each panel autoscaled, no uncertainty bands. Different axis scales and fitted vocabularies are disclosed.'))
