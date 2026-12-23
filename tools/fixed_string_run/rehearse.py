"""Invented fixtures only. No live gate, runtime bindings, corpus path or real registration."""
import sys
if not (__debug__ and sys.flags.isolated and sys.dont_write_bytecode):
    raise SystemExit(81)
import io
import json
import sqlite3
import subprocess
import tempfile
import threading
import time
import zipfile
from copy import deepcopy
from pathlib import Path

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import entry
for name in ('records','limits','projection','review_completion','gate','pipeline','producer','batch','checker','audit_batch'):
    path=HERE/(name+'.py')
    if not path.is_file():
        path=(HERE.parent if name=='review_completion' else HERE.parent/'fixed_string_bound')/(name+'.py')
    entry.load_source(name,path.read_bytes())
import limits as L, gate, projection, pipeline
from records import pack,sha,strict,filehash,seal,need


def rejected(f):
    try:
        f()
    except (ValueError,AssertionError,KeyError,OSError,TypeError,sqlite3.Error):
        return
    raise RuntimeError('invalid fixture accepted')


def mock_approval():
    rid='only-invented-fixture'
    tag='TEST.md'
    pins=pack({'toy':sha(b'test')})
    tmp=io.BytesIO()
    with zipfile.ZipFile(tmp,'w') as z:
        z.writestr(zipfile.ZipInfo('PINS.json'),pins)
        z.writestr(zipfile.ZipInfo('toy'),b'test')
    packet=tmp.getvalue()
    original=('PROCEED AS FROZEN\n'+rid+'\nNo actual release\nMANDATORY CONDITIONS\n- fixture only\nEND OF COMPLETE REVIEW\n').encode()
    p=sha(packet)
    a=sha(original)
    h=sha(pins)
    r=sha(b'invented roster')
    claim=dict(id=rid,claim_token='toy')
    generic=dict(id=rid,packet_sha256=p,prompt_sha256=sha(b'toy prompt'))
    att=pack(dict(id=rid,registered_id='E9999999999999',as_of='test',roster=r,current_clear=True,packet_sha256=p,original_sha256=a))
    # Use an artificial numeric identifier with no project registration.
    code='E9999999999999'
    registration='\n'.join((code,rid,h,a,sha(att),p,'fixture only')).encode()
    d={'request.json':pack(dict(**generic,parent_id=None,stage='pre-target methods review',expected_filename=tag)),
       'packet.zip':packet,'prompt.md':b'toy prompt',tag:original,'claim.json':pack(claim),
       'return.json':pack(dict(**generic,claim_token='toy',result_sha256=a,filename=tag)),
       'receipt.json':pack(dict(**generic,result_sha256=a,return_commit='a'*40,parent_id=None,disposition='PROCEED AS FROZEN')),
       'reservation.json':att,'registration':registration}
    grant=dict(id=rid,registered_id=code,conditions=['fixture only'],conditions_verified=True,
               sole_registration=True,one_shot_authorized=True,scope_approved=True,
               bindings={k:sha(b) for k,b in d.items()},roster=r,pins=h)
    d['supervisory_release.json']=pack(grant)
    def check(b):
        return gate.approved(b,rid,tag,h,r)
    need(check(d))
    for k in d:
        changed=d.copy()
        del changed[k]
        rejected(lambda:check(changed))
    for k in ('sole_registration','conditions_verified','scope_approved','one_shot_authorized','conditions'):
        v=d.copy()
        v['supervisory_release.json']=pack(dict(grant,**{k:False}))
        rejected(lambda:check(v))
    for key,value in [('reservation.json',att.replace(b'true',b'false')),
                      ('registration',b'wrong'),('claim.json',pack(dict(claim,claim_token='other'))),
                      ('receipt.json',d['receipt.json'].replace(b'PROCEED AS FROZEN',b'STOP'))]:
        v=d.copy()
        v[key]=value
        g=deepcopy(grant)
        g['bindings'][key]=sha(value)
        v['supervisory_release.json']=pack(g)
        rejected(lambda:check(v))
    rejected(lambda:gate.approved(d,'wrong',tag,h,r))
    return check(d)


