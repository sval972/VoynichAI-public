"""Unsigned local controls. Human or supervisory attestations require independent verification."""
import io
import re
import zipfile
from datetime import datetime, timezone
import limits as L
from records import regular,sha,pack,parse,need,seal,clean
from review_completion import parse_methods_review


def instant(s):
    need(type(s) is str and s.endswith('Z'))
    d=datetime.fromisoformat(s)
    need(d<=datetime.now(timezone.utc))
    return d


def linked(blobs):
    parent=parse(blobs['parent_receipt'])
    need(sha(blobs['parent_receipt'])==L.PRIOR_RECEIPT and parent['id']==L.PARENT)
    need(parent['parent_id'] is None and sha(blobs['parent_hold'])==L.PRIOR_HOLD)
    need(sha(blobs['parent_original'])==parent['result_sha256']==L.PRIOR_ORIGINAL)
    v=parse_methods_review(L.PARENT,blobs['parent_original'])
    need(parent['disposition']==v.verdict=='PROCEED AS FROZEN' and len(v.mandatory_conditions)==12)


def approved(blobs,pins_hash):
    linked(blobs)
    q,claim,ret,receipt,grant,attest,owner,runtime=[parse(blobs[n+'.json']) for n in
        ('request','claim','return','receipt','supervisory_release','reservation','owner','runtime')]
    original=blobs[L.ORIGINAL]
    code=grant['registered_id']
    need(re.fullmatch('E[1-9][0-9]+',code))
    need(all(d['id']==L.ID for d in (q,claim,ret,receipt,grant,attest,owner,runtime)))
    need(q['parent_id']==receipt['parent_id']==grant['parent_id']==L.PARENT)
    need(q['expected_filename']==ret['filename']==L.ORIGINAL and q['stage']=='pre-target methods review')
    need(type(claim['claim_token']) is str and claim['claim_token'] and claim['claim_token']==ret['claim_token'])
    need(re.fullmatch('[0-9a-f]{40}',receipt['return_commit']))
    for k,name in [('packet_sha256','packet.zip'),('prompt_sha256','prompt.md')]:
        need(q[k]==ret[k]==receipt[k]==sha(blobs[name]))
    with zipfile.ZipFile(io.BytesIO(blobs['packet.zip'])) as z:
        names=z.namelist()
        need(len(set(names))==len(names) and sha(z.read('PINS.json'))==pins_hash)
        pins=parse(z.read('PINS.json'))
        need(set(names)==set(pins)|{'PINS.json'})
        need(all(sha(z.read(n))==h for n,h in pins.items()))
    v=parse_methods_review(L.ID,original)
    need(receipt['disposition']==v.verdict=='PROCEED AS FROZEN')
    need(ret['result_sha256']==receipt['result_sha256']==sha(original))
    need(grant['conditions']==list(v.mandatory_conditions))
    need(len(set(v.mandatory_conditions))==len(v.mandatory_conditions))
    evidence=parse(blobs['conditions.json'])
    need(type(evidence) is list and len(evidence)==len(v.mandatory_conditions))
    for condition,row in zip(v.mandatory_conditions,evidence,strict=True):
        need(row['condition']==condition and row['accepted'] is True)
        need(type(row['record']) is str and row['record'].strip())
    need(attest['current_clear'] is True and attest['original_sha256']==sha(original))
    need(attest['registered_id']==runtime['registered_id']==code)
    need(all(d['packet_sha256']==q['packet_sha256'] and d['roster']==L.ROSTER for d in (attest,owner,runtime)))
    need(instant(receipt['closed_utc'])<=instant(attest['as_of'])<=instant(grant['as_of']))
    need(instant(runtime['as_of'])<=instant(grant['as_of']) and instant(owner['as_of'])<=instant(grant['as_of']))
    need(owner['permission']=='one opaque full byte stream for exact selected membership only')
    need(owner['raw_sha256']==L.STREAM and owner['raw_count']==L.COUNT and owner['one_shot'] is True)
    need(owner['owner_authorized'] is True and owner['no_other_decode'] is True)
    need(owner['record_sha256']==sha(blobs['owner_record']) and blobs['owner_record'].strip())
    need(runtime['python']==L.PYTHON and runtime['official_installation_verified'] is True)
    need(runtime['runtime_sha256']==sha(blobs['runtime_record']) and blobs['runtime_record'].strip())
    need(grant['snapshot']==L.SNAPSHOT and grant['inventory']==L.INVENTORY and grant['stream']==L.STREAM)
    registration=blobs['registration'].decode().splitlines()
    for line in [code,L.ID,L.PARENT,pins_hash,sha(original),L.PRIOR_RECEIPT,L.INVENTORY,L.STREAM,
                 L.SNAPSHOT,sha(blobs['reservation.json']),sha(blobs['owner.json']),sha(blobs['runtime.json']),
                 sha(blobs['conditions.json']),q['packet_sha256'],*v.mandatory_conditions]:
        need(line in registration)
    for name in ['sole_registration','conditions_verified','scope_approved','one_shot_authorized',
                 'original_chain_verified','owner_record_verified','changed_standard_approved']:
        need(grant[name] is True)
    need(grant['bindings']=={n:sha(b) for n,b in blobs.items() if n!='supervisory_release.json'})
    need(grant['pins']==pins_hash and grant['roster']==L.ROSTER)
    return sha(pack([code,L.ID,sha(blobs['supervisory_release.json']),pins_hash]))


