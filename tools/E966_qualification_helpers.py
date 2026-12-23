from pathlib import Path
import sys,copy
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E966_io as io
def inventory(names=('white_reference.tif','ordinary_image.tif')):
 rows=[]
 for i,name in enumerate(names):
  did='owned_'+str(i);rows.append(dict(status='OWNED_VALID_METADATA',errors=[],explicit_id_values=[did],source_row_start_tag='<tr>',raw_name_nodes=[],doc_id=did,raw_name_text=name,raw_aria_label='',kind='OWNED_FILE_LABEL',metadata_folio_tokens=['f1r'],derived_pages=['f1r'],f1r_identity_candidate=True,identity_scope='OWNED_METADATA_ONLY'))
 return dict(groups=[dict(identity='owned_group',source_label='Owned folder',metadata_request_status='OWNED_COMPLETE',observed_rows=rows,partial_listing_possible=True,no_payload_opened=True)],P1=True,P2='OWNED_LABELS',f1r_metadata_candidates=[],no_global_absence_or_payload_admission=True)
def inputs(stem,kind='positive'):
 io.local(stem).mkdir(parents=True,exist_ok=False);v=inventory()if kind=='positive'else inventory(['ordinary_image.tif'])if kind=='negative'else inventory([])
 if kind=='refusal':v['groups'][0]['observed_rows']=[dict(unsupported=True)]
 source=stem+'/source.json';io.write(source,v);c=stem+'/config.json';out=stem+'/run';dest=stem+'/final.json';io.write(c,dict(version='E966_IMMUTABLE_OUTER_V1',source=source,out=out,dest=dest));return c,source,out,dest
def fresh(config,stem,expected=True,fault=''):
 cmd=[io.WORKER,'-I','-S','-B','-X','utf8','tools/final_E966.py','--owned',config]+([fault]if fault else[]);t=io.owned(cmd,stem,60);io.write(stem+'_terminal.json',t);assert t['child_ended']and not t['timeout']and(t['returncode']==0)is expected;return t
