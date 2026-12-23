"""Fixed one-pass opportunity census. No score and no coordinates in output."""
from pathlib import Path
from collections import Counter,defaultdict
import json,sys
import ctypes as ct,sqlite3
from ctypes import wintypes as wt
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tools'))
import sheet_pair_input as src
from same_word_capacity import pins
import sheet_pair_layouts as geom
from trace_admission import safe,digest,owner,nested,package,need
from trace_capacity import Site,counts

OUT=ROOT/'reports/trace_separation'
PIN='72bbe4864141a1b8a305071dcdf4c193270d347104a48db52d730ca58372047d'
def manifest(grants,ro):
    p=ROOT/'results/feasibility/allen_20261130/receipts.json'
    safe(p)
    b=p.read_bytes()
    need(digest(b)==PIN)
    d=json.loads(b,object_pairs_hook=src.roster.unique)
    rec={v['page']:v for v in d['files']}
    need(len(d['files'])==len(rec)==168 and d['release']=='22 November 2026')
    need(set(rec)==set(ro)-{'fRos'})
    for p,t in rec.items():owner(p,t,grants,ro)
    return rec

def ordinary():
    grants,ro=src.scope()
    permitted={k:v for k,v in ro.items() if k!='fRos'}
    need(len(permitted)==168)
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
            rows=list(src.select(db,grants,permitted))
            need(db.in_transaction and db.execute('PRAGMA database_list').fetchall()==[(0,'main',str(src.DB))])
        finally:db.close()
        src.identity()
    finally:need(close(h))
    return ro,rows

def text():
    pins()
    d={}
    for w in ('IT','ZL'):
        ll=geom.layout(w)
        d[w]={x['address']:dict(x,hand=h) for x,h in ll}
        need(len(d[w])==len(ll))
    ro,rows=ordinary()
    bank={'IT':{},'ZL':{}}
    for r,h,hand in rows:
        k=r['locus_id']
        w=r['source_id']
        x=d[w][k]
        need(x['source_lines']==[r['source_line_start'],r['source_line_end']])
        rule,mask=src.admission(r)
        need((x['side'],x['group'],x['sheet'],x['split'],x['kind'],x['hand'],x['slots'],x['rule'],x['usable'])==
             (r['page'],r['folio_group'],h,r['split'],r['locus_type'],hand,len(r['segments']),rule,mask))
        need([i for i,c in enumerate(r['boundaries']) if c=='uncertain']==x['uncertain'])
        need(k not in bank[w])
        bank[w][k]=dict(segments=r['segments'],boundaries=r['boundaries'],locus_type=r['locus_type'],rule=rule)
    need(all({k for k,x in d[w].items() if x['side']!='fRos'}==set(bank[w]) for w in bank))
    labels={}
    targets=defaultdict(dict)
    why=Counter()
    cuts=Counter()
    for x in d['IT'].values():
        if x['side']=='fRos':why['composite' if x['rule']=='strict' else 'IT_non_strict']+=1
    for k,x in bank['IT'].items():
        p=d['IT'][k]['side']
        y=bank['ZL'].get(k)
        if x['rule']!='strict':why['IT_non_strict']+=1;continue
        if p=='fRos':why['composite']+=1;continue
        if y:
            need(all(d['IT'][k][field]==d['ZL'][k][field] for field in ('side','group','sheet','split','fold')))
        reason,choices=nested(x,y)
        why[reason]+=1
        cuts[reason]+=len(d['ZL'][k]['uncertain']) if y else 0
        if reason=='nested':
            need(choices)
            labels[k]=choices
            targets[p][k]=(''.join(y['segments']),sorted(choices))
    need(sum(why.values())==2978 and why['IT_non_strict']==466)
    return ro,why,cuts,dict(targets),labels

def project_all(ro,targets):
    grants,current=src.scope()
    need(current==ro)
    rec=manifest(grants,ro)
    records={}
    used=defaultdict(list)
    for p,T in sorted(targets.items()):
        owner(p,rec[p],grants,ro)
        path=ROOT/'tmp/allen_20261130'/(p+'.zip')
        safe(path)
        stage,proj=package(path.read_bytes(),rec[p],T)
        need(set(proj)==set(T))
        for k,M in proj.items():
            need(set(M)==set(T[k][1]) and k not in records)
            records[k]=M
        used[stage].append(p)
    return records,used

def run():
    need(sys.flags.isolated and sys.flags.dont_write_bytecode and sys.flags.no_site and __debug__ and Path.cwd()==ROOT)
    for key,val in json.loads((OUT/'freeze.json').read_bytes()).items():
        need(digest((ROOT/key).read_bytes())==val)
    dest=OUT/'capacity.json'
    need(not dest.exists())
    ro,why,cuts,targets,labels=text()
    projected,used=project_all(ro,targets)
    sites=[]
    need(set(labels)==set(projected))
    for k,D in labels.items():
        p=k.split('.')[0]
        g,s,h,_=ro[p]
        for i,c in D.items():
            sites.append(Site(p,h,s,k,i,c,*projected[k][i]))
    result=dict(rows=why,doubtful=cuts,packages=used,receipt=PIN,**counts(sites))
    need(result['sites']==cuts['nested'])
    raw=(json.dumps(result,sort_keys=True,indent=1)+'\n').encode()
    with dest.open('xb') as f:f.write(raw)
    need(dest.read_bytes()==raw)
    print(digest(raw),result['capacity'])
if __name__=='__main__':
    try:run()
    except Exception as err:
        import traceback
        print('HOLD',type(err).__name__,[(Path(f.filename).name,f.lineno) for f in traceback.extract_tb(err.__traceback__)])
        raise SystemExit(1) from None
