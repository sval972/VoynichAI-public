"""In-memory rehearsal only. No database invocation, release or run markers."""
from pathlib import Path
import sys,json,copy,itertools
sys.path.insert(0,str(Path(__file__).resolve().parent))
import cut_inventory as c
import cut_receipt as audit
from move_editor import parse
def rows():
    examples=[
        ('ab.cd.ef.gh','ab.cd.ef.gh'),('ab.cd.ef.gh','a.bc.def.gh'),
        ('ab.cd.ef.gh','ab,c.d.ef.gh'),('ab.cd.ef.gh','ab,cd.ef.gh'),
        ('ab.cd.ef.gh','abc.def.gh'),('ab.cd.ef.gh','a.b,c.def.gh'),
        ('ab.cd.ef.gh','a,b,c,d,e,f,g,h'),('ab.cd.ef.gh','a.bc.d.ef.gh'),
        ('ab.cd.ef.gh','a.bcde.f.gh'),('ab.cd.ef.gh','abcd.ef,gh')]
    d={};raw=[]
    for i,(a,b) in enumerate(examples):
        p='fake'+str(i);label='train' if i%2 else 'validation';h='q'+str([20,3,4][i%3])+'-'+str(i%4)
        d[p]=(p,label,h,'1')
        for w,t in zip(c.f.W,[a,b]):
            r,_,_=parse(t,w)
            r.update(page=p,locus_id=p+'.1',folio_group=p,split=label,effective_variables={'I':'H','L':'A','H':'1'})
            raw.append((r,h,'1'))
    return raw,d
def test():
    raw,d=rows()
    ref=json.loads(c.encode(c.U.collect(raw,d)))
    R=c.roster(raw,d,ref)
    grade=json.loads(c.encode(c.measured(R)))
    audit.verify(grade,ref)
    assert grade['all']['full']['rows']==10
    assert any(v['decision']=='none' for v in grade['strict']['sheet'].values())
    for key in ('margin','common','discordant','links','universal'):
        z=copy.deepcopy(grade);z['all']['full']['stats'][key][1]+=1
        try:audit.verify(z,ref)
        except AssertionError:pass
        else:raise AssertionError
    for changed in [raw[:-1],raw+[raw[0]]]:
        try:c.roster(changed,d,ref)
        except (AssertionError,RuntimeError,ValueError):pass
        else:raise AssertionError
    changed=copy.deepcopy(raw);changed[0][0]['split']='train'
    try:c.roster(changed,d,ref)
    except AssertionError:pass
    else:raise AssertionError
    try:c.decisions(dict(raw[0][0],text_without_comments='ab.cdef.gh'))
    except AssertionError:pass
    else:raise AssertionError
    a=grade['all']['full']
    # Full Cartesian check on the toy cohort.
    V=[c.J.frontier(*map(c.decisions,v)) for meta,v in R]
    opt={(sum(d for d,l in y),sum(l for d,l in y)) for y in itertools.product(*V)}
    assert a['stats']['margin']==[op(4*l-d for d,l in opt) for op in (min,max)]
    assert a['covered']==[str(op(c.F(2*l,d) for d,l in opt if d)) for op in (min,max)]
if __name__=='__main__':
    c.f.safe();test();print('rehearsal passed')
