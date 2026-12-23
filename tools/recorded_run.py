"""E2416 executable. Synthetic batches and scoped development entry points are separate."""
from pathlib import Path
import sys,os,json,sqlite3,hashlib,time
sys.path.insert(0,str(Path(__file__).resolve().parent))
import recorded_fit as m
from recorded_fit import np,need
from recorded_opportunity import OUT,ROOT,collect,write
from adjacent_ordinal import src,geom
from ctypes import wintypes as wt
import ctypes as ct

def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def lock():
    pins=json.loads((OUT/'freeze.json').read_bytes())
    need(all(sha(ROOT/path)==h for path,h in pins.items()))
    need(src.PLAIN.pattern=='['+m.ABC+']+')
    need(sha(OUT/'opportunity.json')=='fd062c758911ac99ac38d0ade6af03a27571940260c9fd0dd858cf55771e5d60')

def cases(law):
    need(law in range(3))
    start=time.monotonic()
    for rep in range(20):
        name='control_%d_%02d.json'%(law,rep)
        need(not (OUT/name).exists())
        data=m.invented(law,rep)
        out,logits=m.evaluate(data)
        _,h,f,y=data
        need(len(set(h))==40)
        # Sufficient values for an independent no-refit check.
        write(name,dict(law=law,rep=rep,summary=out,rows=[[int(k),int(b),*z] for k,b,z in zip(h,y,logits,strict=True)]))
        if rep%5==4:print('completed',law,rep+1,round(time.monotonic()-start,2),flush=True)

class OnlyIT:
    def __init__(self,db):self.db=db
    def execute(self,q,params=()):
        if q==src.SQL:
            if params[0]=='ZL':return iter(())
            need(params[0]=='IT')
        elif params:
            need(q=='EXPLAIN QUERY PLAN '+src.SQL)
            need(params[0] in ('IT','ZL'))
        else:need(q=="SELECT sql FROM main.sqlite_schema WHERE type='table' AND name='loci'")
        return self.db.execute(q,params)

def inputs(kept,rank):
    grants,design=src.scope()
    index={x['address']:(x,h) for x,h in geom.layout('IT')}
    need(len(index)==2978 and set(index)==set(rank))
    bank={}
    src.identity()
    kernel=ct.WinDLL('kernel32',use_last_error=True)
    create=kernel.CreateFileW
    create.argtypes=[wt.LPCWSTR,wt.DWORD,wt.DWORD,ct.c_void_p,wt.DWORD,wt.DWORD,wt.HANDLE]
    create.restype=wt.HANDLE
    close=kernel.CloseHandle
    close.argtypes=[wt.HANDLE]
    h=create(str(src.DB),0x80000000,1,None,3,0x80,None)
    need(h not in (None,wt.HANDLE(-1).value))
    try:
        src.identity()
        db=sqlite3.connect(src.DB.as_uri()+'?mode=ro&immutable=1',uri=True,cached_statements=0)
        try:
            db.execute('PRAGMA trusted_schema=OFF')
            db.execute('PRAGMA temp_store=MEMORY')
            db.execute('PRAGMA query_only=ON')
            db.execute('BEGIN')
            for r,sheet,hand in src.select(OnlyIT(db),grants,design):
                need(r['source_id']=='IT')
                k=r['locus_id']
                x,ph=index.pop(k)
                need((r['page'],r['folio_group'],r['split'],sheet,hand,r['locus_type'],len(r['segments']),
                      r['source_line_start'],r['source_line_end'])==
                     (x['side'],x['group'],x['split'],x['sheet'],ph,x['kind'],x['slots'],*x['source_lines']))
                need(src.admission(r)==(x['rule'],x['usable']))
                if k in kept:
                    need(x['rule']=='strict' and all(kept[k][t]==v for t,v in x.items()))
                    bank[k]=m.features(r['segments'],rank[k])
            need(db.in_transaction and db.execute('PRAGMA database_list').fetchall()==[(0,'main',str(src.DB))])
        finally:db.close()
        src.identity()
    finally:need(close(h))
    need(not index and set(bank)==set(kept))
    return bank

def live():
    need(not (OUT/'started').exists() and not (OUT/'development.json').exists())
    import recorded_audit
    need(recorded_audit.controls()==json.loads((OUT/'calibration.json').read_bytes()))
    s,kept,rank,labels,pairs=collect()
    need(s==json.loads((OUT/'opportunity.json').read_bytes()))
    (OUT/'started').touch(exist_ok=False)
    bank=inputs(kept,rank)
    meta={k:(r['sheet'],r['fold']) for k,r in kept.items()}
    data=m.paired(bank,pairs,meta,labels)
    split=np.array([kept[i]['split'] for i,j in pairs])
    result,z=m.evaluate(data,split)
    saved=[[i,j,labels[i],*t] for (i,j),t in zip(pairs,z,strict=True)]
    write('development.json',dict(rows=saved,summary=result,freeze=sha(OUT/'freeze.json'),numpy=np.__version__))
    print('predictions saved, audit required')

if __name__=='__main__':
    need(sys.flags.isolated and sys.flags.dont_write_bytecode and __debug__ and Path.cwd()==ROOT)
    lock()
    if sys.argv[1:]==['development']:live()
    elif len(sys.argv)==3 and sys.argv[1]=='control':cases(int(sys.argv[2]))
    else:raise ValueError
