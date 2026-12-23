import json
from tools import E908_io as io

def text(a):
 v={k:a[k] for k in ['P0','P1','P2','P3','PDF_metadata_agree','XML_metadata_agree','PDF_XML_counts_agree','API_imagecount_source_assertion','counts_match_prior_API_assertion','leaf_to_PDF_alignment','XML_shared_Expat_limitation']}
 v['predictions']=a.get('predictions');v['prediction_pass']=a.get('prediction_pass')
 pdf=a['PDF'];xml=a['XML']
 v['PDF_page_count']=pdf['page_count'] if pdf else None;v['XML_page_records']=xml['page_records'] if xml else None
 v['first8PDFgeometry']=pdf['pages'][:8] if pdf else None
 v['box_coordinate_ranges']={key:[[min(p[key][j] for p in pdf['pages']),max(p[key][j] for p in pdf['pages'])] for j in range(4)] for key in ['MediaBox','CropBox']} if pdf else None
 v['first8XMLrecords']=xml['rows'][:8] if xml else None
 v['XML_diagnostics']={k:x for k,x in xml.items() if k not in ['rows','element_nodes']} if xml else None
 v['limits']='Counts/geometry/parsed XML metadata only. No PDF page text or pixels. Parsed XML obeys parser entity/EOL normalization; raw original retained. Matching counts never prove leaf-to-PDF alignment or physical edition. Same digitization, not independent botanical witnesses. No plant, language, key, model or native admission.'
 s=json.dumps(v,indent=2,ensure_ascii=True,allow_nan=False)+'\n'
 if not s.isascii() or len(s)>16384:raise ValueError('display cap')
 return s

def record(base,path):
 v=io.read(path);assert set(v)=={'status','note'} and v['status']in ['COMPLETE','PARTIAL','TRUNCATED'] and type(v['note'])is str and 0<len(v['note'])<=2000
 io.write(base+'/return.json',dict(utc=io.now(),intent_sha256=io.sha(base+'/intent.json'),input_sha256=io.sha(path),**v))