def fixture():
    rows=[]
    payloads=[]
    extra={}
    for w in ('IT','ZL'):
        names=[['a','b','ab'],['c','ca','b'],['b','ab','a']] if w=='IT' else [
            ['ab','ab','abab'],['ab','abab','ab'],['ab','ab','ab']]
        for j,tokens in enumerate(names):
            page='toy'+str(j)
            loc=page+'.2'
            gp='invented'+str(j)
            part='validation' if j else 'train'
            width=sum(map(len,tokens))
            widths=[width,len(tokens)]
            rows.append(dict(witness=w,locator=loc,page=page,group=gp,sheet='sheet'+str(j),
                             split=part,stratum=['1','A','H'] if j<2 else ['2','B','T'],
                             words=3,measured=widths if j==0 else None))
            if j:
                extra[w+'/'+loc]=widths
            a,d=L.VERSION[w]
            payloads.append(dict(source_id=w,source_sha256=d,alphabet=a,format_version='2.0',locus_id=loc,
                              page=page,folio_group=gp,split=part,locus_number=2,locus_type='P1',
                              locator='+',paragraph_start=False,invalid_locus=False,flags=[],
                              transcriber=None,line_analysis_eligible=True,line_analysis_exclusions=[],
                              boundaries=['certain']*2,segments=tokens,strict_tokens=tokens,
                              text_without_comments='.'.join(tokens)))
    rb=pack(dict(rows=rows,prior=L.PRIOR))
    counts={'IT':1,'ZL':1}
    wb=pack(dict(roster=sha(rb),checked=counts,missing_width_projection=extra))
    shapes={s:([3,9,3,3,1,3,3] if '-' not in s else [2,6,2,2,1,3,3]) for s in L.SCOPES}
    pins=(sha(rb),sha(wb))
    for a,b in ((rb+b' ',wb),(rb,wb+b' ')):
        rejected(lambda:projection.allowlist(a,b,pins,shapes,3,counts))
    for k,value in [('split','final'),('locator','toy0.1'),('sheet',''),('witness','other'),('words',True)]:
        bad=strict(rb)
        bad['rows'][0][k]=value
        bad=pack(bad)
        badw=pack(dict(strict(wb),roster=sha(bad)))
        rejected(lambda:projection.allowlist(bad,badw,(sha(bad),sha(badw)),shapes,3,counts))
    return projection.allowlist(rb,wb,pins,shapes,3,counts),payloads,shapes


def make_db(p,rows,records):
    need(p.parent==Path.cwd() and p.name=='toy.db' and not p.exists())
    db=sqlite3.connect(p)
    db.execute('CREATE TABLE loci (source_id TEXT,locus_id TEXT,transcriber TEXT NOT NULL,page TEXT,folio_group TEXT,split TEXT,alphabet TEXT,locus_type TEXT,eligible INTEGER,record_json TEXT,PRIMARY KEY(source_id,locus_id,transcriber))')
    for r,v in zip(rows,records,strict=True):
        db.execute('insert into loci values(?,?,?,?,?,?,?,?,?,?)',(r['witness'],r['locator'],'',r['page'],r['group'],
                       r['split'],L.VERSION[r['witness']][0],'P1',1,json.dumps(v)))
    db.execute("insert into loci values('IT','never','','excluded','outside','final','EvaT','P1',1,'broken')")
    db.execute("insert into loci values('other','toy0.2','','excluded','outside','final','EvaT','P1',1,'broken')")
    db.commit()
    db.close()


def faults(p,rows,data):
    db=sqlite3.connect(p)
    def reject():
        rejected(lambda:projection.snapshot(p,rows,lambda:None))
    for k,value in [('source_id','other'),('format_version','2'),('source_sha256','bad'),
                    ('segments',[]),('text_without_comments','mismatch'),('flags',['invalid']),
                    ('transcriber','other'),('locator','!'),('locus_number',2.0),
                    ('invalid_locus',0),('paragraph_start',True),('line_analysis_eligible',1),
                    ('line_analysis_exclusions',['x']),('boundaries',['uncertain']*2),
                    ('strict_tokens',['a','b','?']),('alphabet','Eva-')]:
        db.execute("update loci set record_json=? where source_id='IT' and locus_id='toy0.2'",
                   (json.dumps(dict(data[0],**{k:value})),))
        db.commit()
        reject()
    db.execute("update loci set record_json=? where source_id='IT' and locus_id='toy0.2'",(json.dumps(data[0]),))
    db.commit()
    bad=deepcopy(rows)
    bad[-1]['width']+=1
    rejected(lambda:projection.snapshot(p,bad,lambda:None))
    db.execute("insert into loci select source_id,locus_id,'dup',page,folio_group,split,alphabet,locus_type,eligible,'broken' from loci where source_id='IT' and locus_id='toy1.2'")
    db.commit()
    reject()
    db.execute("delete from loci where source_id='IT' and locus_id='toy1.2'")
    db.commit()
    reject()
    db.close()


