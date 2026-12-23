"""Seal completed E026 report and artifacts without changing run/validation logs."""
import json,re,sys
from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.verify_generator_build import main,h,read
main()
docs=['experiments/E026_build_protocol_v1.md','reports/E026_GENERATOR_BUILD_REPORT.md','experiments/E027_design_brief.md'];links=0
for name in docs:
 p=R/name;s=p.read_text(encoding='utf-8-sig');assert '## Plain-language explanation' in s
 for x in re.findall(r'\]\(([^)]+)\)',s):
  if '://' in x or x.startswith('#'):continue
  q=(p.parent/x.split('#')[0]).resolve();assert q.is_relative_to(R) and q.exists(),(name,x);links+=1
paths=docs+['tools/run_generator_build.py','tools/verify_generator_build.py','tools/seal_generator_build.py','results/E026/v1/manifest.json','results/E026/v1/validation.json']+[p.relative_to(R).as_posix() for p in (R/'logs/E026').glob('*') if p.is_file()]
seal=R/'results/E026/report_artifact_manifest.json';payload={'status':'pass','local_links':links,'hashes':{p:h(R/p) for p in paths}}
if seal.exists():assert read(seal)==payload;print('E026 existing seal verified')
else:seal.write_text(json.dumps(payload,indent=2)+'\n',encoding='utf-8');print('E026 report sealed',len(paths),'files')