def release(home,parent,registry,pins_hash,stage):
    r=home/'received'
    blobs={n:regular(home/n).read_bytes() for n in ['request.json','packet.zip','prompt.md']}
    for n in ['claim.json','return.json',L.ORIGINAL,'receipt.json','reservation.json','supervisory_release.json',
              'conditions.json','owner.json','runtime.json','owner_record','runtime_record']:
        blobs[n]=regular(r/n).read_bytes()
    need(regular(r/'request.json').read_bytes()==blobs['request.json'])
    blobs['parent_receipt']=regular(parent/'received'/'receipt.json').read_bytes()
    blobs['parent_original']=regular(parent/'received'/L.ORIGINAL).read_bytes()
    blobs['parent_hold']=regular(parent/'SUPERVISOR_DISPOSITION.md').read_bytes()
    grant=parse(blobs['supervisory_release.json'])
    code=grant['registered_id']
    need(re.fullmatch('E[1-9][0-9]+',code))
    paths=list(clean(registry).glob(code+'_*.md'))
    need(len(paths)==1 and paths[0].name==code+'_FIXED_STRING.md')
    blobs['registration']=regular(paths[0]).read_bytes()
    subject=approved(blobs,pins_hash)
    checks=[]
    for name in L.STAGES[:L.STAGES.index(stage)+1]:
        raw=regular(r/(name+'.clearance.json')).read_bytes()
        d=parse(raw)
        need(d['id']==L.ID and d['subject']==subject and d['stage']==name and d['prior']==checks)
        need(instant(grant['as_of'])<=instant(d['as_of']))
        for k in ('supervisor_launch','no_conflict','no_new_exposure','no_reservation_change',
                  'no_concurrent_writer','filesystem_unchanged','runtime_unchanged','prior_exits_verified'):
            need(d[k] is True)
        checks.append(sha(raw))
    return subject,checks


def reserve(anchor,ledger,stage,clearance):
    subject,checks=clearance
    clean(anchor)
    clean(ledger)
    i=L.STAGES.index(stage)
    if i==0:
        need(not ledger.exists())
        anchor.mkdir(exist_ok=False)
    need(anchor.is_dir() and clean(anchor)==anchor)
    need({p.name for p in anchor.iterdir()}==set(L.STAGES[:i]))
    for k,h in zip(L.STAGES[:i],checks[:-1],strict=True):
        need(regular(anchor/k).read_bytes()==pack([subject,k,h]))
    seal(anchor/stage,pack([subject,stage,checks[-1]]))
