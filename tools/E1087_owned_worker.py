from pathlib import Path
import sys,os,copy
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1087_io as io
from tools.E1087_runtime import gated
role,case,dest=sys.argv[1:];assert role in ['A','B']and case in ['positive','wrong_context','dropped_record','changed_hash'];io.owned(dest);io.verify_code();io.guard('OP_E1087_launch_gate_v1');root=io.BASE+'/owned';cap=copy.deepcopy(io.read(root+'/bundled_context.json')['capsule'])
if case=='wrong_context':cap=io.read(root+'/controller_context.json')['capsule']
elif case=='dropped_record':cap['records'].pop(next(i for i,v in enumerate(cap['records'])if v['path']!=cap['interpreter']))
elif case=='changed_hash':next(v for v in cap['records']if v['path']!=cap['interpreter'])['sha256']='0'*64
def callback():
    f=io.read(root+'/fixture_identity.json');path=io.owned(f['path']);assert io.sha(f['path'])==f['SHA256']and path.stat().st_size==f['bytes']
    if role=='A':
        from pypdf import PdfReader
        with path.open('rb')as stream:
            doc=PdfReader(stream,strict=True);assert not doc.is_encrypted and len(doc.pages)==2;text=doc.pages[0].extract_text()
    else:
        sys.path.insert(0,str(io.local(io.read(io.SPEC)['MuPDF_target'])));import pymupdf
        with pymupdf.open(path)as doc:
            assert doc.is_pdf and not doc.is_repaired and not doc.is_encrypted and not doc.needs_pass and doc.page_count==2;text=doc[0].get_text('text',sort=False)
    assert type(text)is str and text==f['hand_oracles'][role]and 'UNSELECTED SENTINEL'not in text and io.sha(f['path'])==f['SHA256'];return dict(text=text,physical_page=1,page_count=2,source='OWNED_GENERATED_FIXTURE')
r=gated(cap,'bundled',callback);io.write(dest,dict(utc=io.now(),pid=os.getpid(),parent_pid=os.getppid(),role=role,case=case,**r,actual_source_APIs=0));print('E1087 owned production-gate worker ended; no actual source.')