def isolated(action):
    root=Path.cwd()
    need(root.name.startswith('only-invented-string-') and (root/'synthetic').read_bytes()==b'test only')
    rows,data,shapes=fixture()
    subject=mock_approval()
    ledger=root/'artificial'
    anchor=root/'marker'
    db=root/'toy.db'
    if action=='make':
        make_db(db,rows,data)
        need(projection.snapshot(db,rows,lambda:None)==[v['strict_tokens'] for v in data])
        return
    if action in L.STAGES:
        gate.reserve(anchor,ledger,action,subject)
        budget=pipeline.Budget(ledger,action,entry.T0)
        done=threading.Event()
        watcher=threading.Thread(target=budget.watch,args=(done,),daemon=True)
        watcher.start()
        try:
            print(pipeline.execute(action,ledger,subject,rows,shapes,db if action=='custody' else None,
                                   budget,lambda:subject))
            budget.check(True)
        finally:
            done.set()
            watcher.join()
        return
    need(action=='faults')
    verified=strict((ledger/'aggregate').read_bytes())
    need(set(verified)=={'joint','scopes'} and verified['joint']=='defeated')
    need(verified['scopes']['IT']['full'][4]=='literal')
    need(verified['scopes']['ZL']['full'][4]=='compound')
    main=deepcopy(verified['scopes'])
    main['ZL']=deepcopy(main['IT'])
    need(pipeline.public(main,shapes)['joint']=='supported')
    main['IT']['full'][4]='unresolved'
    need(pipeline.public(main,shapes)['joint']=='unresolved')
    main['ZL']=verified['scopes']['ZL']
    need(pipeline.public(main,shapes)['joint']=='defeated')
    d=deepcopy(verified['scopes'])
    d['IT']['spelling']='probe'
    rejected(lambda:pipeline.public(d,shapes))
    d=deepcopy(verified['scopes'])
    d['IT']['word'][0][-1]+=1
    rejected(lambda:pipeline.public(d,shapes))
    for action in L.STAGES:
        rejected(lambda:gate.reserve(anchor,ledger,action,subject))
        rejected(lambda:gate.reserve(anchor,root/'different',action,'unrelated'))
    rejected(lambda:gate.reserve(anchor,root/'different','custody',subject))
    rejected(lambda:pipeline.read_history(ledger,'audit','wrong'))
    history=pipeline.read_history(ledger,'audit',subject)
    need(len(history[0])==10)
    for name in ('IT.proof','producer','produce.start','custody.seal','observations'):
        target=ledger/name
        raw=target.read_bytes()
        target.write_bytes(raw+b' ')
        rejected(lambda:pipeline.read_history(ledger,'audit',subject))
        target.write_bytes(raw)
    budget=pipeline.Budget(ledger,'custody',entry.T0)
    budget.limit=0
    rejected(lambda:budget.check(True))
    budget.limit=L.CPU['custody']
    budget.prior=L.WALL
    rejected(lambda:budget.check(True))
    budget.prior=0
    for cap in ('STORAGE','MEMORY'):
        old=getattr(L,cap)
        try:
            setattr(L,cap,0)
            rejected(lambda:budget.check(True))
        finally:
            setattr(L,cap,old)
    rejected(lambda:seal(ledger/'aggregate',b'overwritten'))
    need(strict((ledger/'aggregate').read_bytes())==verified)
    for i,case in enumerate(('stale','fault')):
        other=root/('fault'+str(i))
        marker=root/('once'+str(i))
        gate.reserve(marker,other,'custody',subject)
        b=pipeline.Budget(other,'custody',entry.T0)
        if case=='fault':
            b.limit=0
        rejected(lambda:pipeline.execute('custody',other,subject,rows,shapes,db,b,lambda:'different'))
        need((other/'custody.start').is_file() and not (other/'custody.seal').exists())
        rejected(lambda:gate.reserve(marker,other,'custody',subject))
        rejected(lambda:pipeline.read_history(other,'produce',subject))
    faults(db,rows,data)
    print('PASS conditional gate, metadata, projection, public schema, proofs, seals, faults, replays')


def main():
    if len(sys.argv)==2:
        isolated(sys.argv[1])
        return
    need(len(sys.argv)==1)
    parent=Path.cwd()/'tmp'
    parent.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir=parent,prefix='only-invented-string-') as d:
        root=Path(d)
        seal(root/'synthetic',b'test only')
        for part in ('make',*L.STAGES,'faults'):
            subprocess.run([sys.executable,'-I','-B',str(HERE/'rehearse.py'),part],
                           cwd=root,check=True,timeout=40)


if __name__=='__main__':
    main()
