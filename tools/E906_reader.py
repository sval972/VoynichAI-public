"""One bounded authored projection; machine/raw ledgers remain complete."""
import json
NAMES=['identifier','title','creator','date','year','volume','publisher','language',
 'rights','licenseurl','description','collection','contributor','sponsor','scanner',
 'scanningcentre','ppi','imagecount','access-restricted-item','is_dark','is_restricted','restricted']
def bounded(v,cap):
 text=json.dumps(v,ensure_ascii=True,allow_nan=False,separators=(',',':'))
 return v if len(text)<=cap else{'omitted':'WHOLE_FIELD_RENDER_LIMIT_RAW_RETAINED'}
def file(d):
 if d is None:return None
 out={k:v for k,v in d.items()if k!='fields'}
 out['fields']={k:bounded(v,256 if k=='name'else 128)for k,v in d['fields'].items()}
 return out
def render(a):
 out={k:a.get(k)for k in ['P0','P1','prediction_pass','retained_entity_bytes','gates','all_owned_children_ended','no_book_image_model_or_native_admission']}
 m=a.get('metadata')
 if m is None:out['metadata']=None
 else:
  out['metadata']=dict(identifier=m['identifier'],returned_files=m['returned_files'],
   fields={k:bounded(m['metadata'].get(k,{'present':False}),512 if k in ['title','description']else 256)for k in NAMES},
   root_restrictions={k:bounded(m['root'].get(k,{'present':False}),256)for k in ['is_dark','is_restricted','access-restricted-item','restricted']},
   global_restriction_block=m['global_restriction_block'],
   selected_original_PDF=file(m['selected_original_PDF']),PDF_descriptors=[file(d)for d in m['PDF_descriptors']],
   scandata_descriptors=[file(d)for d in m['scandata_descriptors']],
   other_metadata_and_nonPDF_file_records='MACHINE_LEDGER_AND_RAW_RETAINED_NOT_HUMAN_DISPLAYED',
   edition_rights_file_access_labels_and_independence='UNVERIFIED')
 text=json.dumps(out,ensure_ascii=True,indent=2)+'\n'
 if len(text)>18000:raise ValueError('original summary cap; no rerender')
 return text
