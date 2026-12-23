from pathlib import Path
import sys,re,email.parser,hashlib,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E844_io import write,sha,now,scalar
site=R/'environments/kraken600_cpu_overlay/Lib/site-packages';package=site/'packaging';info=site/'packaging-24.2.dist-info';out='results/operations/packaging242_tooling_identity_20261019';(R/out).mkdir();(R/out/'raw').mkdir();rows=[];total=0
for i,path in enumerate(sorted([*(p for p in package.rglob('*') if p.is_file() and '__pycache__'not in p.parts and p.suffix!='.pyc'),info/'METADATA',info/'RECORD'])):
 assert path.resolve().is_relative_to(site.resolve()) and path.is_file();b=path.read_bytes();total+=len(b);assert i<512 and total<=16*1024**2
 dest=out+'/raw/'+str(i).zfill(3)+'_'+path.name+'.source_bytes';(R/dest).open('xb').write(b);rows.append(dict(path=path.resolve().as_posix(),bytes=len(b),SHA256=hashlib.sha256(b).hexdigest(),raw_project_copy=dest,raw_copy_SHA256=sha(dest),semantically_unreviewed_source_bytes=True))
text=scalar((info/'METADATA').read_bytes().decode('utf8'));m=email.parser.Parser().parsestr(text,headersonly=True);assert re.findall(r'^Name: ([^\r\n]+)\r?$',text,re.M)==['packaging'] and re.findall(r'^Version: ([^\r\n]+)\r?$',text,re.M)==['24.2'] and m['Name']=='packaging' and m['Version']=='24.2'
write(out+'/inventory.json',dict(utc=now(),distribution='packaging',version='24.2',package_root=package.resolve().as_posix(),site=site.resolve().as_posix(),files=rows,total_bytes=total,raw_sources_preserved_no_import_or_semantic_body_review=True,no_requests_or_target_package_execution=True,shared_project_lineage_with26_3_not_fully_independent_implementation=True))
report='reports/PACKAGING242_REFERENCE_TOOLING_IDENTITY_NOTE.md';(R/report).open('x',encoding='utf8').write('''# Packaging24.2 reference-tooling identity

19 October2026. Operational preparation, no dependency-marker evaluation.

## Plain-language explanation

**Question and approach.** Which exact older requirement/marker tooling can
cross-check the existing packaging26.3 implementation? We copied and hashed
all selected non-bytecode files and raw METADATA/RECORD from the already present
project overlay. Name/version were checked with two header methods. No import,
installation, code-body review, source requirement evaluation or request occurred.

**Finding and limits.** Current packaging24.2 bytes are preserved separately.
Both versions come from the same project and may share semantic bugs; version
agreement alone is not a fully independent grammar proof. A prospective protocol
must include manually expected synthetic marker/specifier cases and declare that
limitation. This is selected current-byte identity, not publisher/OS attestation.

**Next step.** Register explicit target-environment dependency closure before
using either parser on retained source requirements. Preserve E867original
summary-cap stop and do not repeat or shorten its human header projection.
''')
write(out+'/artifact_manifest.json',dict(utc=now(),bindings={**{x['raw_project_copy']:x['raw_copy_SHA256'] for x in rows},out+'/inventory.json':sha(out+'/inventory.json'),report:sha(report),'tools/inventory_packaging242_tooling_OP.py':sha('tools/inventory_packaging242_tooling_OP.py')},no_package_import_or_dependency_evaluation=True));print(json.dumps(dict(status='CURRENT_TOOLING_BYTES_PRESERVED',files=len(rows),bytes=total,version='24.2')))
