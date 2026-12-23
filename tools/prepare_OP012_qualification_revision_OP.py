from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import local,read,write,sha,now
assert not local('data/metadata/OP012_qualification.json').exists()and not local('data/metadata/OP012_code_freeze.json').exists()and not local('results/OP012/v1/projection_intent.json').exists();root=local('results/OP012/source_free_failure_v1');root.mkdir(exist_ok=False);snap={}
for p in sorted((R/'tools').glob('*OP012*.py')):
 q=root/p.name;q.open('xb').write(p.read_bytes());snap[p.relative_to(R).as_posix()]=dict(copy=q.relative_to(R).as_posix(),SHA256=sha(q.relative_to(R).as_posix()))
write('data/metadata/OP012_pre_source_qualification_failure.json',dict(utc=now(),original_qualification_manifest_absent=True,original_freeze_absent=True,actual_metadata_projection_started=False,failure='Owned lookup test expected uppercase URI scheme to be an eligible miss; literal contract correctly rejected it.',qualified_instrument_contract_not_weakened=True,original_code_snapshots=snap,prospective_boundary_tightening='No private E1053 aggregate/return loading by OP012; explicit missing-path stat checks only.',no_actual_source_or_private_view_replayed=True))
p=local('tools/OP012_io.py');text=p.read_text(encoding='utf8');old=' from tools.E1053_partial_preservation import check\n assert check()';assert text.count(old)==2;text=text.replace(old,' assert no_partial_backfill()');p.write_text(text,encoding='utf8',newline='\n')
q=local('tools/qualify_OP012.py').read_text(encoding='utf8').replace("qualification/v1'","qualification/v2'").replace('data/metadata/OP012_qualification.json','data/metadata/OP012_qualification_v2.json').replace('(URL.upper(),None,0)',"(URL.replace('example','EXAMPLE'),None,0)").replace("raw=b'{\"other\":\"\\ud800\"}'","raw=br'{\"other\":\"\\ud800\"}'").replace("raw=b'{\"\\ud800\":0}'","raw=br'{\"\\ud800\":0}'")
extra="""check('missing_partial_paths_accepted',io.no_partial_backfill(lambda p:False))
for missing in io.E1053_MISSING:
 try:io.no_partial_backfill(lambda p:p==missing);ok=False
 except Exception:ok=True
 check('missing_partial_path_reject_'+missing,ok)
""";q=q.replace('io.storage();paths=',extra+'io.storage();paths=');local('tools/qualify_OP012_v2.py').open('x',encoding='utf8',newline='\n').write(q)
p=local('tools/OP012_lifecycle.py');text=p.read_text(encoding='utf8').replace('OP012_qualification.json','OP012_qualification_v2.json').replace('OP_OP012_qualification_v1','OP_OP012_qualification_v2');p.write_text(text,encoding='utf8',newline='\n')
local('experiments/OP012_PRE_SOURCE_QUALIFICATION_REVISION.md').open('x',encoding='utf8',newline='\n').write('# OP012 — Pre-source qualification revision\n\nThe first qualifier correctly encountered a literal-scheme refusal where its\nfixture expected an eligible miss. No source projection/freeze or private source\nview had run. All original code, fixture outputs and failed guard remain.\nVersion2 changes the miss test to host-case variation while retaining lowercase\nscheme; invalid-scheme tests remain refusals. Raw bytes fixture literals also\navoid a Python escape SyntaxWarning without changing their bytes.\nBefore source use, the verifier is tightened to stat the six known E1053missing\nnormal paths without loading its private aggregate/audit/tool return. This\npreservation invariant is separately exercised in v2. The full qualifier repeats,\nwith original walkers and URL/hash/source-view rules unchanged.\n')
print('OP012 original pre-source qualification failure/code preserved; full v2 qualification prepared.')
