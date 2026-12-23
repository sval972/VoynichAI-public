import hashlib,io,struct
from PIL import Image
def need(ok):
    if not ok:raise ValueError

def identity(blob,pin,height):
    need(hashlib.sha256(blob).hexdigest()==pin and blob[-2:]==b'\xff\xd9')
    f=io.BytesIO(blob)
    need(f.read(2)==b'\xff\xd8')
    layer=[]
    while True:
        x,k,n=struct.unpack('>BBH',f.read(4))
        need(x==255 and n>=2)
        body=f.read(n-2)
        need(len(body)==n-2)
        if k==218:
            need(layer and len(body)==4+2*body[0] and 1<=body[0]<=3)
            need(set(body[1:-3:2])<=set([1,2,3]) and len(set(body[1:-3:2]))==body[0])
            break
        if k in (192,194):
            need(not layer and n==17 and struct.unpack('>BHHB',body[:6])==(8,height,360,3))
            for a,c,t in struct.iter_unpack('BBB',body[6:]):
                need(a==1+len(layer) and 1<=c//16<=4 and 1<=c%16<=4 and t<=3)
                layer.append((a,c//16,c%16,t))
        else:need(k in (196,219,221,254) or 224<=k<=239)
    with Image.open(io.BytesIO(blob),formats=['JPEG']) as im:
        need(im.format=='JPEG' and im.mode=='RGB' and im.size==(360,height))
        need(im.bits==8 and im.layers==3 and im.layer==layer and all(x[-1] in im.quantization for x in layer))
    return tuple(layer)

