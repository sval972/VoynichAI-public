from tools import E853_io as io
from tools.E853_contract import observation

def record(path,folder):
 v=io.read(path);n=v['PDF_page'];observation(v,n);prefix=folder+'/'+str(n).zfill(2);i=io.read(prefix+'_view_intent.json');assert i['PDF_page']==n and i['input_path']==path
 if io.local(folder+'/stop.json').exists():raise ValueError('prior incomplete view')
 io.write(prefix+'_observation.json',dict(recorded_utc=io.now(),intent_sha256=io.sha(prefix+'_view_intent.json'),input_sha256=io.sha(path),observation=v))
 if v['view_status']!='COMPLETE':io.write(folder+'/stop.json',dict(utc=io.now(),PDF_page=n,status=v['view_status'],no_later_view_or_retry=True))
