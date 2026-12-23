from pathlib import Path
import sys,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import write,sha,now
before={};after={};oldurl='https://archive.ics.uci.edu/dataset/175/character%2Btrajectories';url='https://archive.ics.uci.edu/static/public/175/character+trajectories.zip'
for name in ['io','header_gate','packet','request','request_controller','owned','owned_request_child']:
 old='tools/E1031_'+name+'.py';new='tools/E1032_'+name+'.py';before[old]=sha(old);s=(R/old).read_text().replace('E1031','E1032').replace(oldurl,url)
 if name=='header_gate':
  s=s.replace('CAP=2**21','CAP=12*2**20').replace('HTML_UTF8=mime','BINARY_MIME=mime')
  a=s.index(' mime=bool(');b=s.index(';encoding=',a);s=s[:a]+" mime=bool(re.fullmatch(r'[ \\t]*(?:application/zip|application/octet-stream|application/x-zip-compressed)[ \\t]*',fields['content-type'][0],re.I|re.ASCII))"+s[b:]
 if name=='request':
  s=s.replace("['Accept','text/html']","['Accept','application/octet-stream']").replace('clock()-start>15','clock()-start>45').replace('sole page GET ended; no HTML/header/error/link values displayed or linked resource requested.','sole opaque bundle GET ended; no body/header/error/member values displayed or member opened.')
 if name=='request_controller':s=s.replace('timeout=30','timeout=60').replace('0<timeout<=30','0<timeout<=60')
 if name=='owned':
  a=s.index('GOOD=');b=s.index('\nclass Headers:',a);s=s[:a]+'''def make_zip(variant='positive'):
 import io as memory,zipfile
 b=memory.BytesIO()
 entries=[('mixoutALL_shifted.mat',b'OWNED opaque matrix placeholder'),('trajectories.names',b'OWNED documentation placeholder')]
 if variant=='extra':entries.append(('other.bin',b'OWNED extra'))
 if variant=='missing':entries=entries[:1]
 if variant=='nested':entries=[('folder/',b'')]+[('folder/'+n,v)for n,v in entries]
 if variant=='duplicate':entries.append(entries[0])
 with zipfile.ZipFile(b,'w',compression=zipfile.ZIP_DEFLATED)as z:
  for n,v in entries:
   info=zipfile.ZipInfo(n,(2000,1,1,0,0,0));info.compress_type=8;info.external_attr=(0o40755<<16)|16 if n.endswith('/')else(0o100644<<16);z.writestr(info,v)
 return b.getvalue()
GOOD=make_zip()
'''+s[b:]
  s=s.replace("[['Content-Type','text/html; charset=utf-8']]","[['Content-Type','application/zip']]")
  oldline="self.data=c.get('body',GOOD).encode() if type(c.get('body',GOOD))is str else c['body']";assert oldline in s;s=s.replace(oldline,"self.data=c.get('body',GOOD);self.data=self.data.encode()if type(self.data)is str else self.data")
 ast.parse(s)
 with(R/new).open('x',encoding='utf8',newline='\n')as f:f.write(s)
 after[new]=sha(new)
assert all(sha(p)==h for p,h in before.items());write('data/metadata/E1032_capture_framework_preparation.json',dict(utc=now(),original_sources_unchanged=before,new_bindings=after,scope_changes='Exact bundle URL/Accept/binary MIME/no parameters; 12MiB body and45s entity/60s controller; owned ZIP placeholder fixture. Original qualified capture logic and strict preservation/schema unchanged.',actual_bundle_requests=0))
print('E1032 scoped bounded opaque-binary capture framework prepared; originals unchanged, no actual bundle request.')
