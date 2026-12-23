from pathlib import PureWindowsPath
from collections import Counter

def analyze(p,q,inventory,sites):
 selected=[(i,r) for i,r in enumerate(p['loaded_module_files']) if r['kind']=='SELECTED_SITE_FILE'];assert len(selected)<=10000 and len(inventory['unique_files'])<=30000
 index={r['path'].casefold():r for r in inventory['unique_files']};assert len(index)==len(inventory['unique_files']) and len(selected)==len(q['loaded_selected_checks'])
 rows=[];groups=Counter();paths={};categories=Counter()
 for (ordinal,row),ref in zip(selected,q['loaded_selected_checks']):
  path=row['path'];fresh=ref['fresh'];assert path==fresh['path'] and row['module']==ref['module'];key=path.casefold();expected=index.get(key)
  pieces=path.replace('\\','/').split('/');assert len(pieces[0])==2 and pieces[0][0].isalpha() and pieces[0][1]==':' and all(c not in ['.','..',''] for c in pieces)
  matches=[]
  for i,site in enumerate(sites):
   try:relative=PureWindowsPath(path).relative_to(PureWindowsPath(site))
   except ValueError:continue
   assert relative.parts and all(c not in ['.','..'] for c in relative.parts);matches.append((i,relative.parts[0]))
  assert len(matches)==1;site,component=matches[0]
  if expected is None:category='ABSENT_FROZEN_INDEX'
  elif row['bytes']!=expected['bytes'] or row['SHA256']!=expected['SHA256'] or fresh['bytes']!=expected['bytes'] or fresh['SHA256']!=expected['SHA256']:category='RETAINED_IDENTITY_DISAGREEMENT'
  elif row['inventory_match']is not True or row['issue']is not None or fresh['inventory_match']is not True or fresh['issue']is not None or ref['producer_agrees']is not True:category='FLAG_OR_ISSUE_ONLY'
  else:category='AGREES'
  categories[category]+=1
  item=dict(ordinal=ordinal,module=row['module'],path=path,site_index=site,first_relative_component=component,category=category,producer_identity=dict(bytes=row['bytes'],SHA256=row['SHA256'],inventory_match=row['inventory_match'],issue=row['issue']),reference_identity=fresh,reference_producer_agrees=ref['producer_agrees'],index_identity=expected)
  rows.append(item);paths.setdefault(key,dict(path=path,modules=[],categories=set()));paths[key]['modules'].append(row['module']);paths[key]['categories'].add(category)
  if category!='AGREES':groups[(site,component,category)]+=1
 failures=[r for r in rows if r['category']!='AGREES'];unique_fail={r['path'].casefold() for r in failures};path_rows=[dict(path=v['path'],modules=v['modules'],categories=sorted(v['categories'])) for _,v in sorted(paths.items())]
 denials=[]
 for i,r in enumerate(p['denied_audit_attempts']):
  command=any(r.get(k)is not None for k in ['command','argv','args','executable']);callsite=any(r.get(k)is not None for k in ['stack','traceback','callsite','stage']);denials.append(dict(ordinal=i,retained=r,command_provenance='AVAILABLE_IN_RETAINED_FIELDS' if command else 'UNKNOWN_NOT_RECORDED',callsite_provenance='AVAILABLE_IN_RETAINED_FIELDS' if callsite else 'UNKNOWN_NOT_RECORDED'))
 return dict(selected_rows=len(rows),distinct_casefolded_path_strings=len(paths),row_category_counts=dict(sorted(categories.items())),failed_rows=len(failures),distinct_failed_path_strings=len(unique_fail),failure_groups=[dict(site_index=s,first_relative_component=c,category=k,rows=n) for (s,c,k),n in sorted(groups.items())],failure_rows=failures,path_multiplicities=path_rows,denials=denials,prediction_absent=categories['ABSENT_FROZEN_INDEX']>0,prediction_denied_provenance_unknown=bool(denials) and all(r['command_provenance']==r['callsite_provenance']=='UNKNOWN_NOT_RECORDED' for r in denials),referenced_payload_stat_resolve_readlink_body_reads=0,new_target_imports_or_process_exceptions=0,not_fresh_file_hash_or_physical_file_uniqueness=True)
