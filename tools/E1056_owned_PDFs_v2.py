"""Source-free small PDF construction; bodies are owned canaries, not research text."""
def pdf(objects):
 raw=bytearray(b'%PDF-1.7\n%\xe2\xe3\xcf\xd3\n');offsets={}
 for n,body in sorted(objects.items()):
  offsets[n]=len(raw);raw.extend(str(n).encode()+b' 0 obj\n'+body+b'\nendobj\n')
 start=len(raw);size=max(objects)+1;raw.extend(('xref\n0 '+str(size)+'\n0000000000 65535 f \n').encode())
 for n in range(1,size):raw.extend((f'{offsets[n]:010d} 00000 n \n'if n in offsets else'0000000000 00000 f \n').encode())
 raw.extend(('trailer\n<< /Size '+str(size)+' /Root 1 0 R >>\nstartxref\n'+str(start)+'\n%%EOF\n').encode());return bytes(raw)
def make(keys=None,kind='leaf'):
 objects={1:b'<< /Type /Catalog /Pages 2 0 R >>',2:b'<< /Type /Pages /Count 1 /Kids [3 0 R] >>',3:b'<< /Type /Page /Parent 2 0 R /MediaBox [0 0 10 10] /Resources << >> >>'}
 if keys is None:return pdf(objects)
 objects[1]=b'<< /Type /Catalog /Pages 2 0 R /Names << /EmbeddedFiles 5 0 R >> >>'
 objects[4]=b'<< /Type /EmbeddedFile /Length 12 >>\nstream\nOWNED_CANARY\nendstream';parts=[]
 for j,key in enumerate(keys):
  n=10+j;objects[n]=b'<< /Type /Filespec /F (owned.bin) /EF << /F 4 0 R >> >>';parts.extend([key,str(n).encode()+b' 0 R'])
 leaf=b'<< /Names ['+b' '.join(parts)+b'] >>';objects[5]=leaf
 if kind=='nested':objects[5]=b'<< /Kids [6 0 R] >>';objects[6]=leaf[:-2]+b' /Limits ['+(keys[0]if keys else b'(A)')+b' '+(keys[-1]if keys else b'(A)')+b'] >>'
 elif kind=='cycle':objects[5]=b'<< /Kids [5 0 R] >>'
 elif kind=='ambiguous':objects[5]=b'<< /Kids [] /Names [] >>'
 elif kind=='odd':objects[5]=b'<< /Names [(A)] >>'
 elif kind=='badnode':objects[5]=b'17'
 elif kind=='depth':
  for n in range(20,38):objects[n]=b'<< /Kids ['+str(n+1).encode()+b' 0 R] >>'
  objects[5]=b'<< /Kids [20 0 R] >>';objects[38]=leaf
 return pdf(objects)
