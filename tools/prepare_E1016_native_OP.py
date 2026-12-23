from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import write,sha,now
old=(R/'tools/E1010_native.py').read_text();assert old.count('results/E1010/v1')==1;new=old.replace('results/E1010/v1','results/E1016/v1');(R/'tools/E1016_native.py').open('x',encoding='utf8',newline='\n').write(new)
write('data/metadata/E1016_native_namespace_transformation.json',dict(utc=now(),original_path='tools/E1010_native.py',original_SHA256=sha('tools/E1010_native.py'),new_path='tools/E1016_native.py',new_SHA256=sha('tools/E1016_native.py'),only_literal_replacement=['results/E1010/v1','results/E1016/v1'],requires_fresh_owned_execution_qualification=True,actual_new_payload_opens=0))
print('E1016 native capture namespace copy prepared; original unchanged; fresh qualification required.')
