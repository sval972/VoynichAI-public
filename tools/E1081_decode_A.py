"""Installed Pillow full-decode witness, no display/derivative or source rewriting."""
from pathlib import Path
import sys,os,hashlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1081_io as io
from PIL import Image,ImageFile
config,dest=sys.argv[1:3];owned=sys.argv[3:]==['OWNED'];c=io.read(config);s=io.read(io.SPEC)
if owned:assert io.local(config).is_relative_to(io.local(io.BASE+'/qualification'))and io.local(dest).is_relative_to(io.local(io.BASE+'/qualification'))
else:io.verify();assert c['scope_target']in ['ENGLISH','CHARACTERY']and config==io.BASE+'/analysis_'+c['scope_target']+'.json'and dest==io.BASE+'/run/'+c['scope_target']+'/A.json'
fault=c.get('faults',{}).get('A')if owned else None
if fault=='failure':sys.exit(17)
if fault=='missing':sys.exit(0)
if fault=='deadline':__import__('time').sleep(2)
source=c['source'];assert io.local(source).stat().st_size==c['source_bytes']<=s['body_cap']and io.sha(source)==c['source_SHA256'];status='CONTRACT_REFUSAL';common=None;private=None;error=None
try:
    raw=io.local(source).read_bytes();assert raw.startswith(b'\xff\xd8')and raw.endswith(b'\xff\xd9');ImageFile.LOAD_TRUNCATED_IMAGES=False
    with Image.open(io.local(source))as im:
        assert im.format=='JPEG'and im.mode in ['L','RGB']and im.width*im.height<=s['pixel_cap'];assert getattr(im,'n_frames',1)==1;im.load();rgb=im.convert('RGB');pixels=rgb.tobytes()
        common=dict(format='JPEG',dimensions=list(im.size),frame_count=1,admitted=list(im.size)==c['expected_dimensions']);assert common['admitted']
        private=dict(source_mode=im.mode,decoded_representation='RGB24 packed rows, Pillow conversion',decoded_bytes=len(pixels),decoded_SHA256=hashlib.sha256(pixels).hexdigest(),orientation_or_ICC_transform_applied=False);status='COMPLETE'
except Exception as e:error=type(e).__name__;common=None
assert io.sha(source)==c['source_SHA256']
if fault=='disagreement'and common is not None:common=dict(common,dimensions=[common['dimensions'][0]+1,common['dimensions'][1]])
ledger=dest[:-5]+'_ledger.json';value=dict(status=status,common=common,private=private);io.write(ledger,value);io.write(dest,dict(role='A',pid=os.getpid(),status=status,common=common,private_error_class=error,source_identity_after=True,ledger=dict(path=ledger,SHA256=io.sha(ledger))))
