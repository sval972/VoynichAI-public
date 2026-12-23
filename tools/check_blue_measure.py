"""No manuscript inputs. Execute with python -I -B."""
from pathlib import Path
import sys,copy,io
sys.path.insert(0,str(Path(__file__).resolve().parent))
import blue_measure as m
from blue_measure import np
from PIL import Image
import blue_rgb
from blue_linear_check import direct

def fake(i,j):
    item='abca' if (i+j)%2 else 'acba'
    return [(11,[(a,item if a<7 else 't'*((a+j)%4+1)) for a in range(11) if a!=1],0),(6,[],1)]
def fixture():
    rows=[]
    for i in range(18):
        meta=dict(leaf=i+1,sheet=str(i//2),quire=str(i//6),hand=str(i//8),variety='a',split='one')
        rows.append(m.leaf(meta,fake(i,0),fake(i,1)))
    y=np.array([1. if i%2==0 else -1. for i in range(18)])
    result=m.score(rows,y)
    assert result['hit']
    i=np.arange(2,18)
    j=np.arange(2)
    def get(r,t):
        v=m.model.predict(m.model.arrays(r),np.array([p['sheet'] for p in r]),t,i,j)
        direct(r,t,i,j,v)
        m.verify_design(r,t,i,j,v)
        return v
    a=get(rows,y)
    u=copy.deepcopy(rows)
    u[0]['sides']=[['zz']*10,['yy']*10]
    v=get(u,y)
    np.testing.assert_allclose(v[1],a[1],atol=1e-12)
    other=y.copy()
    other[:2]*=-10
    np.testing.assert_array_equal(get(rows,other),a)
    rev=[dict(r,sides=r['sides'][::-1],layout=-r['layout']) for r in rows]
    np.testing.assert_allclose(get(rev,-y),-a,atol=1e-12)
    assert not m.score(rows,y*0)['hit']
    assert m.side(fake(0,0))[1]==[2,10,6*4+4+1+2+3,1,10/17,.1,.8,.1]
    def sample(c):
        f=io.BytesIO()
        Image.new('RGB',(360,11),c).save(f,'JPEG')
        return f.getvalue()
    assert m.contrast(m.image_only([(sample((0,0,255)),11),(sample((100,100,100)),11)]))[0]==1
    for bad in ([(sample((0,0,255)),12)],[(b'wrong',11)]):
        try:m.image_only(bad)
        except (OSError,AssertionError):continue
        raise AssertionError
    print('PASS independent held predictions, folds, orientation, masks, ties, channel isolation')
if __name__=='__main__':
    assert __debug__ and sys.flags.isolated and sys.dont_write_bytecode
    blue_rgb.test()
    fixture()
