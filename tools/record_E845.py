from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E845_io as io,E845_review as v
kind,path,*override=sys.argv[1:];base=io.BASE+'/reading'
if override:
 assert len(override)==1 and override[0].startswith(io.BASE+'/qualification/record_');base=override[0]
intent=io.read(base+'/intent.json');intent['intent_sha256']=io.sha(base+'/intent.json');data=io.read(path)
if override:assert intent['SYNTHETIC'] is True
if kind=='receipt':out=v.receipt(data,intent);target=base+'/return.json'
elif kind=='annotations':
 contexts=io.read(base+'/contexts.json') if override else io.read(io.BASE+'/run/producer/complete.json')['rows'];out=v.annotations(data,io.read(base+'/return.json'),contexts);target=base+'/annotations.json'
else:raise ValueError('mode')
out['input_path']=path;out['input_sha256']=io.sha(path);io.write(target,out);print('E845 '+kind+' retained')
