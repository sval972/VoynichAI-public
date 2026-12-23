from pathlib import Path
import sys,ast,re,hashlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import write,sha,now
assert not(R/'data/metadata/E970_stage_manifest.json').exists()and not(R/'data/metadata/E970_code_freeze.json').exists()and not(R/'results/E970/v1').exists()
paths=[p for p in(R/'tools').glob('*E970*.py')if p.name not in ['register_E970.py','prepare_E970_prequalification_revision_OP.py']]+[R/'data/metadata/E970_capture_code.js.txt',R/'data/metadata/E970_code_preparation.json']
folder=R/'results/E970/prequalification_code_editions/v1';folder.mkdir(parents=True,exist_ok=False);archived={}
for p in paths:
 rel=p.relative_to(R).as_posix();dest=folder/rel;dest.parent.mkdir(parents=True,exist_ok=True);dest.open('xb').write(p.read_bytes());archived[rel]=dict(sha256=sha(rel),archive=dest.relative_to(R).as_posix())
s=(R/'tools/prepare_E970_code_OP.py').read_bytes().decode();needle="('ars','cognitive'),";assert needle in s;s=s.replace(needle,'');needle=' if name==\'E965_io.py\':';assert needle in s;s=s.replace(needle," s=re.sub(r'(?<![A-Za-z0-9_])ars(?![A-Za-z0-9_])','cognitive',s)\n"+needle);s=s.replace('import sys,ast,json','import sys,ast,json,re').replace(".open('xb').write(",'.write_bytes(').replace('data/metadata/E970_code_preparation.json','data/metadata/E970_code_preparation_v2.json');ast.parse(s);exec(compile(s,'<prospective_E970_prequalification_rebuild>','exec'),{'__file__':str(R/'tools/prepare_E970_code_OP.py'),'__name__':'__main__'})
for p in(R/'tools').glob('*E970*.py'):ast.parse(p.read_bytes().decode())
assert 'window_scalars' in(R/'tools/E970_project_A.py').read_bytes().decode()and 'ast.parse('in(R/'tools/freeze_E970.py').read_bytes().decode()
write('data/metadata/E970_prequalification_revision.json',dict(utc=now(),reason='Unbounded lowercase ars substitution changed unrelated identifiers such as scalars and ast.parse. Detected on code inspection before stage manifest, qualification or source.',first_editions=archived,correction='Replace lowercase ars only as an ASCII standalone token; uppercase title and other literals unchanged.',criterion_or_source_url_unchanged=True,before_any_qualification_freeze_or_source=True,original_preparation_guard_success_not_claim_of_correct_code=True,not_an_experiment_source_partial=True))
print('E970 prequalification substitution defect corrected prospectively; exact first code editions archived, no source or criterion change.')
