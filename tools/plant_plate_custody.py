"""Private integrity diagnostics. No crop, display, classification or export."""
from pathlib import Path
import sys,re,hashlib
from io import BytesIO
from itertools import groupby
from PIL import Image
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from check_plant_trait_documents import ROOT,text

repo='GITenberg/Flower-GuideWild-Flowers-East-of-the-Rockies--Revised-and-with-New-Illustrations-_45676'
v='e4c3e115440bcdc138f071cd62f3b021787b6295'
files=[f'45676-h/images/p{i:03}.jpg' for i in (57,156,177,207)]
blobs='e464c98900fc1556267f7dee86e76b40d223dfb8 a7d80d16a6e3e3e36cfae684da9d3a729f8bcedc 7018a055d8134b3b639d144c2cc430af72d2712a e16b9c8d87fb943a3758691e838d40f3dc5915d7'.split()
pins='b62a0f6387f545d6f619f39182ddeaadd45cb0d0578ca2b8508885de140e0a79 6aab1106445f3e9512e3517f3f73c75bf569ccc947a442f2503cb0044b4b3966 a71fbccf6c34755c40a0238fa9e02e9a40338ab1c1de5de70cc1862fb34df070 079339205c0c5f773e2c7a338a440a94b24bfe4260c2cdf895b0fc381dbbc9a3'.split()


def bounds(x):
    # Longest empty run in each central third. Ink cutoff conservative
    # for black strokes, no assurance that it captures pale ink.
    mask=x.min(axis=2)<220
    h,w=mask.shape
    def gap(lines):
        a=lines[len(lines)//3:2*len(lines)//3]
        return max((len(list(g)) for k,g in groupby(a) if not k),default=0)
    return (int(mask[:5].sum()),int(mask[-5:].sum()),int(mask[:,:5].sum()),int(mask[:,-5:].sum()),
            gap(mask.any(axis=1)),gap(mask.any(axis=0)))


def main():
    test=np.full((30,60,3),255,np.uint8)
    test[6:24,7:53]=0
    assert bounds(test)==(0,0,0,0,0,0)
    test[10:20]=255
    assert bounds(test)[4:]==(10,0)
    test[0,5]=0
    assert bounds(test)[0]==1
    guide='\n'.join(text('45676-h.htm','43731f9f160481ddcf2bb3964577868d6c0186a358402a42a8905e3f94b9a3ce'))
    for path,h,pin in zip(files,blobs,pins,strict=True):
        name=Path(path).name
        b=(ROOT/name).read_bytes()
        assert hashlib.sha256(b).hexdigest()==pin
        assert hashlib.sha1(f'blob {len(b)}\0'.encode()+b).hexdigest()==h
        declared=re.findall(f'<img src="images/{name}" alt="" width="([0-9]+)" height="([0-9]+)"',guide)
        with Image.open(BytesIO(b)) as img:
            assert img.format=='JPEG' and img.mode=='RGB' and img.getexif().get(274,1)==1
            assert declared==[tuple(map(str,img.size))]
            print(name,len(b),img.size,bounds(np.asarray(img)))
if __name__=='__main__':
    if not __debug__ or sys.argv[1:]:
        raise SystemExit(2)
    main()
