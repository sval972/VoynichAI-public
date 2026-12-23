import json
from tools import E858_io as io
def text(a):
 p=a['projection'];v={k:a[k] for k in ['P0','P1','P2','P3','producer_reference_agree']};v['metadata']=None if p is None else {k:p[k] for k in ['member_count','non_directory_files','uncompressed_total_bytes','RECORD_all_files_verified','metadata','root_namespace_counts','fixed_code_paths','unreviewed_entrypoint_hook_locators']};v['limits']='ZIPintegrity/embeddedmetadata/license text only. Full memberarrays/RECORD retained/hashbound, not allfilenames displayed. No AST/modulebodyreview/codeexecution/extraction/install/model/native. Sharedzlib-CRC-SHA-CSV-emailprimitives limit independence; notsoftwaresecurity/authorship/biologicaltruth. Licensewordingsoftwareonly, notmodelweight-datasetterms. E855partial/E856design/E847flags retained.'
 v['dependent_PyPI_metadata_comparison']=a.get('dependent_PyPI_metadata_comparison')
 s=json.dumps(v,indent=2,ensure_ascii=True,allow_nan=False)+'\n'
 if not s.isascii() or len(s)>20000:raise ValueError('metadata-licenseprojectioncap')
 return s
def record(base,path):
 v=io.read(path);assert set(v)=={'status','note'} and v['status']in ['COMPLETE','PARTIAL','TRUNCATED'] and type(v['note'])is str and 0<len(v['note'])<=2000;io.write(base+'/return.json',dict(utc=io.now(),intent_sha256=io.sha(base+'/intent.json'),input_sha256=io.sha(path),**v))
