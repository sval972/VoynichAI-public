"""Unsigned local safeguards, downstream of independent receipt and supervisory review."""
import io
import re
import zipfile
import limits as L
from records import regular,sha,pack,parse,need,filehash,seal
from review_completion import parse_methods_review


def approved(blobs, request_id, expected, pins_hash, roster):
    q=parse(blobs['request.json'])
    claim=parse(blobs['claim.json'])
    ret=parse(blobs['return.json'])
    receipt=parse(blobs['receipt.json'])
    original=blobs[expected]
    grant=parse(blobs['supervisory_release.json'])
    attest=parse(blobs['reservation.json'])
    code=grant['registered_id']
    need(re.fullmatch('E[1-9][0-9]+',code))
    need(all(d['id']==request_id for d in (q,claim,ret,receipt,grant,attest)))
    need(q['parent_id'] is None and receipt['parent_id'] is None)
    need(q['expected_filename']==ret['filename']==expected and q['stage']=='pre-target methods review')
    need(type(claim['claim_token']) is str and claim['claim_token'] and claim['claim_token']==ret['claim_token'])
    need(re.fullmatch('[0-9a-f]{40}',receipt['return_commit']))
    for k,name in [('packet_sha256','packet.zip'),('prompt_sha256','prompt.md')]:
        need(q[k]==ret[k]==receipt[k]==sha(blobs[name]))
    with zipfile.ZipFile(io.BytesIO(blobs['packet.zip'])) as z:
        names=z.namelist()
        need(len(set(names))==len(names) and sha(z.read('PINS.json'))==pins_hash)
        records=parse(z.read('PINS.json'))
        need(set(names)==set(records)|{'PINS.json'})
        need(all(sha(z.read(n))==h for n,h in records.items()))
    v=parse_methods_review(request_id,original)
    need(receipt['disposition']==v.verdict=='PROCEED AS FROZEN')
    need(ret['result_sha256']==receipt['result_sha256']==sha(original))
    need(grant['conditions']==list(v.mandatory_conditions))
    need(attest==dict(id=request_id,registered_id=code,roster=roster,current_clear=True,
                      packet_sha256=q['packet_sha256'],original_sha256=sha(original),as_of=attest['as_of']))
    need(attest['current_clear'] is True and type(attest['as_of']) is str and attest['as_of'])
    registration=blobs['registration']
    for line in [code,request_id,pins_hash,sha(original),sha(blobs['reservation.json']),q['packet_sha256'],*v.mandatory_conditions]:
        need(line in registration.decode('utf8').splitlines())
    for name in ['sole_registration','conditions_verified','scope_approved','one_shot_authorized']:
        need(grant[name] is True)
    need(grant['bindings']=={n:sha(b) for n,b in blobs.items() if n!='supervisory_release.json'})
    need(grant['pins']==pins_hash and grant['roster']==roster)
    return sha(pack([code,request_id,sha(blobs['supervisory_release.json']),pins_hash]))


def release(home,registry,pins_hash):
    r=home/'received'
    blobs={n:regular(home/n).read_bytes() for n in ['request.json','packet.zip','prompt.md']}
    for n in ['claim.json','return.json',L.ORIGINAL,'receipt.json','reservation.json','supervisory_release.json']:
        blobs[n]=regular(r/n).read_bytes()
    need(regular(r/'request.json').read_bytes()==blobs['request.json'])
    code=parse(blobs['supervisory_release.json'])['registered_id']
    need(re.fullmatch('E[1-9][0-9]+',code))
    paths=list(registry.glob(code+'_*.md'))
    need(len(paths)==1 and paths[0].name==code+'_FIXED_STRING.md')
    blobs['registration']=regular(paths[0]).read_bytes()
    return approved(blobs,L.ID,L.ORIGINAL,pins_hash,L.ROSTER)


def reserve(anchor,ledger,stage,subject):
    i=L.STAGES.index(stage)
    if i==0:
        need(not ledger.exists())
        anchor.mkdir(exist_ok=False)
    need(anchor.is_dir() and not anchor.is_symlink() and not anchor.is_junction())
    need({p.name for p in anchor.iterdir()}==set(L.STAGES[:i]))
    for k in L.STAGES[:i]:
        need(regular(anchor/k).read_bytes()==pack([subject,k]))
    seal(anchor/stage,pack([subject,stage]))
