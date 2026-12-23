import struct,copy
from tools import E1017_io as io
from tools.E1012_owned_fixtures import container
from tools.E1013_owned_fixtures import positive
def bind(root,groups=2,mode='positive'):
 io.local(root).mkdir(parents=True,exist_ok=False);ts,ims=positive();source=[]
 for i in range(groups*2):
  points=ts[i%2];w,h,plane=ims[i%2];data=bytearray();stride=(w+7)//8
  for y in range(h):
   row=bytearray(stride)
   for x in range(w):row[x//8]|=plane[y*w+x]<<(7-x%8)
   data.append(0);data.extend(row)
  png=container(w,h,bytes(data));body=('START\n'+''.join(str(x[0])+','+str(-y[0])+','+str(j*j)+'\n' for j,(x,y) in enumerate(points))+'BREAK\n').encode('ascii');source.append([png,body])
 if mode=='swapped':source[0][0],source[1][0]=source[1][0],source[0][0]
 if mode=='tied':source[1][0]=source[0][0]
 if mode=='bad_pixel':source[-1][0]=b'\0NOTPNG'
 if mode=='bad_grammar':source[-1][1]=b'START\nnot_numeric\nBREAK\n'
 if mode=='unsupported_grammar':source[-1][1]=b'START\n'+b'1'*129+b',0,0\nBREAK\n'
 if mode=='zero_axis':source[-1][1]=b'START\n0,0,0\n0,1,1\nBREAK\n'
 inputs={}
 for role in ['A','B']:
  members=[]
  for ordinal,values in enumerate(source):
   for slot,body in enumerate(values):
    path=root+'/'+role+'_'+str(ordinal)+'_'+str(slot)+'.bin';io.local(path).open('xb').write(body);members.append(dict(ordinal=ordinal,slot=slot,path=path,bytes=len(body),SHA256=io.sha(path)))
  inputs[role]=dict(members=members,manifest=None)
 return dict(inputs=inputs,pair_count=groups*2,group_count=groups,dimensions=[5,5])
