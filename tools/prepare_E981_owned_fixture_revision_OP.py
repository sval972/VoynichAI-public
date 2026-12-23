from pathlib import Path
import sys,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import write,sha,now
assert not(R/'data/metadata/E981_stage_manifest.json').exists();folder=R/'results/E981/prequalification';folder.mkdir(parents=True,exist_ok=False);changes=[]
for name in ['tools/E981_zip_cases.txt','tools/qualify_E981.py']:
 p=R/name;b=p.read_bytes();old=sha(p);(folder/(p.name+'.initial-unrun')).open('xb').write(b);s=b.decode();start=s.index("('unsafe slash',");end=s.index('),',start)+2;s=s[:start]+s[end:]
 at=s.index('for label,opts in ');s=s[:at]+'''raw=make_zip(entries(['dir/Owned - A.txt','Owned - B.txt']));changed=bytearray(raw);pos=raw.find(b'PK\\x01\\x02')+46;assert changed[pos+3]==47;changed[pos+3]=92;metadata('raw backslash not sanitized',bytes(changed),IDS,False)
raw=make_zip(entries());changed=bytearray(raw);changed[raw.find(b'PK\\x01\\x02')+46]=0;metadata('NUL central name',bytes(changed),IDS,bad=True)
'''+s[at:]
 if p.suffix=='.py':ast.parse(s)
 p.write_bytes(s.encode());changes.append(dict(path=name,old_SHA256=old,new_SHA256=sha(p)))
write('data/metadata/E981_owned_fixture_revision.json',dict(utc=now(),changes=changes,before_manifest_qualification_freeze_or_source=True,initial_unrun_editions_preserved=True,reason='Installed ZIP writer sanitizes input backslashes before serialization; construct the intended raw central-header backslash directly and add raw NUL-name refusal.',scientific_source_or_mapping_criteria_unchanged=True))
print('E981 unrun owned filename fixture corrected before qualification; no source or criterion change.')
