"""Positive allowlist, indexed read-only snapshot, two projections in custody."""
import re
import sqlite3
from collections import Counter

import limits as L
from records import sha,need,parse,pack,regular

FIELDS=set('witness locator page group sheet split words stratum measured'.split())
INDEX='sqlite_autoindex_loci_1'
WHERE=' FROM loci INDEXED BY '+INDEX+' WHERE source_id=? AND locus_id=?'
META='SELECT transcriber,page,folio_group,split,alphabet,locus_type,eligible'+WHERE
RAW='SELECT record_json'+WHERE
Q='''SELECT
 json_type(record_json,'$.strict_tokens'), json_array_length(record_json,'$.strict_tokens'),
 json_array_length(record_json,'$.boundaries'), record_json->>'$.text_without_comments',
 record_json->>'$.locus_number',record_json->>'$.source_id',record_json->>'$.source_sha256',
 record_json->>'$.alphabet',record_json->>'$.locus_id',record_json->>'$.split',
 record_json->>'$.page',record_json->>'$.folio_group',
 record_json->>'$.format_version',record_json->>'$.locus_type',
 record_json->>'$.locator',record_json->>'$.transcriber',
 json_type(record_json,'$.paragraph_start'),json_type(record_json,'$.invalid_locus'),
 json_type(record_json,'$.line_analysis_eligible'),record_json->'$.line_analysis_exclusions',
 record_json->'$.flags',record_json->'$.boundaries',record_json->'$.segments',
 record_json->'$.strict_tokens' '''+WHERE


def selected(allow,scope):
    return [i for i,r in enumerate(allow) if r['witness']==scope.split('-')[0]
            and ('-' not in scope or r['stratum']==['1','A','H'])]


def shape(rows):
    train=[r for r in rows if r['split']=='train']
    return [len(rows),sum(r['words'] for r in rows),len(set(r['sheet'] for r in rows)),
            len(set(r['group'] for r in rows)),len(train),sum(r['words'] for r in train),
            max(r['words'] for r in rows)]


def allowlist(rb,wb,pins,shapes,common,checks):
    need((sha(rb),sha(wb))==pins)
    header=parse(rb)
    receipt=parse(wb)
    need(set(header)=={'rows','prior'} and header['prior']==L.PRIOR)
    need(set(receipt)=={'missing_width_projection','checked','roster'})
    need(receipt['roster']==pins[0] and pack(receipt['checked'])==pack(checks))
    widths=receipt['missing_width_projection'].copy()
    measured=Counter()
    per={'IT':{},'ZL':{}}
    owners={}
    for r in header['rows']:
        need(set(r)==FIELDS)
        w,l,p,g,h=(r[k] for k in ('witness','locator','page','group','sheet'))
        need(all(type(x) is str and x for x in (w,l,p,g,h)))
        need(l not in per[w] and type(r['words']) is int and r['words']>=3)
        need(r['split'] in ('train','validation') and len(r['stratum'])==3)
        need(all(type(x) is str and x for x in r['stratum']))
        need(l.startswith(p+'.') and int(l[len(p)+1:])>1 and l==p+'.'+str(int(l[len(p)+1:])))
        need(owners.setdefault(g,(h,r['split']))==(h,r['split']))
        k=w+'/'+l
        if r['measured'] is None:
            value=widths.pop(k)
        else:
            need(k not in widths)
            measured[w]+=1
            value=r['measured']
        need(type(value) is list and len(value)==2 and all(type(v) is int and v>=r['words'] for v in value))
        r['width']=value[0]
        per[w][l]=r
    need(not widths and measured==checks)
    common_set=per['IT'].keys()&per['ZL'].keys()
    need(len(common_set)==common)
    for k in common_set:
        need(all(per['IT'][k][s]==per['ZL'][k][s] for s in ('page','group','sheet','split','stratum')))
    rows=header['rows']
    for name in L.SCOPES:
        need(shape([rows[i] for i in selected(rows,name)])==shapes[name])
    return rows


