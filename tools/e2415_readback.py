"""Derive disclosure summaries from the verified, finished E2415 appendix. No fitting."""
import json,sys
from hashlib import sha256
from pathlib import Path
from math import fsum
D=Path(__file__).resolve().parents[1]/'reports/E2415/once'

def readback():
    assert sha256((D/'complete.json').read_bytes()).hexdigest()=='6cca6585118dbef79bc80225d7735b523b2fe581c6ab77a22bfe0872faac2216'
    t=json.loads((D/'tables.json').read_bytes())
    z={k:t[k] for k in ('maximum','spread','share_spread','joint','view_calls')}
    z['tables_sha256']=sha256((D/'tables.json').read_bytes()).hexdigest()
    rows=t['files']
    y=t['contrasts']
    assert len(rows)==56 and len(y)==28
    largest=max(abs(a['y']) for a in y)
    z['concentration']=dict(zero=sum(r['count']==0 for r in rows),recto_higher=sum(a['y']>0 for a in y),
       equal=sum(a['y']==0 for a in y),largest_leaves=[r['leaf'] for r in y if abs(r['y'])==largest],
       largest_absolute_share=largest/fsum(abs(r['y']) for r in y) if largest else None,
       max_face_share_of_sum=t['maximum']['all']['share']/fsum(r['share'] for r in rows) if largest else None)
    for w,data in t['blocks'].items():
        out=z[w]={}
        for k in ['main','quire']:
            out[k]={a:data[k][a] for a in ['gain','losses','correct','ties']}
        d=[v for v in data.values() if v['omitted'] is not None]
        assert len(d)==19 and all(v['gain'] is not None for v in d)
        small=min(x['gain'] for x in d)
        most=max(abs(x['deletion_minus_main']) for x in d)
        out['minima']={x['omitted']:x['gain'] for x in d if x['gain']==small}
        out['largest_changes']={x['omitted']:x['deletion_minus_main'] for x in d if abs(x['deletion_minus_main'])==most}
        out['nonpositive']={x['omitted']:x['gain'] for x in d if x['gain']<=0}
    return z

if __name__=='__main__':
    assert __debug__ and sys.flags.isolated and sys.flags.dont_write_bytecode
    print(json.dumps(readback(),sort_keys=True,indent=2))
