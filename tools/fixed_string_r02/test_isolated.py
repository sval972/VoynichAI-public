"""Only disposable invented inputs. This module never imports the launcher or any binding."""
import sys
from pathlib import Path
if not (__debug__ and sys.flags.isolated and sys.dont_write_bytecode):
    raise SystemExit(81)
sys.path.insert(0,str(Path(__file__).resolve().parent))
import contextlib
import io
import time
import zipfile
from unittest.mock import patch
import limits as L
import fiction as F
import projection as P
import pipeline
import gate
from records import pack,sha,parse,need

T='2026-01-01T00:00:00Z'
CODE='E999999999999'
NAME='invented-parent'
RID='invented-proposal'


def answer(subject,n):
    return ('PROCEED AS FROZEN\n'+subject+'\nInvented only.\nMANDATORY CONDITIONS\n'+
            ''.join('- toy '+str(j)+'\n' for j in range(n))+'END OF COMPLETE REVIEW\n').encode()


def envelopes(mode):
    parent=answer(NAME,12)
    receipt=pack(dict(id=NAME,parent_id=None,disposition='PROCEED AS FROZEN',result_sha256=sha(parent)))
    body=answer(RID,2)
    if mode=='incomplete':
        body=body.split(b'END OF COMPLETE')[0]
    pin=pack({'toy':sha(b'toy')})
    buf=io.BytesIO()
    with zipfile.ZipFile(buf,'w') as z:
        z.writestr('PINS.json',pin)
        z.writestr('toy',b'bad' if mode=='zip' else b'toy')
    subject=dict(id=RID)
    req=dict(**subject,parent_id=NAME if mode!='parent' else 'different',stage='pre-target methods review',
             expected_filename=L.ORIGINAL,packet_sha256=sha(buf.getvalue()),prompt_sha256=sha(b'toy'))
    claim=dict(**subject,claim_token='invented')
    ret=dict(**claim,packet_sha256=req['packet_sha256'],prompt_sha256=req['prompt_sha256'],
             result_sha256=sha(body),filename=L.ORIGINAL)
    close=dict(**ret,parent_id=NAME,disposition='PROCEED AS FROZEN',return_commit='a'*40,closed_utc=T)
    common=dict(id=RID,packet_sha256=req['packet_sha256'],roster=L.ROSTER,as_of=T)
    owner=dict(**common,permission='one opaque full byte stream for exact selected membership only',
               raw_sha256=L.STREAM,raw_count=L.COUNT,one_shot=True,owner_authorized=True,
               no_other_decode=True,record_sha256=sha(b'toy permission'))
    if mode=='wrong':
        owner['permission']='other work'
    runtime=dict(**common,registered_id=CODE,python=L.PYTHON,official_installation_verified=mode!='runtime',
                 runtime_sha256=sha(b'toy runtime'))
    attest=dict(**common,registered_id=CODE,current_clear=mode!='stale',original_sha256=sha(body))
    conditions=['toy 0','toy 1']
    evidence=[dict(condition=t,accepted=True,record='toy') for t in conditions]
    if mode=='missing evidence':
        evidence.pop()
    blobs={'request.json':pack(req),'packet.zip':buf.getvalue(),'prompt.md':b'toy',
           'claim.json':pack(claim),'return.json':pack(ret),L.ORIGINAL:body,'receipt.json':pack(close),
           'reservation.json':pack(attest),'conditions.json':pack(evidence),'owner.json':pack(owner),
           'runtime.json':pack(runtime),'runtime_record':b'toy runtime','owner_record':b'toy permission',
           'parent_receipt':receipt,'parent_original':parent,'parent_hold':b'hold'}
    L.PRIOR_RECEIPT=sha(receipt)
    L.PRIOR_ORIGINAL=sha(parent)
    L.PRIOR_HOLD=sha(b'hold')
    if mode=='parent digest':
        blobs['parent_original']+=b' '
    if mode=='absent':
        del blobs['owner_record']
    blobs['registration']=('\n'.join([CODE,RID,NAME,sha(pin),sha(body),L.PRIOR_RECEIPT,L.INVENTORY,
        L.STREAM,L.SNAPSHOT,sha(pack(attest)),sha(pack(owner)),sha(pack(runtime)),sha(pack(evidence)),
        req['packet_sha256'],*conditions])+'\n').encode()
    grant=dict(id=RID,parent_id=NAME,registered_id=CODE,as_of=T,conditions=conditions,
               bindings={n:sha(b) for n,b in blobs.items()},pins=sha(pin),roster=L.ROSTER,
               snapshot=L.SNAPSHOT,inventory=L.INVENTORY,stream=L.STREAM,sole_registration=True,
               conditions_verified=True,scope_approved=True,one_shot_authorized=True,
               original_chain_verified=True,owner_record_verified=True,changed_standard_approved=True)
    blobs['supervisory_release.json']=pack(grant)
    if mode=='drift':
        blobs['registration']+=b' '
    return blobs,sha(pin)


def refused(fn):
    output=io.StringIO()
    with contextlib.redirect_stdout(output),contextlib.redirect_stderr(output):
        try:
            fn()
        except (ValueError,KeyError,FileNotFoundError,FileExistsError,OSError):
            need(not output.getvalue())
            return
    raise AssertionError('missing refusal')


