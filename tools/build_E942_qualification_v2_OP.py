from pathlib import Path
import sys,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
a=read('data/metadata/E942_amendment1.json');assert a['before_actual_source_freeze_launch_or_reading']
p=R/'tools/qualify_E942.py';text=p.read_text('utf8').replace("q=io.BASE+'/qualification';","q=io.BASE+'/qualification/v2';").replace("io.BASE+'/qualification.json'","io.BASE+'/qualification_v2.json'");assert text!=p.read_text('utf8');ast.parse(text);(R/'tools/qualify_E942_v2.py').open('x',encoding='utf8',newline='\n').write(text)
write('data/metadata/E942_qualification_v2_lineage.json',dict(utc=now(),original_qualifier_SHA256=sha('tools/qualify_E942.py'),new_qualifier_SHA256=sha('tools/qualify_E942_v2.py'),only_qualification_subtree_and_output_path_changed=True,predicate_and_fixtures_unchanged=True,original_failed_owned_evidence_preserved=True))
print('E942 v2 fresh qualification harness created; source and scientific criteria unchanged.')
