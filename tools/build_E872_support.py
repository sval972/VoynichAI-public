from pathlib import Path
import sys,ast,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E844_io import read,write,sha,now
assert read('data/metadata/E872_preregistration.json')['early_generated_cache_exclusion_before_any_target_filesystem_access']
adapters=[];planned={}
def add(source,destination,changes):
 s=(R/source).read_text(encoding='utf8')
 for old,new in changes:
  assert s.count(old)==1,(source,old);s=s.replace(old,new,1)
 ast.parse(s,filename=destination);assert not (R/destination).exists();planned[destination]=s;adapters.append(dict(source=source,source_SHA256=sha(source),destination=destination,changes=[dict(old=a,new=b) for a,b in changes]))
for kind in ['producer','reference']:
 source='tools/E870_inventory_'+kind+'.py';dest='tools/E872_'+kind+'.py';s=(R/source).read_text(encoding='utf8');changes=[]
 changes.append(('from pathlib import Path','from pathlib import Path\nfrom tools.E871_'+kind+' import classify'))
 if kind=='producer':
  old="name,encoded,size=fields;path=record_path(profile,name);key=path.as_posix().casefold();excluded=path.suffix.lower()in ['.pyc','.pyo'] or '__pycache__'in [p.lower() for p in path.parts];duplicate=seen.get(name);seen.setdefault(name,ordinal)"
  new="name,encoded,size=fields;lexical=classify(profile['direct_site'],profile['allowed_payload_root'],name);excluded=lexical['generated_bytecode'];duplicate=seen.get(name);seen.setdefault(name,ordinal)\n   if lexical['classification']=='INVALID_PATH' or (not excluded and lexical['classification']!='IN_ROOT'):raise ValueError('invalid or outside non-cache lexical path')"
  changes.extend([(old,new),("   if excluded:n=digest=None;hash_status=size_status='EXCLUDED_GENERATED_BYTECODE'","   if excluded:path=None;n=digest=None;hash_status=size_status='EXCLUDED_GENERATED_BYTECODE'"),("   else:\n    if key not in cache:","   else:\n    path=record_path(profile,name);key=path.as_posix().casefold()\n    if key not in cache:"),("resolved_path=path.as_posix(),duplicate_literal_first_index=duplicate","resolved_path=None if excluded else path.as_posix(),lexical_normalized_path=lexical['normalized_path'],lexical_path_classification=lexical['classification'],duplicate_literal_first_index=duplicate")])
 else:
  old="name,encoded,size=fields;p=record_path(profile,name);key=p.as_posix().casefold();excluded=p.suffix.lower()in ('.pyc','.pyo') or any(part.lower()=='__pycache__' for part in p.parts);duplicate=seen[name] if name in seen else None"
  new="name,encoded,size=fields;lexical=classify(profile['direct_site'],profile['allowed_payload_root'],name);excluded=lexical['generated_bytecode'];duplicate=seen[name] if name in seen else None\n   if lexical['classification']=='INVALID_PATH' or (not excluded and lexical['classification']!='IN_ROOT'):raise ValueError('non-cache lexical boundary or invalid path')"
  changes.extend([(old,new),("   if excluded:n=digest=None;status=amount='EXCLUDED_GENERATED_BYTECODE'","   if excluded:p=None;n=digest=None;status=amount='EXCLUDED_GENERATED_BYTECODE'"),("   else:\n    remaining=", "   else:\n    p=record_path(profile,name);key=p.as_posix().casefold()\n    remaining="),("'resolved_path':p.as_posix(),'duplicate_literal_first_index':duplicate","'resolved_path':None if excluded else p.as_posix(),'lexical_normalized_path':lexical['normalized_path'],'lexical_path_classification':lexical['classification'],'duplicate_literal_first_index':duplicate")])
 add(source,dest,changes)
for source,dest in [('tools/E870_inventory_worker.py','tools/E872_worker.py'),('tools/run_E870_inventory.py','tools/run_E872.py'),('tools/E870_inventory_verify.py','tools/E872_verify.py'),('tools/qualify_E870_inventory.py','tools/qualify_E872_inventory.py'),('tools/qualify_E870_inventory_boundaries.py','tools/qualify_E872_boundaries.py')]:
 s=(R/source).read_text(encoding='utf8');changes=[]
 for old,new in [('E870_inventory_io','E872_io'),('E870_inventory_producer','E872_producer'),('E870_inventory_reference','E872_reference'),('E870_inventory_worker','E872_worker'),('run_E870_inventory','run_E872'),('E870_inventory_verify','E872_verify')]:
  if old in s:changes.append((old,new));s=s.replace(old,new)
 s=s.replace('/payload_inventory','/run');ast.parse(s,filename=dest);assert not (R/dest).exists();planned[dest]=s;adapters.append(dict(source=source,source_SHA256=sha(source),destination=dest,token_replacements=changes,payload_inventory_path_replaced_with_run=True))
# Provenance templates for the narrow-scope release/read/final orchestration.
for name in ['issue_E871_launch_permit.py','run_E871_final.py','prepare_E871_reading.py','record_E871_reading.py']:
 source='tools/'+name;dest='tools/'+name.replace('E871','E872');s=(R/source).read_text(encoding='utf8').replace('E871','E872');ast.parse(s,filename=dest);assert not (R/dest).exists();planned[dest]=s;adapters.append(dict(source=source,source_SHA256=sha(source),destination=dest,literal_scope_rename_only=True))
for path,s in planned.items():(R/path).open('x',encoding='utf8').write(s)
for a in adapters:a['destination_SHA256']=sha(a['destination'])
write('data/metadata/E872_support_build_manifest.json',dict(utc=now(),before_actual_payload_inventory=True,adapters=adapters,no_original_E870_E871_file_changed=True));print(json.dumps(dict(adapters=len(adapters),no_actual_payload_inventory=True)))
