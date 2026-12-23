"""Blind side. No key, filenames, row counts, truth, hand or run parameters."""
import numpy as np
import sys,io,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import pen_path,pen_match
def measure(im,track,spans):
    a=pen_path.rectify(im,track)
    blanks=[];heights=[]
    for l,r in spans:
        v=np.nonzero(a[:,l:r])[0]
        heights.append(int(np.ptp(v)+1) if len(v) else 0)
    for (_,r),(l,_) in zip(spans,spans[1:]):
        width=seq=0
        for i in range(r,l):
            seq=0 if a[:,i].any() else seq+1
            width=max(seq,width)
        blanks.append(width)
    return dict(blanks=blanks,heights=heights)
def predictions(X,Y,A,Q):
    assert (X.shape,Y.shape,A.shape,Q.shape)==((18,34,704),(18,12),(32,144,704),(32,8))
    assert X.dtype==A.dtype==np.uint8 and Q.dtype==Y.dtype==np.int8
    assert X.max()==A.max()==1 and Q.min()>=0 and Y.min()>=0 and max(Q.max(),Y.max())<=11
    out={}
    for meth,module in [('A',pen_path),('B',pen_match)]:
        model=module.learn(X,Y);data=[]
        for page,query in zip(A,Q):
            tracks=module.rows(page)
            def call(U):
                p=module.locate(page,query,model,U)
                if p[0]=='found':
                    i,w=p[-1];p.append(measure(page,U[i],w))
                return p
            data.append(dict(tracks=[t.tolist() for t in tracks],primary=call(tracks),
                             single=[call([t]) for t in tracks]))
        out[meth]=dict(counts=model[1],data=data)
    return out
if __name__=='__main__':
    assert sys.flags.isolated and sys.dont_write_bytecode and __debug__ and len(sys.argv)==1
    with np.load(io.BytesIO(sys.stdin.buffer.read()),allow_pickle=False) as x:
        assert x.files==['X','Y','A','Q']
        z=predictions(*(x[k].copy() for k in x.files))
    sys.stdout.buffer.write(json.dumps(z,sort_keys=True,separators=(',',':')).encode())
