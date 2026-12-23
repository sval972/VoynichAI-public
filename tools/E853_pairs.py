import re
from tools import E853_io as io

def analyze(rows,value,complete):
 io.scalar(value)
 if set(value)!=set(['pairs','unlinked_image_PDF_pages','unlinked_printed_name_references','unknowns']) or type(value['pairs'])is not list or type(value['unknowns'])is not list or any(type(x)is not str for x in value['unknowns']):raise ValueError('inventory schema')
 pages={r['PDF_page']:r for r in rows if r['view_status']=='COMPLETE'};images=[n for n,r in pages.items() if r['plate_or_plant_image_visible']=='YES'];names=[];identifiers=[]
 for n,row in pages.items():
  for i,x in enumerate(row['visible_literals']):
   if x['confidence']!='HIGH' or x['basis']!='PRINTED_PUBLICATION':continue
   ref=dict(PDF_page=n,literal_index=i,text=x['text'])
   if x['role']=='PLANT_LABEL':names.append(ref)
   if x['role']=='PLATE_IDENTIFIER' and len(x['text'])<=32:
    digits=re.findall('[0-9]+',x['text'])
    if len(digits)==1 and 1<=int(digits[0])<=9999:identifiers.append((int(digits[0]),ref))
 candidates={};ambiguous=[];conflicts=[]
 for number in sorted({n for n,_ in identifiers}):
  imageids=[ref for n,ref in identifiers if n==number and ref['PDF_page']in images];labelids=[(ref,name) for n,ref in identifiers if n==number for name in names if name['PDF_page']==ref['PDF_page']]
  if len(imageids)==len(labelids)==1:
   idbyname,name=labelids[0];candidates[number]=dict(illustration_PDF_page=imageids[0]['PDF_page'],name_literal=name,plate_id_on_image=imageids[0],plate_id_by_name=idbyname,plate_number=number)
  elif imageids or labelids:
   ambiguous.append(number)
   if len(imageids)>1 or len(labelids)>1:conflicts.append(number)
 if len({p['illustration_PDF_page'] for p in candidates.values()})!=len(candidates):raise ValueError('conflicting image candidates')
 expected=[candidates[n] for n in sorted(candidates)]
 if value['pairs']!=expected:raise ValueError('complete explicit pair inventory differs')
 linked_images={p['illustration_PDF_page'] for p in expected};linked_names=[p['name_literal'] for p in expected];unlinked_images=[n for n in images if n not in linked_images];unlinked_names=[r for r in names if r not in linked_names]
 if value['unlinked_image_PDF_pages']!=unlinked_images or value['unlinked_printed_name_references']!=unlinked_names:raise ValueError('unlinked inventory differs')
 eligible=complete and len(expected)>=2 and not conflicts
 return dict(P2='AT_LEAST_TWO_SOURCE_LINKED_CONTROL_CANDIDATES' if eligible else 'NOT_READY_OR_PARTIAL',complete_window=complete,source_linked_pairs=expected,pair_count=len(expected),ambiguous_or_incomplete_plate_numbers=ambiguous,conflicting_plate_numbers=conflicts,unlinked_image_PDF_pages=unlinked_images,unlinked_printed_name_references=unlinked_names,prediction_atleast_two_pairs=complete and len(expected)>=2,prediction_image_without_readable_printed_name=any(pages[n]['plant_label_visible']=='NO' for n in images),image_without_name_prediction_window_complete=complete,no_botanical_truth_model_or_native_admission=True)
