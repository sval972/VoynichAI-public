"""Separate list/string implementation; no import of the producer analyzer."""
def analyze(p,q,inventory,sites):
 observed=[]
 for i,r in enumerate(p['loaded_module_files']):
  if r['kind']=='SELECTED_SITE_FILE':observed.append((i,r))
 assert len(observed)<=10000 and len(inventory['unique_files'])<=30000 and len(observed)==len(q['loaded_selected_checks'])
 keys=[r['path'].casefold() for r in inventory['unique_files']];assert len(set(keys))==len(keys)
 references={}
 for i,f in enumerate(inventory['unique_files']):references[keys[i]]=f
 categories={};failures=[];all_paths={};grouped={};failed_paths=[]
 for index,((position,item),verification) in enumerate(zip(observed,q['loaded_selected_checks'])):
  path=item['path'];check=verification['fresh'];assert check['path']==path and verification['module']==item['module'];folded=path.casefold();belongs=[];pieces=path.replace('\\','/').split('/')
  assert pieces[0].endswith(':') and len(pieces[0])==2 and pieces[0][0].isalpha() and all(c not in ['.','..',''] for c in pieces)
  for n,site in enumerate(sites):
   prefix=site.replace('\\','/').rstrip('/').split('/')
   if len(pieces)>len(prefix) and [c.casefold() for c in pieces[:len(prefix)]]==[c.casefold() for c in prefix]:belongs.append((n,pieces[len(prefix)]))
  assert len(belongs)==1;site,component=belongs[0];expected=references.get(folded)
  if expected is None:category='ABSENT_FROZEN_INDEX'
  else:
   exact_identity=True
   for side in [item,check]:
    for field in ['bytes','SHA256']:
     if side[field]!=expected[field]:exact_identity=False
   exact_flags=all(side['inventory_match']is True and side['issue']is None for side in [item,check]) and verification['producer_agrees']is True
   category='RETAINED_IDENTITY_DISAGREEMENT' if not exact_identity else 'FLAG_OR_ISSUE_ONLY' if not exact_flags else 'AGREES'
  categories[category]=categories.get(category,0)+1
  if folded not in all_paths:all_paths[folded]=dict(path=path,modules=[],categories=[])
  all_paths[folded]['modules'].append(item['module'])
  if category not in all_paths[folded]['categories']:all_paths[folded]['categories'].append(category)
  if category!='AGREES':
   failures.append(dict(ordinal=position,module=item['module'],path=path,site_index=site,first_relative_component=component,category=category,producer_identity={k:item[k] for k in ['bytes','SHA256','inventory_match','issue']},reference_identity=check,reference_producer_agrees=verification['producer_agrees'],index_identity=expected));group=(site,component,category);grouped[group]=grouped.get(group,0)+1
   if folded not in failed_paths:failed_paths.append(folded)
 paths=[]
 for key in sorted(all_paths):
  v=all_paths[key];v['categories'].sort();paths.append(v)
 denials=[]
 for position,item in enumerate(p['denied_audit_attempts']):
  have_command=False;have_callsite=False
  for key,value in item.items():
   if value is not None:
    if key in ['command','argv','args','executable']:have_command=True
    if key in ['stack','traceback','callsite','stage']:have_callsite=True
  denials.append(dict(ordinal=position,retained=item,command_provenance='AVAILABLE_IN_RETAINED_FIELDS' if have_command else 'UNKNOWN_NOT_RECORDED',callsite_provenance='AVAILABLE_IN_RETAINED_FIELDS' if have_callsite else 'UNKNOWN_NOT_RECORDED'))
 return dict(selected_rows=len(observed),distinct_casefolded_path_strings=len(paths),row_category_counts={k:categories[k] for k in sorted(categories)},failed_rows=len(failures),distinct_failed_path_strings=len(failed_paths),failure_groups=[dict(site_index=k[0],first_relative_component=k[1],category=k[2],rows=grouped[k]) for k in sorted(grouped)],failure_rows=failures,path_multiplicities=paths,denials=denials,prediction_absent=categories.get('ABSENT_FROZEN_INDEX',0)>0,prediction_denied_provenance_unknown=bool(denials) and not any(r['command_provenance']!='UNKNOWN_NOT_RECORDED' or r['callsite_provenance']!='UNKNOWN_NOT_RECORDED' for r in denials),referenced_payload_stat_resolve_readlink_body_reads=0,new_target_imports_or_process_exceptions=0,not_fresh_file_hash_or_physical_file_uniqueness=True)
