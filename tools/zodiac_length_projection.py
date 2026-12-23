"""Cohort membership and anonymous lengths; no native reads on import."""
from collections import Counter
from functools import lru_cache
import json
import re
import sqlite3
from pathlib import Path
from tools import private_list_custody as original
from tools.zodiac_profile_sensitivity import CROSS,FSG,STA

KINDS=("literal","STA","v101","FSG","mixed")


def parse_lengths(word,edges,check=False):
    if check:
        @lru_cache(None)
        def end(i):
            if i==0:return {0}
            return {cost+n for sp,cost in edges if i>=len(sp) and word[i-len(sp):i]==sp for n in end(i-len(sp))}
        return end(len(word))
    reach=[set() for _ in range(len(word)+1)];reach[0]={0}
    for i in range(len(word)):
        for sp,cost in edges:
            if word.startswith(sp,i):reach[i+len(sp)].update(n+cost for n in reach[i])
    return reach[-1]


def checked_sta(word,table):
    cells=[None]*len(word)
    for rule in sorted(table.rules,key=lambda r:-len(r.spelling)):
        for i in range(len(word)-len(rule.spelling)+1):
            j=i+len(rule.spelling)
            if all(k is None for k in cells[i:j]) and word[i:j]==rule.spelling:
                cells[i:j]=[(i,rule.code)]*len(rule.spelling)
    if None in cells:raise ValueError("unmapped STA unit")
    return [v[1] for i,v in enumerate(cells) if v[0]==i]


def possibilities(word,require_agree=True):
    assert re.fullmatch("[a-z]+",word)
    sta=[]
    for table in STA.values():
        try:primary=table.encode(word)[0]
        except ValueError:primary=None
        try:secondary=checked_sta(word,table)
        except ValueError:secondary=None
        assert secondary==primary
        sta.append(primary)
    # E2404's successfully converted cohort is a positive integrity control.
    if require_agree:assert sta[0] is not None and sta[0]==sta[1]
    def parsed(edges):
        answer=parse_lengths(word,edges)
        assert answer==parse_lengths(word,edges,True)
        return sorted(answer)
    v101={(sp,len(u)) for u,sp in CROSS.items()}
    fsg={(sp,len(u)) for u,sp in FSG}
    a=parsed(v101);b=parsed(fsg)
    sta_lengths=[] if None in sta else sorted({len(v) for v in sta})
    mix=v101|fsg|{("j",1)}|{(rule.spelling,1) for table in STA.values() for rule in table.rules}|{(ch,1) for ch in word}
    return dict(literal=[len(word)],STA=sta_lengths,v101=a,FSG=b,mixed=parsed(mix) if a and b and sta_lengths else [])


def project(db,pages,expected):
    db.create_function("clock_allowed",1,lambda comment:bool(comment and re.fullmatch(r"!((?:0?[1-9])|1[0-2]):([0-5][0-9])",comment)))
    address=[];members=[]
    views={k:[] for k in KINDS}
    sql="""WITH base AS (SELECT source_id,locus_id,record_json,alphabet
        FROM loci WHERE page=? AND folio_group=? AND split='train' AND locus_type='Lz' AND source_id IN ('IT','ZL')),
        plain AS (SELECT source_id,locus_id,json_extract(record_json,'$.strict_tokens[0]') word,
          json_extract(record_json,'$.text_without_comments') complete_text FROM base
          WHERE alphabet IN ('Eva-','EvaT') AND json_extract(record_json,'$.invalid_locus')=0
          AND json_extract(record_json,'$.locator') IN ('@','+','*','=','&','~','/')
          AND json_array_length(record_json,'$.flags')=0 AND json_array_length(record_json,'$.strict_tokens')=1
          AND NOT EXISTS (SELECT 1 FROM json_each(record_json,'$.boundaries') WHERE value!='certain')
          AND NOT EXISTS (SELECT 1 FROM json_each(record_json,'$.inline_annotations') WHERE NOT clock_allowed(value)))
        SELECT i.locus_id,i.word FROM plain i JOIN plain z USING(locus_id)
        WHERE i.source_id='IT' AND z.source_id='ZL' AND i.word=z.word AND i.complete_text IS z.complete_text ORDER BY i.locus_id"""
    rows_by_panel=[]
    for page,n in pages.items():
        args=(page,page[:3])
        meta=list(db.execute("""SELECT source_id,locus_id,json_extract(record_json,'$.source_sha256'),
            json_extract(record_json,'$.source_line_start'),json_extract(record_json,'$.source_line_end')
            FROM loci WHERE page=? AND folio_group=? AND split='train' AND locus_type='Lz' AND source_id IN ('IT','ZL')""",args))
        assert len(meta)==2*n and len({(w,loc) for w,loc,*_ in meta})==len(meta)
        for w,loc,pin,i,j in meta:
            assert pin==expected["sources"][w] and loc.startswith(page+".") and type(i) is int and type(j) is int and i<=j
            address.append([w,page,loc,i,j])
        admitted=list(db.execute(sql,args))
        members.extend([page,loc] for loc,_ in admitted);rows_by_panel.append(admitted)
    assert len(members)==expected["eligible"] and list(map(len,rows_by_panel))==expected["sizes"]
    assert original.digest(original.enc(sorted(address)))==expected["source_rows"]
    assert original.digest(original.enc(members))==expected["membership"]
    for panel in rows_by_panel:
        family=[possibilities(word) for _,word in panel]
        for k in KINDS:views[k].append(sorted(row[k] for row in family))
    return {k:sorted(v) for k,v in views.items()}


def native():
    expected=original.read(original.ADMIT)
    assert original.database_pin()==expected["database"]
    split=original.read("data/metadata/folio_split.json")
    assert all(p in split[p[:3]]["pages"] and split[p[:3]]["split"]=="train" for p in original.PAGES)
    with sqlite3.connect(original.DB.resolve().as_uri()+"?mode=ro",uri=True) as db:
        db.execute("BEGIN")
        views=project(db,original.PAGES,expected)
    assert original.database_pin()==expected["database"]
    return views
