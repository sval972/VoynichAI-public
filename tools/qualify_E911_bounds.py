from pathlib import Path
import sys,copy,struct,zlib,binascii,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E911_io as io,E911_contract as p,E911_reference as q
OUT=io.BASE+'/qualification/bounds';io.local(OUT).mkdir();base=io.read(io.BASE+'/qualification/registration.json');template=io.read(base['PDF_geometry_producer']);cases=[]
for label,w,h,origin,rot,unit,pok,qok in [('ceil-positive',100.25,140,0,0,1,True,True),('edge-cap',2049,100,0,0,1,False,False),('frame-cap',1600,1600,0,0,1,False,False),('aggregate-cap',1400,1400,0,0,1,False,False),('origin',100,140,1,0,1,False,False),('rotation',100,140,0,90,1,False,False),('unit',100,140,0,0,2,False,False),('rounded-pixel-boundary',100.0001,140,0,0,1,True,False)]:
 v=copy.deepcopy(template);text='Pages: 32\nEncrypted: no\n'
 for row in v['value']['pages']:
  n=row['PDF_page'];row.update(MediaBox=[origin,0,w,h],CropBox=[origin,0,w,h],rotation=rot,UserUnit=unit);text+=f'Page {n} rot: {rot}\nPage {n} MediaBox: {origin:.2f} 0.00 {w:.2f} {h:.2f}\nPage {n} CropBox: {origin:.2f} 0.00 {w:.2f} {h:.2f}\n'
 prod=OUT+'/'+label+'.json';ref=OUT+'/'+label+'.txt';io.write(prod,v);io.local(ref).write_bytes(text.encode('ascii'));reg={**base,'PDF_geometry_producer':prod,'PDF_geometry_reference':ref}
 for f,expected in [(p.plan,pok),(q.plan,qok)]:
  try:result=f(reg)
  except ValueError:assert not expected,label
  else:
   assert expected,label
   if label=='ceil-positive':assert result['pages'][0]['pixels']==[201,280]
 cases.append(label)
def chunk(k,b):return len(b).to_bytes(4,'big')+k+b+(binascii.crc32(k+b)&0xffffffff).to_bytes(4,'big')
header=chunk(b'IHDR',struct.pack('>IIBBBBB',3,2,8,2,0,0,0));normal=b'\0'+b'x'*9+b'\0'+b'y'*9
for label,rows,expected in [('valid',normal,True),('invalid-filter',bytes([5])+normal[1:],False),('short-row',normal[:-1],False),('extra-row',normal+b'x',False)]:
 path=OUT+'/'+label+'.png';io.local(path).write_bytes(b'\x89PNG\r\n\x1a\n'+header+chunk(b'IDAT',zlib.compress(rows))+chunk(b'IEND',b''))
 try:q.png(path,[3,2])
 except ValueError:assert not expected
 else:assert expected
 cases.append('PNG-'+label)
io.write(OUT+'/qualification.json',dict(utc=io.now(),status='PASS',source_free=True,cases=cases,actual_book_source_render_or_views=0));print(json.dumps(dict(status='PASS',cases=len(cases))))