def gate_checks():
    L.ID=RID
    L.PARENT=NAME
    L.ROSTER,L.SNAPSHOT,L.INVENTORY,L.STREAM,L.PYTHON=[sha(bytes([j])) for j in range(5)]
    for mode in ('parent','parent digest','zip','drift','wrong','absent','stale',
                 'runtime','missing evidence','incomplete'):
        b,h=envelopes(mode)
        refused(lambda:gate.approved(b,h))
    b,h=envelopes('valid')
    subject=gate.approved(b,h)
    with F.area() as root:
        home,parent,reg=[root/n for n in ('dummy','previous','registry')]
        for d in (home,parent,reg):
            d.mkdir()
        for d in (home,parent):
            (d/'received').mkdir()
        for key,data in b.items():
            if key.startswith('parent_'):
                dest=parent/{'parent_hold':'SUPERVISOR_DISPOSITION.md','parent_receipt':'received/receipt.json',
                             'parent_original':'received/'+L.ORIGINAL}[key]
            elif key=='registration':
                dest=reg/(CODE+'_FIXED_STRING.md')
            elif key in ('request.json','packet.zip','prompt.md'):
                dest=home/key
            else:
                dest=home/'received'/key
            dest.write_bytes(data)
        (home/'received/request.json').write_bytes(b['request.json'])
        prior=[]
        for stage in L.STAGES:
            def check():
                return gate.release(home,parent,reg,h,stage)
            refused(check)
            stamp=dict(id=RID,subject=subject,stage=stage,prior=prior,as_of=T,supervisor_launch=True,
                       no_conflict=True,no_new_exposure=True,no_reservation_change=True,
                       no_concurrent_writer=True,filesystem_unchanged=True,runtime_unchanged=True,
                       prior_exits_verified=True)
            place=home/'received'/(stage+'.clearance.json')
            place.write_bytes(pack(dict(stamp,supervisor_launch=False)))
            refused(check)
            place.write_bytes(pack(stamp))
            approved=check()
            need(approved[0]==subject)
            def take():
                gate.reserve(root/'attempt',root/'missing',stage,approved)
            take()
            refused(take)
            prior.append(sha(pack(stamp)))
        (home/'received/owner.json').unlink()
        refused(check)
    need(not root.exists())


def custody(mode):
    with F.area() as d,F.area() as store:
        bundle,L.SNAPSHOT,pin=F.build(d,mode=mode)
        L.STREAM,L.COUNT=pin.digest.hex(),pin.count
        db,arc=d/'toy.db',d/'toy.stream'
        L.DB_SIZE=db.stat().st_size
        if mode=='hash':
            L.SNAPSHOT='f'*64
        if mode=='journal':
            (d/'toy.db-journal').touch()
        rb,wb,pins,counts=bundle
        rows=P.allowlist(rb,wb,pins,L.SHAPES,44,counts)
        reads=[]
        original=P.pieces
        def fake(path,check):
            reads.append(1)
            for chunk in original(path,check):
                if mode=='early':
                    return
                yield chunk
            if mode=='late':
                raise OSError('injected')
            if mode=='mutation':
                with path.open('ab') as f:
                    f.write(b'x')
        def interrupt(*a):
            raise OSError('interruption')
        def bad(*a):
            return ['bad']
        query=P.BOTH.replace('SELECT record_json,',"SELECT record_json||' ',") if mode=='swap' else P.BOTH
        out=store/'scratch'
        def execute():
            return pipeline.execute('custody',out,'invented',rows,L.SHAPES,(db,arc),
                    pipeline.Budget(out,'custody',time.monotonic()),lambda:'invented')
        with (patch.object(P,'pieces',fake),patch.object(P,'BOTH',query),
              patch.object(P,'independent',bad if mode=='inconsistent' else P.independent),
              patch.object(P,'headers',interrupt if mode=='interrupt' else P.headers)):
            if mode=='valid':
                res=execute()
                need(res['seal']==sha((out/'custody.seal').read_bytes()))
                need(parse((out/'observations').read_bytes())==
                     [F.tokens(i,r['words']) for i,r in enumerate(rows)])
            else:
                refused(execute)
                need({f.name for f in out.iterdir()}=={'custody.start'})
            refused(execute)
            # Noncanonical database JSON must stop before consuming stream bytes.
            expected=int(mode not in ('hash','journal','interrupt','key','ineligible','db-duplicate','escape'))
            assert len(reads)==expected,mode
    need(not d.exists() and not store.exists())


if __name__=='__main__':
    gate_checks()
    L.VERSION={'IT':('EvaT','a'*64),'ZL':('Eva-','b'*64)}
    modes=('valid','hash','journal','interrupt','stream-swap','db-swap','stream-duplicate','db-duplicate',
           'ineligible','key','transcriber','padded','noncanonical','escape','framing','pin','disagree',
           'early','late','mutation','swap','inconsistent')
    for mode in modes:
        custody(mode)
    print('PASS invented gate and',len(modes),'snapshot cases')
