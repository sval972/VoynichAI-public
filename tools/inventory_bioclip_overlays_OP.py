"""Bounded project overlay METADATA inventory; no target imports or changes."""
from pathlib import Path
import sys,re,json,hashlib,email.parser,importlib.metadata
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E844_io import read,write,sha,now,scalar
OUT='results/operations/bioclip_overlay_inventory_20261019';root=R/OUT;root.mkdir();(root/'raw').mkdir()
old=read('results/operations/bioclip_requirement_inventory_20261019/inventory.json');targets=set(old['leading_names_only_no_PEP508_marker_or_specifier_resolution'])|set(old['additional_runtime_metadata_names']);canonical=lambda s:re.sub('[-_.]+','-',s).lower();profiles=[];copies={};count=0
for env in sorted((R/'environments').iterdir()):
 if not env.is_dir() or not env.resolve().is_relative_to(R):continue
 for site in [env,env/'Lib/site-packages',env/'site-packages']:
  if not site.is_dir():continue
  found=[];unread=[]
  try:entries=sorted(site.glob('*.dist-info'))
  except PermissionError as e:profiles.append(dict(site=site.relative_to(R).as_posix(),status='UNREADABLE',error=str(e)));continue
  for entry in entries:
   if not any(canonical(entry.name).startswith(t+'-') for t in targets):continue
   path=entry/'METADATA'
   try:
    if path.stat().st_size>1048576:raise ValueError('METADATA cap')
    b=path.read_bytes()
   except PermissionError as e:unread.append(dict(path=path.relative_to(R).as_posix(),status='UNREADABLE',error=str(e)));continue
   text=scalar(b.decode('utf8',errors='strict'));m=email.parser.Parser().parsestr(text,headersonly=True);names=re.findall(r'^Name: ([^\r\n]+)\r?$',text,re.M);versions=re.findall(r'^Version: ([^\r\n]+)\r?$',text,re.M);assert len(names)==len(versions)==1 and names[0]==m['Name'] and versions[0]==m['Version'];name=canonical(names[0])
   if name not in targets:continue
   d=importlib.metadata.PathDistribution(entry);assert d.metadata['Name']==names[0] and d.version==versions[0]
   dest=OUT+'/raw/'+str(count).zfill(3)+'_'+name+'_METADATA.txt';count+=1;(R/dest).open('xb').write(b);copies[dest]=sha(dest)
   found.append(dict(name=name,version=versions[0],source=path.relative_to(R).as_posix(),source_SHA256=hashlib.sha256(b).hexdigest(),raw_copy=dest,requires_python=m.get('Requires-Python'),requires_dist=m.get_all('Requires-Dist') or []))
  profiles.append(dict(site=site.relative_to(R).as_posix(),status='DIRECT_METADATA_ONLY',selected_records=found,unreadable_selected=unread,not_found_in_accessible_selected_entries=sorted(targets-{x['name'] for x in found}),missing_not_global_absence=True))
write(OUT+'/inventory.json',dict(utc=now(),prior_inventory_sha256=sha('results/operations/bioclip_requirement_inventory_20261019/inventory.json'),profiles=profiles,selected_raw_copies=count,targets=sorted(targets),no_target_import_install_execution_network_or_model=True,no_global_absence_or_compatibility_claim=True,permission_errors_preserved_not_bypassed=True))
report='reports/BIOCLIP_PROJECT_OVERLAY_METADATA_NOTE.md';body='''# Additional project-overlay dependency metadata

19 October 2026. Operational inventory, no model experiment.

## Plain-language explanation

The earlier inventory checked four direct environment sites. This checks each
immediate project environment plus its conventional Lib/site-packages and
site-packages locations, including overlays without pyvenv.cfg. It reads only
selected distribution metadata, preserving raw copies and hashes and checking
Name/Version with header regular expressions and standard metadata readers.
No target package is imported, no environment is changed and no model runs.

Unreadable entries are recorded as unknown; not-found applies only to accessible
selected entries. Permission restrictions are not bypassed. Distribution records
do not prove import order, ABI/CPU compatibility or resolved dependency markers.
Separate sites/versions remain separate. The next step is an explicit dependency
plan and separately registered CPU qualification; no native data is needed.

## Direct-site findings

'''
for p in profiles:
 body+='\n### '+p['site']+'\n\n'
 body+='\n'.join('- '+r['name']+' '+r['version'] for r in p.get('selected_records',[])) or 'No accessible selected records.'
 body+='\nUnreadable selected entries: '+str(len(p.get('unreadable_selected',[])))+'.\n'
(R/report).open('x',encoding='utf8').write(body)
write(OUT+'/artifact_manifest.json',dict(utc=now(),bindings={**copies,OUT+'/inventory.json':sha(OUT+'/inventory.json'),report:sha(report),'tools/inventory_bioclip_overlays_OP.py':sha('tools/inventory_bioclip_overlays_OP.py'),'results/operations/bioclip_requirement_inventory_20261019/inventory.json':sha('results/operations/bioclip_requirement_inventory_20261019/inventory.json')},scope='PROJECT_OVERLAY_SELECTED_METADATA_NOT_RUNTIME_OR_GLOBAL_ABSENCE'))
print(json.dumps(dict(sites=len(profiles),raw_copies=count,records=[dict(site=p['site'],versions={r['name']:r['version'] for r in p.get('selected_records',[])},unreadable=len(p.get('unreadable_selected',[]))) for p in profiles]),indent=2))
