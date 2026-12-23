from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import write,sha,now
old='tools/qualify_E1029_release.py';h=sha(old);s=(R/old).read_text();needle="and 'search_query' in code and 'IAM on-line' in code";assert needle in s
s=s.replace(needle,"and \"open:[{ref_id:'https://fki.tic.heia-fr.ch/databases/iam-on-line-handwriting-database'}]\" in code and 'search_query' not in code")
s=s.replace("'tools/qualify_E1029_release.py'","'tools/qualify_E1029_release_open_v1.py'")
with(R/'tools/qualify_E1029_release_open_v1.py').open('x',encoding='utf8',newline='\n')as f:f.write(s)
assert sha(old)==h;write('data/metadata/E1029_open_release_preparation.json',dict(utc=now(),prior_release_checker_SHA256=h,prior_release_checker_not_executed=True,new_checker='tools/qualify_E1029_release_open_v1.py',new_checker_SHA256=sha('tools/qualify_E1029_release_open_v1.py'),reason='Static inspection found inherited search-specific gate in the generic copied release checker. New scoped checker verifies the exact frozen open URL and absence of search_query instead. Original qualified binding unchanged; no source or failed release run.'))
print('E1029 exact-open release checker prepared before first release qualification; original copied search-specific checker unchanged/unexecuted.')
