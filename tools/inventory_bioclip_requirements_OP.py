"""Bounded installed-distribution metadata only; no target-package imports."""
from pathlib import Path
import sys,json,hashlib,importlib.metadata,re
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E844_io import read,write,sha,now,scalar
OUT='results/operations/bioclip_requirement_inventory_20261019';(R/OUT).mkdir(parents=True);(R/OUT/'raw').mkdir()
canonical=lambda s:re.sub('[-_.]+','-',s).lower()
assert canonical('HuggingFace_Hub')=='huggingface-hub' and re.match('[A-Za-z0-9][A-Za-z0-9_.-]*','torch >=1.9.0')[0]=='torch'
api=read('results/LR161/v1/independent_audit.json');assert api['P0']=='PASS_SCOPED_PROVENANCE';strings=api['analyses'][0]['projection']['metadata']['requires_dist'];names=[]
for text in strings:
 m=re.match('[A-Za-z0-9][A-Za-z0-9_.-]*',text)
 if not m:raise ValueError('unsupported dependency prefix')
 names.append(canonical(m[0]))
targets=sorted(set(names)|{'numpy','pillow','safetensors','packaging','filelock','pyyaml','typing-extensions','requests'});profiles=[];raws={};counter=0
prior=read('results/operations/bioclip_software_inventory_20261019/inventory.json')
for previous in prior['selected_profiles']:
 root=Path(previous['root']);site=root/'Lib/site-packages';rows=[]
 if site.is_dir():
  for d in importlib.metadata.distributions(path=[str(site)]):
   name=d.metadata.get('Name') or ''
   if canonical(name)not in targets:continue
   path=Path(d._path)/'METADATA'
   if not path.is_file() or path.stat().st_size>1048576:raise ValueError('selected METADATA missing/oversize: '+str(path))
   b=path.read_bytes();text=scalar(b.decode('utf8',errors='strict'));n=re.findall(r'^Name: ([^\r\n]+)\r?$',text,re.M);v=re.findall(r'^Version: ([^\r\n]+)\r?$',text,re.M)
   assert len(n)==len(v)==1 and n[0]==name and v[0]==d.version,'header disagreement'
   dest=OUT+'/raw/'+str(counter).zfill(3)+'_'+canonical(name)+'_METADATA.txt';counter+=1;(R/dest).open('xb').write(b);raws[dest]=sha(dest)
   rows.append(dict(name=name,canonical_name=canonical(name),version=d.version,source_METADATA_path=path.as_posix(),source_METADATA_sha256=hashlib.sha256(b).hexdigest(),raw_project_copy=dest,requires_python=d.metadata.get('Requires-Python'),declared_Requires_Dist=d.metadata.get_all('Requires-Dist') or [],metadata_header_parser_not_byte_verbatim=True,independent_Name_Version_header_check=True))
 profiles.append(dict(root=root.as_posix(),site_exists=site.is_dir(),selected_distributions=sorted(rows,key=lambda x:x['canonical_name']),not_found_in_this_direct_site=sorted(set(targets)-{x['canonical_name'] for x in rows}),inherited_system_sites_import_order_or_actual_compatibility_not_resolved=True))
value=dict(utc=now(),PyPI_requirement_source_sha256=sha('results/LR161/v1/independent_audit.json'),raw_requirement_strings=strings,leading_names_only_no_PEP508_marker_or_specifier_resolution=sorted(set(names)),additional_runtime_metadata_names=sorted(set(targets)-set(names)),selected_profiles=profiles,raw_copies=raws,no_target_package_import_install_environment_mutation_or_network=True,no_model_weights_pixel_or_native=True,no_global_absence_or_runtime_compatibility_claim=True)
write(OUT+'/inventory.json',value)
report='reports/BIOCLIP_REQUIREMENT_METADATA_INVENTORY_NOTE.md'
body='''# Selected local dependency metadata for the proposed OpenCLIP control

19October2026. Operational inventory, no model experiment.

## Plain-language explanation

The package metadata names dependencies without freezing most versions. We
checked selected existing Python environments for those distribution records,
so later runtime work can reuse verified local material instead of installing
an unspecified latest dependency set. No target package was imported, no model
ran and no environment was changed. We preserved every selected raw METADATA
file as a project-local copy and checked its Name/Version header independently
against the standard-library metadata reader.

These are installed-distribution claims, not proven import compatibility.
Direct environment sites are listed separately; inherited system sites and
import order have not been resolved. “Not found” applies only to each selected
site, not the entire machine. Requirement-name extraction does not resolve
version specifiers, extras or platform markers; training-only strings are not
silently installed as inference requirements. Header parsing may unfold fields;
the preserved raw bytes/checksums remain authoritative.

The next step is exact wheel-byte verification and bounded source inspection,
then a separately frozen local runtime using an explicit dependency plan and
source-free CPU correctness checks. No native data or cloud resources are needed.

## Selected direct-site records

'''
for p in profiles:
 body+='\n### '+p['root']+'\n\n'
 body+=('\n'.join('- '+r['canonical_name']+' '+r['version'] for r in p['selected_distributions']) or 'No selected distributions found in this direct site.')+'\n'
(R/report).open('x',encoding='utf8').write(body)
write(OUT+'/artifact_manifest.json',dict(utc=now(),scope='SELECTED_INSTALLED_METADATA_ONLY_NOT_RUNTIME_OR_MODEL_VERIFICATION',bindings={**raws,OUT+'/inventory.json':sha(OUT+'/inventory.json'),report:sha(report),'tools/inventory_bioclip_requirements_OP.py':sha('tools/inventory_bioclip_requirements_OP.py'),'results/operations/bioclip_software_inventory_20261019/inventory.json':sha('results/operations/bioclip_software_inventory_20261019/inventory.json'),'results/LR161/v1/independent_audit.json':sha('results/LR161/v1/independent_audit.json')},no_package_code_or_model_import=True));print(json.dumps(dict(profiles=len(profiles),selected_metadata_files=counter,records=[dict(root=p['root'],versions={r['canonical_name']:r['version'] for r in p['selected_distributions']}) for p in profiles]),indent=2))
