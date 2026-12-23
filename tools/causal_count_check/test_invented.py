"""Only generated buffers. No Git or user input."""
import gzip
import hashlib
import json
import sys
from itertools import permutations, product
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import adapter as a
import transport


def row():
    return dict(odd_numbers=[1,5],donor_lengths=[4,6],target_lengths=[6,4],
                matrix=[[1,4],[6,2]],PRED=3,BANK1=10,BANKR=10,POOL=8,
                expected='3',possible_change=0,null=[3]*511)


def raw(i, change):
    data={str(j):{f'toy{i}-{j}-{k}':row() for k in range(7)} for j in range(12)}
    r=data['0'][f'toy{i}-0-0']
    if change=='missing': data.pop('1')
    if change=='duplicate-page': data['1'][f'toy{i}-0-0']=row()
    if change=='axis': r['matrix']=[[1,6],[4,2]]
    if change=='width': r['donor_lengths'].reverse()
    if change=='swap': r['target_lengths'].reverse()
    if change=='order': r['odd_numbers'].reverse()
    if change=='bool': r['matrix'][0][0]=True
    if change=='bank': r['BANK1']-=1
    if change=='control': r['BANKR']-=1
    if change=='extra': r['field']=1
    if change=='null': r['null'].pop()
    b=json.dumps(data,sort_keys=True,separators=(',',':')).encode()
    if change=='duplicate': b=b'{"0":{},'+b[1:]
    if change=='encoding': b+=b'\n'
    b=gzip.compress(b,mtime=0)
    if change=='partial': b=b[:-1]
    if change=='multiple': b+=b
    return b


class Fake:
    def __init__(self,change):
        self.blobs={}
        self.tree={}
        self.panels=[]
        self.calls=0
        for i in range(3):
            b=raw(i,change if i==2 else '')
            oid=hashlib.sha1(b'blob %d\0'%len(b)+b).hexdigest()
            self.blobs[oid]=b
            ref=(12,84,840,300,1000,1000)
            if change=='rounded' and i==2: ref=(*ref[:3],301,1000,1000)
            self.panels.append((str(i),str(i),oid,ref))
            for phase in ('auditor','producer'):
                self.tree[f'results/E2338/{phase}_{i}.json.gz']=('100644','blob',oid)
        if change=='pin': self.tree.popitem()
        if change=='digest': self.blobs[oid]+=b'!'
        if change=='io': del self.blobs[oid]

    def metadata(self):
        return True,a.CLOSE,(a.PARENT,),a.ROOT,a.CODE,a.CODE,self.tree

    def once(self,oid):
        self.calls+=1
        return self.blobs.pop(oid)

    def read(self,cmd):
        verb=cmd[2]
        if verb=='merge-base': return b''
        if verb=='log': return f'{a.CLOSE} {a.PARENT} {a.ROOT}\n'.encode()
        if verb=='cat-file': return self.once(cmd[-1])
        assert verb=='ls-tree'
        names=cmd[6:]
        if names[0]=='src':
            values=[('040000','tree',x) for x in a.CODE[:2]]+[('100644','blob',a.CODE[2])]
        else:
            values=[self.tree[k] for k in names if k in self.tree]
        return b''.join((' '.join(entry)+'\t'+k+'\0').encode() for k,entry in zip(names,values))


def test():
    for values in product(range(1,4),repeat=9):
        m=[values[j:j+3] for j in (0,3,6)]
        assert a.optimum(m)==max(sum(m[i][j] for i,j in enumerate(p)) for p in permutations(range(3)))
    src=Fake('')
    assert a.check(src) is None and src.calls==0
    output=a._safe(transport._Source(src.read,src.panels),src.panels)
    assert len(output)==3 and src.calls==3 and not src.blobs
    for v in output.values():
        assert v['full']==v['omit_min']==v['omit_max']=='1/2'
        assert v['robust']=='permits' and v['lines']==168
    for change in ('pin digest duplicate duplicate-page missing axis width swap order bool bank control '
                   'extra null partial multiple encoding rounded io').split():
        src=Fake(change)
        assert a._safe(transport._Source(src.read,src.panels),src.panels) is None and src.calls==(0 if change=='pin' else 3)
    print('PASS invented only: 19683 assignments, 3 panels, 19 failures, refusal with fixed pins')


if __name__=='__main__':
    test()
