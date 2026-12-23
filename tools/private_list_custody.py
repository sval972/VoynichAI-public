"""Restricted E2315 cohort reproduction. No role, clock value or spelling exported."""
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path
import json, random, re, sqlite3
from src.statistics.calendar_caption_inventory import PAGES, assess
from src.corpus.atomic_units import UnitMap

DB=Path('data/processed/corpus.sqlite3')
DEST=Path('results/E2404')
ADMIT=Path('results/preparation/private_list_membership.json')
ORDER=[8,6,5,18,11,22,13,9]

def enc(o):return json.dumps(o,sort_keys=True,separators=(',',':'),allow_nan=False).encode()
def digest(raw):return sha256(raw).hexdigest()
def read(p):return json.loads(Path(p).read_bytes())

def database_pin():
    assert not any(Path(str(DB)+s).exists() for s in ('-journal','-wal'))
    with DB.open('rb') as f:
        from hashlib import file_digest
        return file_digest(f,'sha256').hexdigest()

def cohort(db):
    # SQLite releases the boolean "all comments allowed" only. Both witness
    # arrays and text equality remain in local custody for old-stock replay.
    def allowed(comment):
        return bool(comment and re.fullmatch(r'!((?:0?[1-9])|1[0-2]):([0-5][0-9])',comment))
    db.create_function('is_allowed',1,allowed)
    split=read('data/metadata/folio_split.json')
    old=read('data/metadata/E719_preregistration.json')['bindings']
    assert digest(Path('data/metadata/folio_split.json').read_bytes())==old['data/metadata/folio_split.json']
    assert all(split[g]['split']=='train' for g in ('f71','f72'))
    assert all(p in split[p[:3]]['pages'] for p in PAGES)
    source={w:old[f'data/raw/transcriptions/{v}'] for w,v in [('IT','IT2a-n.txt'),('ZL','ZL3b-n.txt')]}
    sql="""SELECT source_id,locus_id,json_extract(record_json,'$.source_sha256'),
       json_extract(record_json,'$.source_line_start'),json_extract(record_json,'$.source_line_end'),
       CASE WHEN alphabet IN ('Eva-','EvaT') AND json_extract(record_json,'$.invalid_locus')=0
          AND json_extract(record_json,'$.locator') IN ('@','+','*','=','&','~','/')
          AND json_array_length(record_json,'$.flags')=0
          AND json_array_length(record_json,'$.strict_tokens')>0
          AND NOT EXISTS(SELECT 1 FROM json_each(record_json,'$.boundaries') WHERE value!='certain')
          AND NOT EXISTS(SELECT 1 FROM json_each(record_json,'$.inline_annotations') WHERE NOT is_allowed(value))
          THEN json_extract(record_json,'$.strict_tokens') END,
       json_extract(record_json,'$.text_without_comments')
       FROM loci WHERE page=? AND folio_group=? AND split='train' AND locus_type='Lz'
        AND source_id IN ('IT','ZL') ORDER BY locus_id,source_id"""
    views={v:{p:[] for p in PAGES} for v in ('ZL','IT','AGREE')}
    address=[];members=[]
    for page,n in PAGES.items():
        loci=defaultdict(dict)
        for w,loc,h,i,j,tok,complete in db.execute(sql,(page,page[:3])):
            assert h==source[w] and w not in loci[loc] and loc.startswith(page+'.')
            assert isinstance(i,int) and i<=j
            loci[loc][w]=(json.loads(tok) if tok else None,complete)
            address.append([w,page,loc,i,j])
        assert len(loci)==n
        for loc,records in sorted(loci.items()):
            assert set(records)=={'IT','ZL'}
            for w,(ws,_) in records.items():
                if ws:views[w][page].append((loc,ws))
            ws,_=records['IT']
            if ws and records['IT']==records['ZL']:
                views['AGREE'][page].append((loc,ws))
                if len(ws)==1:members.append([page,loc])
    raw={w:assess(v,False) for w,v in views.items()}
    pin=read('results/E2315/producer_receipt.json')['sha256']
    assert digest(enc(raw))==pin
    for w in raw:
        assert enc(raw[w])==Path(f'results/E2315/producer_{w}.json').read_bytes().rstrip(b'\r\n')
    counts=Counter(p for p,_ in members)
    assert [counts[p] for p in PAGES]==ORDER and len(address)==388
    return (dict(sources=source,source_rows=digest(enc(sorted(address))),membership=digest(enc(members)),
                 eligible=len(members),sizes=ORDER,old_digest=pin,database=database_pin()),
            views['AGREE'])

def opaque(agreed):
    maps=[UnitMap.read('data/raw/E008_sources/'+f) for f in ('STA-EvaT_def.bit','STA-Eva_def.bit')]
    rng=random.SystemRandom();output=[]
    for records in agreed.values():
        panel=[]
        for _,words in records:
            if len(words)!=1:continue
            a,b=[t.encode(words[0])[0] for t in maps]
            assert a==b
            panel.append(a)
        vocab=sorted(set(x for row in panel for x in row))
        rng.shuffle(vocab);names={s:i for i,s in enumerate(vocab)}
        bags=[sorted(names[x] for x in row) for row in panel]
        rng.shuffle(bags);output.append(bags)
    rng.shuffle(output)
    return output

def load_admitted(release=False):
    with sqlite3.connect(DB.resolve().as_uri()+'?mode=ro',uri=True) as db:
        db.execute('BEGIN')
        record,agreed=cohort(db)
        if release:
            assert record==read(ADMIT)
            return opaque(agreed)
        return record

if __name__=='__main__':
    data=load_admitted()
    with ADMIT.open('xb') as f:f.write(enc(data)+b'\n')
    print('Exact historical stock digest and 388 nominal source addresses checked;',data['eligible'],'admitted.')
