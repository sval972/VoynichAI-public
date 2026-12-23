"""Role-first native Currier projection; protected bodies stay opaque bytes."""
from collections import Counter
from hashlib import sha256
import re
from tools import E1504 as observation
from src.corpus import ivtff

ALPHABET='ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789'


def logical(blob):
    pending=None;start=None
    for n,line in enumerate(blob.splitlines(),1):
        if pending is None:
            if not line or line.startswith(b'#'):continue
            pending=line;start=n
        else:
            assert line.startswith(b'/'),'CONTINUATION_PREFIX'
            pending+=line[1:]
        if pending.endswith(b'/'):pending=pending[:-1];continue
        yield start,n,pending
        pending=None
    assert pending is None,'UNTERMINATED_CONTINUATION'


def metadata(prefix,audit):
    text=prefix.decode('ascii')
    if not audit:
        m=ivtff.LOCUS.fullmatch(text)
        return None if m is None else {k:v for k,v in m.groupdict().items() if k!='text'}
    if ',' not in text:return None
    assert text.startswith('<') and text.endswith('>')
    left,right=text[1:-1].split(',');page,number=left.rsplit('.',1)
    assert re.fullmatch(r'f[^.>]+',page) and number.isdigit()
    ts=right.split(';');assert len(ts)<=2 and len(ts[0])==3 and re.fullmatch(r'[A-Z][a-z0-9]',ts[0][1:]) and (len(ts)==1 or len(ts[1])==1)
    return dict(page=page,number=number,locator=ts[0][0],kind=ts[0][1:],transcriber=ts[1] if len(ts)==2 else None)


def native_words(text,audit):
    if not audit:
        try:v=ivtff.text_view(text)
        except ValueError:return None
        if set(v['flags'])-{'uppercase','not_plain_lowercase_eva'}:return None
        cleaned=v['text_without_comments']
    else:
        pieces=[];bad=False;i=0
        while i<len(text):
            c=text[i]
            if c=='<':
                end=text.find('>',i+1)
                if end<0:return None
                value=text[i+1:end]
                if value in ('-','~'):bad=True;pieces.append('.')
                elif value in ('%','$'):pass
                elif value.startswith('!'):
                    if re.search(r'truncat|cut off|incomplete',value,re.I):bad=True
                elif re.fullmatch(r'@[A-Z]=.',value):pass
                else:return None
                i=end+1;continue
            if c=='>':return None
            if not c.isspace():pieces.append(c)
            i+=1
        if bad:return None
        cleaned=''.join(pieces)
    if not re.fullmatch(r'[A-Z0-9]+(?:\.[A-Z0-9]+)*',cleaned):return None
    return cleaned.split('.')


def project(blob,split,audit,expected_source_shape=True,decode_observer=lambda identity:None):
    first=blob.splitlines()[0].decode('ascii').split();assert first[:3]==['#=IVTFF','Curr','2.0']
    page=None;pages=set();seen=set();records=[];linked=set()
    for start,end,line in logical(blob):
        cut=line.find(b'>');assert 0<cut<256,'METADATA_PREFIX'
        prefix=line[:cut+1];m=metadata(prefix,audit)
        if m is None:
            p=ivtff.PAGE.fullmatch(prefix.decode('ascii'));assert p and p.group(1) not in pages,'PAGE_HEADER'
            page=p.group(1);pages.add(page);group=ivtff.folio_group(page);assert group in split and page in split[group]['pages'],'UNKNOWN_PAGE_OR_GROUP';continue
        assert m['page']==page,'PAGE_LOCUS_CONTRADICTION';group=ivtff.folio_group(page);assert group in split and page in split[group]['pages'];role=split[group]['split'];key=(page,int(m['number']),m['transcriber']);assert key not in seen,'DUPLICATE_LOCUS';seen.add(key)
        identity=dict(source_index=start,source_line_start=start,source_line_end=end,locus=f"{page}.{m['number']}",page=page,group=group,analysis_role=role,locator=m['locator'],locus_type=m['kind'],transcriber=m['transcriber'])
        records.append((identity,line[cut+1:] if role=='train' else None))
        if m['locator'] in ('=','~','&','/'):
            linked.add((page,int(m['number'])));linked.add((page,int(m['number'])-1))
    if expected_source_shape:assert (len(records),len(pages))==(2196,131),'ORIGINAL_SOURCE_METADATA_SHAPE'
    ledger=[];accepted=[];decoded=0
    for identity,body in records:
        reasons=[]
        if identity['analysis_role']!='train':reasons=['ROLE_METADATA_ONLY']
        else:
            if identity['locus_type'] not in ('P0','P1'):reasons.append('NOT_P0_P1')
            if identity['locator']=='!':reasons.append('INVALID_LOCUS')
            if (identity['page'],int(identity['locus'].rsplit('.',1)[1])) in linked:reasons.append('LINKED_FRAGMENT')
        record=dict(identity)
        if not reasons:
            assert identity['analysis_role']=='train' and body is not None
            decode_observer(identity);decoded+=1;text=body.decode('ascii');record['TRAIN_body_sha256']=sha256(body).hexdigest();words=native_words(text,audit)
            if words is None:reasons.append('NONREGULAR_OR_UNCERTAIN_NATIVE')
            elif not 3<=len(words)<=64:reasons.append('OUTSIDE_K3_64')
            else:
                tail=words[1:];accepted.append(dict(identity,K=len(words),tail=tail,tail_digest=sha256(observation.encode(tail)).hexdigest(),lengths=list(map(len,tail))))
        ledger.append(record|dict(eligible=not reasons,exclusions=reasons))
    assert len(ledger)==len(records) and len(accepted)==sum(x['eligible'] for x in ledger)
    assert all(x['analysis_role']=='train' for x in accepted)
    return dict(rows=accepted,ledger=ledger,metadata_shape=dict(loci=len(records),pages=len(pages)),body_decodes=dict(TRAIN=decoded,VAL=0,FINAL=0,provider_TEST=0),opaque_nonTRAIN_bodies_not_projected=True,wholefile_integrity_and_format_byte_routing_disclosed=True)


def observation_frame(projection,audit):
    source=projection['rows'];words=sorted({w for r in source for w in r['tail']});index={w:i for i,w in enumerate(words)};flags=[int(w[0]=='4')+2*int(w[-1]=='9') for w in words] if audit else [int(w.startswith('4'))+2*int(w.endswith('9')) for w in words]
    features=[dict(word_digest=sha256(w.encode()).hexdigest(),length=len(w),flags=f) for w,f in zip(words,flags,strict=True)]
    rows=[{k:r[k] for k in ('source_index','source_line_start','source_line_end','locus','page','group','analysis_role','transcriber','locator','locus_type','tail_digest')}|dict(states=[index[w] for w in r['tail']],lengths=r['lengths']) for r in source]
    support=observation.core.support(rows,flags,audit);support.update(lines=len(rows),groups=len({r['group'] for r in rows}),tail_words=sum(len(r['states']) for r in rows),native_codepoints=sum(sum(r['lengths']) for r in rows),word_types=len(words));support['passes']=support['opportunities']>=100 and support['opportunity_groups']>=20 and support['mobile_lines']>=30 and support['mobile_groups']>=10
    return dict(rows=rows,features=features,flags=flags,support=support)