def first(text,meta,r):
    a=parse(text)
    w=r['witness']
    alphabet,pin=L.VERSION[w]
    n=r['words']
    number=int(r['locator'].split('.')[-1])
    need(a['locator'] in ('@','+','*'))
    need(a['transcriber'] in (None,meta[0]) and (a['transcriber'] or '')==meta[0])
    expected=dict(source_id=w,source_sha256=pin,alphabet=alphabet,format_version='2.0',
                  page=r['page'],folio_group=r['group'],split=r['split'],locus_number=number,
                  locus_id=r['locator'],locus_type=meta[5],paragraph_start=False,invalid_locus=False,
                  line_analysis_eligible=True,flags=[],line_analysis_exclusions=[],boundaries=['certain']*(n-1))
    need(pack({k:a[k] for k in expected})==pack(expected))
    words=a['strict_tokens']
    need(type(words) is list and len(words)==n and a['segments']==words)
    need(all(type(t) is str and re.fullmatch('[a-vx-z]+',t) for t in words))
    need('.'.join(words)==a['text_without_comments'] and sum(map(len,words))==r['width'])
    return words


def independent(fields,meta,r):
    kind,nt,ng,s,i,w,d,ab,l,part,page,g,v,t,loc,trans,start,invalid,eligible,exc,flags,gaps,segments,tokens=fields
    need(kind=='array' and nt==ng+1==r['words'])
    need((start,invalid,eligible,exc,flags)==('false','false','true','[]','[]'))
    need(type(i) is int and i>1 and l==page+'.'+str(i)==r['locator'])
    need((w,page,g,part)==(r['witness'],r['page'],r['group'],r['split']))
    need(v=='2.0' and (ab,d)==L.VERSION[w] and loc in ('@','+','*'))
    need((trans or '',page,g,part,ab,t,1)==meta)
    need(type(s) is str and len(s)-ng==r['width'])
    need(all(c in 'abcdefghijklmnopqrstuvxyz.' for c in s))
    sequence=s.split('.')
    need(len(sequence)==nt and all(sequence))
    need(sequence==parse(segments)==parse(tokens) and parse(gaps)==['certain']*ng)
    return sequence


def snapshot(path,allow,check):
    # Read metadata and validate exact cardinality for ALL keys before any JSON projection.
    uri=regular(path).resolve().as_uri()+'?mode=ro'
    db=sqlite3.connect(uri,uri=True,isolation_level=None,timeout=0)
    try:
        db.execute('PRAGMA query_only=ON')
        db.execute('PRAGMA trusted_schema=OFF')
        db.execute('PRAGMA temp_store=MEMORY')
        db.execute('BEGIN')
        need(db.execute('pragma query_only').fetchone()==(1,))
        need(db.execute("select type from sqlite_master where name='loci'").fetchall()==[('table',)])
        need([r[2] for r in db.execute('pragma index_info('+INDEX+')')]==['source_id','locus_id','transcriber'])
        for cmd in (META,RAW,Q):
            plan=db.execute('EXPLAIN QUERY PLAN '+cmd,(None,None)).fetchall()
            need(len(plan)==1 and 'SEARCH loci USING' in plan[0][3] and INDEX in plan[0][3]
                 and '(source_id=? AND locus_id=?)' in plan[0][3])
        headers=[]
        for r in allow:
            check()
            key=(r['witness'],r['locator'])
            meta,=db.execute(META,key).fetchall()
            need(type(meta[0]) is str and meta[1:5]==(r['page'],r['group'],r['split'],L.VERSION[key[0]][0]))
            need(meta[5] in ('P0','P1') and type(meta[6]) is int and meta[6]==1)
            headers.append((key,meta))
        result=[]
        for r,(key,meta) in zip(allow,headers,strict=True):
            check()
            (text,),=db.execute(RAW,key).fetchall()
            need(type(text) is str)
            words=first(text,meta,r)
            other,=db.execute(Q,key).fetchall()
            need(independent(other,meta,r)==words)
            result.append(words)
        db.execute('COMMIT')
        return result
    finally:
        db.close()
