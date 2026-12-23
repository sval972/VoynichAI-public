from pathlib import Path
import sys,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import write,sha,now
assert not(R/'data/metadata/E1045_qualification.json').exists()and not(R/'results/E1045/v1/qualification/v1').exists()and not(R/'results/E1045/v1/run').exists()
s=(R/'tools/qualify_E1045.py').read_text();assert s.count('else2')==1;s=s.replace('else2','else 2').replace("root=io.BASE+'/qualification/v1'","root=io.BASE+'/qualification/v2'").replace("'data/metadata/E1045_qualification.json'","'data/metadata/E1045_qualification_v2.json'");ast.parse(s);(R/'tools/qualify_E1045_v2.py').open('x',encoding='utf8',newline='\n').write(s)
p=R/'tools/E1045_lifecycle.py';s=p.read_text().replace("q=io.read('data/metadata/E1045_qualification.json')","q=io.read('data/metadata/E1045_qualification_v2.json')").replace("io.guard('OP_E1045_qualification_v1')","io.guard('OP_E1045_qualification_v2')");ast.parse(s);p.write_text(s,encoding='utf8',newline='\n')
for p in (R/'tools').glob('*E1045*.py'):
 if p.name!='qualify_E1045.py':ast.parse(p.read_text())
write('data/metadata/E1045_qualifier_syntax_v2_note.json',dict(utc=now(),kind='OWNED_QUALIFIER_SYNTAX_CORRECTION_BEFORE_TESTS_OR_SOURCE',original_qualifier='tools/qualify_E1045.py',original_qualifier_SHA256=sha('tools/qualify_E1045.py'),original_failure_guard_SHA256=sha('logs/storage_resume_2026_10_03/OP_E1045_qualification_v1_guard.json'),original_failure_log_SHA256=sha('logs/storage_resume_2026_10_03/OP_E1045_qualification_v1.log'),reason='Missing space in owned conditional-expression else 2 prevented parsing.',active_qualifier='tools/qualify_E1045_v2.py',active_qualifier_SHA256=sha('tools/qualify_E1045_v2.py'),original_missing_qualification='data/metadata/E1045_qualification.json',original_missing_fixture_root='results/E1045/v1/qualification/v1',original_missing_remain_absent=True,tests_or_source_runs_in_original=0,scientific_algorithms_and_protocol_unchanged=True))
print('E1045 owned qualifier v2 syntax prepared; original failed source/log/guard and absent outputs preserved; all active modules parse.')
