from pathlib import Path
import sys,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import write,sha,now
assert not(R/'data/metadata/E974_stage_manifest.json').exists()
p=R/'tools/qualify_E974.py';old=p.read_bytes();folder=R/'results/E974/prequalification';folder.mkdir(parents=True,exist_ok=False);archive=folder/'qualify_E974_initial.py';archive.open('xb').write(old);s=old.decode()
for a,b in [('Cognitive_Optimization','Cipher_Instructions'),('Cognitivex','Cipherx'),('xOptimization','xInstructions'),('Optimizationx','Instructionsx')]:
 assert a in s,a;s=s.replace(a,b)
ast.parse(s);p.write_bytes(s.encode());write('data/metadata/E974_boundary_fixture_preparation.json',dict(utc=now(),original_qualifier_archive=archive.relative_to(R).as_posix(),original_SHA256=sha(archive.relative_to(R)),new_SHA256=sha('tools/qualify_E974.py'),reason='Whole-token template substitution left embedded negative fixtures on old words; replace only owned negative examples before any qualification/manifest/freeze/source.',predicate_protocol_and_expected_verdicts_unchanged=True,no_source_or_actual_evaluation=True));print('E974 embedded negative boundary fixtures prospectively updated; first unrun qualifier preserved.')
