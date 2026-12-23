from pathlib import Path
import sys,os,time,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1086_io as io
role,config,dest=sys.argv[1:4];owned=len(sys.argv)==5 and sys.argv[4]=='OWNED';assert role in ['A','B']
c=io.read(config);s=io.read(io.SPEC);fault=None
if owned:
    assert io.local(config).is_relative_to(io.local(io.BASE+'/qualification'))and io.local(dest).is_relative_to(io.local(io.BASE+'/qualification'));s=dict(s,expected_page_count=c['owned_page_count']);fault=c.get('faults',{}).get(role)
else:
    io.verify();io.guard('OP_E1086_launch_gate_v1');assert config==io.BASE+'/analysis_config.json'
if fault=='failure':raise RuntimeError('OWNED worker failure')
if fault=='missing':sys.exit(0)
if fault=='deadline':time.sleep(120)
assert io.sha(c['source'])==c['source_SHA256']and io.local(c['source']).stat().st_size==c['source_bytes']
sys.path.insert(0,str(io.local(s['MuPDF_target'])))
if role=='A':from tools.E1086_reader_A import extract
else:from tools.E1086_reader_B import extract
status='COMPLETE';projection=None;error=None
try:
    projection=extract(io.local(c['source']),s)
    if fault=='wrong_page':projection['physical_PDF_page']=2
    if fault=='wrong_count':projection['page_count']+=1
    if fault=='non_text':projection['text']=1
    if fault=='empty':projection['text']=''
    assert len(json.dumps(projection,ensure_ascii=True).encode('ascii'))<s['private_result_cap']-2048
except Exception as e:status='CONTRACT_REFUSAL';projection=None;error=type(e).__name__
assert io.sha(c['source'])==c['source_SHA256']
ledger=dest+'.ledger.json';io.write(ledger,dict(status=status,projection=projection,private_error_class=error,selected_text_page_API_calls=1 if status=='COMPLETE'else'NOT_VERIFIED',unselected_page_text_APIs_called=False,image_or_metadata_dictionary_APIs_called=False,parser_internal_activity='NOT_TRACED'))
io.write(dest,dict(role=role,pid=os.getpid(),parent_pid=os.getppid(),status=status,projection=projection,source_SHA256=c['source_SHA256'],ledger=dict(path=ledger,SHA256=io.sha(ledger))))
