"""Synthetic contracts plus an optional deliberate metadata-only preflight."""
from pathlib import Path
import sys
import json
import hashlib

sys.path.insert(0,str(Path(__file__).resolve().parent))
import free_hull_fit as f


def test():
    mock = 'madeup'
    keep = ['mock]one','mocké']
    names = ['extra', *reversed(keep)]
    h = 'd'*64
    ident = 'b'*24
    grp = {g:format(i,'020x') for i,g in enumerate(names)}
    o = dict(collection=mock,kind='true',expanded_side=0,groups=grp,sha256=h)
    k = dict(schema=1,offers={ident:o},support={mock:dict(source_sha256='unused',
             family_tokens=dict(zip(names,[1,7,3])),runs=3)})
    receipt=json.dumps({mock:dict(fit_groups=keep,fit_words=10)},indent=1,sort_keys=True).encode()
    args,side=f.allowlist(json.dumps(k,separators=(',',':')).encode(),receipt,mock,2,{ident:h})
    assert args[-2]=={grp[g].encode():i for i,g in enumerate(keep)}
    assert args[-1]==[3,7] and side==1
    before=f.prefix([(0,[(1,), (2,)]),(0,[(1,2),(4,5)])],3)
    assert before==[((1,), (2,)), ((1,2),)]
    x,y=f.measure_both(before)
    assert x['all_types'] and x['internal']==[1,1]
    assert y['recovered']==0 and y['internal']==[0,1] and y['seams']==[0,1]
    assert y['basis_by_length']==[(2,1)]
    one=f.measure_both([((1,),), ((2,),)])
    assert one[0]==one[1] and one[1]['internal']==[0,0]
    repeated=f.measure_both([((1,2),), ((1,2),(1,2))])
    assert repeated[1]['seams']==[1,1] and repeated[1]['internal']==[0,3]
    assert all(k['planted_verified'] for k in (x,y,*one,*repeated))


if __name__=='__main__':
    assert __debug__ and sys.flags.isolated and sys.dont_write_bytecode
    if sys.argv[1:]==['metadata']:
        try:
            for k,v in f.PINS.items():
                f.pinned(k,v)
            plans=list(f.plans())
            assert len(plans)==2
            print('metadata totals only',[(len(a[-1]), sum(a[-1]), v['runs']) for a,s,v in plans])
        except BaseException:
            sys.exit('Hold metadata. Do not proceed.')
    else:
        assert len(sys.argv)==1
        test()
        print('synthetic contracts pass')
