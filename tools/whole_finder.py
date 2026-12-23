"""Fixed-size grayscale input on stdin, anonymous tracks on stdout. No label or file arguments."""
import sys,json
import numpy as np
H,W=384,768

def spans(bits):
    starts=np.flatnonzero(bits & ~np.r_[False,bits[:-1]])
    stops=np.flatnonzero(bits & ~np.r_[bits[1:],False])+1
    return list(zip(starts.tolist(),stops.tolist()))

def blanks(cols):
    marks=np.flatnonzero(cols)
    return [[int(marks[i]+1),int(marks[i+1]-marks[i]-1)] for i in np.flatnonzero(np.diff(marks)>1)]

def find(gray):
    y,x=np.nonzero(gray<140)
    if not len(x):return [0,[]]
    best=-1
    for slope in range(-60,61,5):
        v=y-np.rint((x-W//2)*slope/1000).astype(int)
        z=np.bincount(v+40,minlength=H+80)
        criterion=int(z@z)
        if criterion>best:
            best=criterion
            angle,proj,desk=slope,z[40:H+40],v
    thick=proj>=max(18,.26*proj.max())
    thick[1:-1]|=thick[:-2]&thick[2:]
    rows=[]
    for a,b in spans(thick):
        if b-a<4:continue
        pix=x[(desk>=a)&(desk<b)]
        cols=np.bincount(pix,minlength=W)>0
        rows.append([(a+b-1)/2,a,b,blanks(cols)])
    return [angle,rows]

def closed(event,args):
    if event=='open' or event.startswith(('socket.','subprocess.','os.')):raise PermissionError

if __name__=='__main__':
    assert sys.flags.isolated and sys.dont_write_bytecode and __debug__ and len(sys.argv)==1
    find(np.zeros((H,W),np.uint8))
    sys.addaudithook(closed)
    while True:
        raw=sys.stdin.buffer.read(H*W)
        if not raw:break
        if len(raw)!=H*W:raise ValueError('partial')
        print(json.dumps(find(np.frombuffer(raw,np.uint8).reshape(H,W)),separators=(',',':')),flush=True)
