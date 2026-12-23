"""Distance-two scope. Read guard from E2412 with extra indexed insertion check."""
from pathlib import Path
import ctypes as ct,sys,sqlite3
from ctypes import wintypes as wt
sys.path.insert(0,str(Path(__file__).resolve().parent))
from sheet_pair_input import ROOT,need,scope,identity,DB,select,SQL,PLAN,VERSIONS
from sheet_pair_coverage import project,folds
from sheet_pair_layouts import read as saved,PIN

def numbered(db,grants,design):
    rows=list(select(db,grants,design))
    sql=SQL.replace('locus_id,transcriber,locus_type,eligible,record_json','locus_id,rowid')
    ix={}
    for w,(alpha,_) in VERSIONS.items():
        for p,(g,s,_,_) in design.items():
            args=(w,p+'.',p+'/',p,g,s,alpha)
            need([v[-1] for v in db.execute('EXPLAIN QUERY PLAN '+sql,args)]==[PLAN])
            for loc,no in db.execute(sql,args):
                need((w,loc) not in ix and no>0)
                ix[w,loc]=no
    need(len(ix)==len(rows))
    for r,h,hand in rows:
        r['_serial']=ix[r['source_id'],r['locus_id']]
    return rows

def read():
    need(sys.flags.isolated and sys.dont_write_bytecode and ROOT==Path.cwd().resolve())
    grants,design=scope()
    identity()
    kernel=ct.WinDLL('kernel32',use_last_error=True)
    create=kernel.CreateFileW
    create.argtypes=[wt.LPCWSTR,wt.DWORD,wt.DWORD,ct.c_void_p,wt.DWORD,wt.DWORD,wt.HANDLE]
    create.restype=wt.HANDLE
    close=kernel.CloseHandle
    close.argtypes=[wt.HANDLE]
    h=create(str(DB),0x80000000,1,None,3,0x80,None)
    need(h not in (None,wt.HANDLE(-1).value))
    try:
        identity()
        db=sqlite3.connect(DB.as_uri()+'?mode=ro&immutable=1',uri=True,cached_statements=0)
        try:
            db.execute('PRAGMA trusted_schema=OFF')
            db.execute('PRAGMA temp_store=MEMORY')
            db.execute('PRAGMA query_only=ON')
            db.execute('BEGIN')
            rows=numbered(db,grants,design)
            need(db.in_transaction and db.execute('PRAGMA database_list').fetchall()==[(0,'main',str(DB))])
        finally:
            db.close()
        identity()
    finally:
        need(close(h))
    pin=saved('coverage',PIN)
    ro=saved('roster',pin['roster'])
    need(ro['folds']==folds(design) and {k:tuple(v) for k,v in ro['design'].items()}==design)
    need(project(rows,ro['folds'])[1]==saved('exposure',pin['exposure']))
    for w in VERSIONS:
        ordered=sorted((x for x,_,_ in rows if x['source_id']==w),key=lambda x:x['_serial'])
        need(all(x['source_line_start']<=x['source_line_end'] for x in ordered))
        need(all(a['source_line_end']<b['source_line_start'] for a,b in zip(ordered,ordered[1:])))
    return rows
