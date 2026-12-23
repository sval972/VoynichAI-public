from tools import E853_io as io

def verify(rows,value,complete,result):
 io.scalar(value);io.scalar(result)
 if set(value)!={'pairs','unlinked_image_PDF_pages','unlinked_printed_name_references','unknowns'} or not isinstance(value['unknowns'],list) or any(type(s)!=str for s in value['unknowns']):return False
 pages=[r for r in rows if r['view_status']=='COMPLETE'];images=[r['PDF_page'] for r in pages if r['plate_or_plant_image_visible']=='YES'];labels=[];ids={}
 for r in pages:
  for index,x in enumerate(r['visible_literals']):
   if x['basis']!='PRINTED_PUBLICATION' or x['confidence']!='HIGH':continue
   ref={'PDF_page':r['PDF_page'],'literal_index':index,'text':x['text']}
   if x['role']=='PLANT_LABEL':labels.append(ref)
   if x['role']=='PLATE_IDENTIFIER' and len(x['text'])<=32:
    runs=[];current=''
    for c in x['text']+' ':
     if '0'<=c<='9':current+=c
     elif current:runs.append(current);current=''
    if len(runs)==1 and 0<int(runs[0])<10000:ids.setdefault(int(runs[0]),[]).append(ref)
 pairs=[];ambiguous=[];conflicts=[]
 for n,refs in sorted(ids.items()):
  image_refs=[r for r in refs if r['PDF_page']in images];name_refs=[(r,l) for r in refs for l in labels if l['PDF_page']==r['PDF_page']]
  if len(image_refs)==1 and len(name_refs)==1:
   pairs.append(dict(illustration_PDF_page=image_refs[0]['PDF_page'],name_literal=name_refs[0][1],plate_id_on_image=image_refs[0],plate_id_by_name=name_refs[0][0],plate_number=n))
  elif image_refs or name_refs:
   ambiguous.append(n)
   if len(image_refs)>1 or len(name_refs)>1:conflicts.append(n)
 if len(set(x['illustration_PDF_page'] for x in pairs))!=len(pairs):return False
 used_images=[p['illustration_PDF_page'] for p in pairs];used_names=[p['name_literal'] for p in pairs];unlinked_images=[n for n in images if n not in used_images];unlinked_names=[x for x in labels if x not in used_names]
 if value['pairs']!=pairs or value['unlinked_image_PDF_pages']!=unlinked_images or value['unlinked_printed_name_references']!=unlinked_names:return False
 expected=dict(P2='AT_LEAST_TWO_SOURCE_LINKED_CONTROL_CANDIDATES' if complete and len(pairs)>=2 and not conflicts else 'NOT_READY_OR_PARTIAL',complete_window=complete,source_linked_pairs=pairs,pair_count=len(pairs),ambiguous_or_incomplete_plate_numbers=ambiguous,conflicting_plate_numbers=conflicts,unlinked_image_PDF_pages=unlinked_images,unlinked_printed_name_references=unlinked_names,prediction_atleast_two_pairs=complete and len(pairs)>=2,prediction_image_without_readable_printed_name=any(r['PDF_page']in images and r['plant_label_visible']=='NO' for r in pages),image_without_name_prediction_window_complete=complete,no_botanical_truth_model_or_native_admission=True)
 return result==expected
