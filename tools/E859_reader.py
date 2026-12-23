from tools import E859_io as io

def text(module):
 raw=bytes.fromhex(module['raw_bytes_hex']);assert raw.decode('utf8')==module['source_text']
 lines=module['source_text'].splitlines(keepends=True)
 s='PATH '+module['path']+'\nSHA256 '+module['SHA256']+'\n' + ''.join(str(i).rjust(4)+' | '+line for i,line in enumerate(lines,1))
 io.scalar(s)
 if len(s)>40000:raise ValueError('fixed source projection cap')
 return s

def record(base,path):
 v=io.read(path);assert set(v)=={'status','note'} and v['status']in ['COMPLETE','PARTIAL','TRUNCATED'] and type(v['note'])is str and 0<len(v['note'])<=4000;io.write(base+'/return.json',dict(utc=io.now(),intent_sha256=io.sha(base+'/intent.json'),input_sha256=io.sha(path),**v))
