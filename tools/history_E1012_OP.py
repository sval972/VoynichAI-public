from pathlib import Path
import sys,subprocess
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
items=[dict(name='image_archive',SHA256='ad41ab679c8b5d90b271ef46be6987cc81211774a695c29dcc5367b2b26ee640')]+[dict(name='image_'+str(e['ordinal']),SHA256=e['SHA256']) for e in read('results/E1010/v1/run/A.json')['member_files'] if e['slot']==0]
for e in items:
 out='data/metadata/E1012_history_'+e['name']+'.json';subprocess.run([sys.executable,'-B','-X','utf8',str(R/'tools/lookup_source_history.py'),'--sha256',e['SHA256'],'--output',out],cwd=R,check=True,stdout=subprocess.DEVNULL);e['history']=out;e['history_SHA256']=sha(out)
write('data/metadata/E1012_history_summary.json',dict(utc=now(),items=items,manual_review='E1007 raw image archive and E1008directory/E1009selection/E1010binary structure exposure; E1011stroke grammar only. Exact eight PNG copies reused; no prior pixel decodes/views. All external DEVELOPMENT/quarantined, not pristine/independent/native truth; no evaluation/unselected scope reopening.',bounded_misses_not_absence_or_independence=True))
print('E1012 nine metadata-only source histories retained; no pixel decode.')
