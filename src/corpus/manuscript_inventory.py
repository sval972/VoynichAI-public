"""Exact documentary group inventory; no manuscript text/image loading or normalization."""
from collections import Counter,defaultdict
from pathlib import PurePosixPath

def inventory(rows,entries,exposed_keys):
 filename_count=Counter(z['fields']['filename'] for z in rows);xmls=defaultdict(list);jpgs=defaultdict(list)
 for e in entries:
  path=PurePosixPath(e['path'])
  if path.suffix=='.xml':xmls[path.name].append(dict(e))
  elif path.suffix=='.jpg':jpgs[path.name].append(dict(e))
 records=[];grouped=defaultdict(list)
 for row in rows:
  f=row['fields'];name=f['filename'];library=f['library'];shelfmark=f['Shelfmark'];complete=bool(library and shelfmark);key=(library,shelfmark) if complete else None;x=xmls.get(name,[]);jpgname=name[:-4]+'.jpg' if name.endswith('.xml') else None;j=jpgs.get(jpgname,[]);reasons=[]
  if filename_count[name]!=1:reasons.append('duplicate_catalogue_filename')
  if len(x)!=1:reasons.append('requires_unique_XML_member')
  if len(j)!=1:reasons.append('requires_unique_JPEG_member')
  if not name.endswith('.xml'):reasons.append('unexpected_catalogue_suffix')
  if not complete:reasons.append('incomplete_documentary_identity')
  rec=dict(catalogue_row=row,filename=name,documentary_key=list(key) if key else None,identity_complete=complete,XML_matches=x,JPEG_matches=j,unique_pair_ready=not any(k in reasons for k in ['duplicate_catalogue_filename','requires_unique_XML_member','requires_unique_JPEG_member','unexpected_catalogue_suffix']),association_reasons=reasons,author_role=f['test/train'],previous_group_exposure=key in exposed_keys if key else False);records.append(rec)
  if key:grouped[key].append(rec)
 groups=[];candidates=[]
 for key,items in sorted(grouped.items()):
  roles=sorted({z['author_role'] for z in items});reasons=[]
  if roles!=['train']:reasons.append('group_not_exclusively_author_train')
  if key in exposed_keys:reasons.append('already_exposed_documentary_group')
  pairs=sorted([z for z in items if z['unique_pair_ready']],key=lambda z:z['filename'])
  if not pairs:reasons.append('no_unique_XML_JPEG_pair')
  group=dict(documentary_key=list(key),catalogue_line_numbers=[z['catalogue_row']['line_number'] for z in items],author_roles=roles,rows=len(items),unique_pair_rows=len(pairs),previous_group_exposure=key in exposed_keys,planning_eligible=not reasons,planning_exclusion_reasons=reasons,independent_scribe_certified=False);groups.append(group)
  if not reasons:candidates.append(dict(documentary_key=list(key),filename=pairs[0]['filename'],catalogue_row=pairs[0]['catalogue_row'],XML_entry=pairs[0]['XML_matches'][0],JPEG_entry=pairs[0]['JPEG_matches'][0],author_role='train',new_pixels_or_text_acquired=False))
 candidates.sort(key=lambda z:(*z['documentary_key'],z['filename']))
 summary=dict(catalogue_rows=len(records),complete_identity_rows=sum(z['identity_complete'] for z in records),incomplete_identity_rows=sum(not z['identity_complete'] for z in records),unique_pair_rows=sum(z['unique_pair_ready'] for z in records),documentary_groups=len(groups),cross_author_role_groups=sum(len(z['author_roles'])>1 for z in groups),eligible_additional_author_train_groups=len(candidates),author_role_row_counts=dict(sorted(Counter(z['author_role'] for z in records).items())),library_row_counts=dict(sorted(Counter(z['catalogue_row']['fields']['library'] for z in records).items())),script_label_row_counts=dict(sorted(Counter(z['catalogue_row']['fields']['script_type'] for z in records).items())),date_missing_rows=sum(z['catalogue_row']['fields']['Date']=='' for z in records),primary_structural_data_gate_pass=len(candidates)>=4,selected_roster=min(4,len(candidates)),metadata_only=True,no_normalization_or_alias_merge=True,new_source_acquisition=False)
 return dict(records=records,groups=groups,candidates=candidates,roster=candidates[:4],summary=summary)
