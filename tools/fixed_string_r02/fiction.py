"""Only manufactured inputs, including mock database, receipt, and digest authority."""
from contextlib import closing, contextmanager
from hashlib import sha256
import json
import sqlite3
from tempfile import TemporaryDirectory

import projection as J
from pathlib import Path
from records import need, pack, sha, filehash
from proof import Commitment

# count, total words, groups, sheets, maximum width, number shared with IT
CELLS = {
    'IT': [(41,210,9,9,12,0),(56,292,12,8,12,0),
           (47,473,10,8,14,0),(19,179,4,4,14,0)],
    'ZL': [(10,58,5,5,11,10),(19,91,7,5,11,19),
           (13,133,6,6,13,11),(4,33,2,2,13,4)]}


def layout():
    out = []
    for w,cells in CELLS.items():
        for c,(lines,total,groups,sheets,mx,common) in enumerate(cells):
            q,r = divmod(total-mx,lines-1)
            sizes = [mx]+[q+(i<r) for i in range(lines-1)]
            for i,n in enumerate(sizes):
                group = i%groups
                name = f'toy{c}g{group}'
                # First shared slots cycle over ZL's groups. Mirror that cycle on IT
                # before adding the IT-only groups.
                start = CELLS['ZL'][c][5]
                if w=='IT':
                    group = i%CELLS['ZL'][c][2] if i<start else (i-start)%groups
                    name = f'toy{c}g{group}'
                shared_groups,shared_sheets = CELLS['ZL'][c][2:4]
                if group < shared_groups:
                    sheet = group % shared_sheets
                else:
                    sheet = shared_sheets+(group-shared_groups)%(sheets-shared_sheets)
                page = name+'p'
                suffix = i+2+(100 if w=='ZL' and i>=common else 0)
                out.append(dict(witness=w, locator=page+'.'+str(suffix),page=page,group=name,
                            sheet=f'mock{c}s{sheet}',split=('train','validation')[c%2],words=n,
                            stratum=['1','A','H'] if c<2 else ['2','B','X'],
                            measured=[n*3,n*3] if i%2==0 else None))
    return out


def bundle(rows):
    rb = pack(dict(rows=rows,prior=J.L.PRIOR))
    checks = {w:sum(r['witness']==w and r['measured'] is not None for r in rows) for w in CELLS}
    missing = {r['witness']+'/'+r['locator']:[r['words']*3]*2 for r in rows if r['measured'] is None}
    wb = pack(dict(roster=sha(rb),checked=checks,missing_width_projection=missing))
    return rb,wb,(sha(rb),sha(wb)),checks


def tokens(i,n):
    return [chr(97+i//20%20)+chr(97+i%20)+chr(97+j%20) for j in range(n)]


def make(i,r):
    w = r['witness']
    seq = tokens(i,r['words'])
    return dict(source_id=w,source_sha256=('a' if w=='IT' else 'b')*64,
                alphabet='EvaT' if w=='IT' else 'Eva-',format_version='2.0',
                page=r['page'],folio_group=r['group'],split=r['split'],
                locus_number=int(r['locator'].split('.')[1]),locus_id=r['locator'],
                locator='@',locus_type='P0',transcriber=None,
                paragraph_start=False,invalid_locus=False,line_analysis_eligible=True,
                flags=[],line_analysis_exclusions=[],boundaries=['certain']*(len(seq)-1),
                segments=seq,strict_tokens=seq,text_without_comments='.'.join(seq),
                fake_note='Ã¶\n'+('u'*500))


def filler(i):
    return make(i,dict(witness='IT',locator=f'toyOther.{i+500}',page='toyOther',
                       group='toyOther',split='train',words=7))


def sqlrow(row):
    return (row['source_id'],row['locus_id'],row['transcriber'] or '',row['page'],
            row['folio_group'],row['split'],row['alphabet'],row['locus_type'],
            int(row['line_analysis_eligible']),json.dumps(row))


@contextmanager
def area():
    with TemporaryDirectory(dir=Path(__file__).resolve().parent,prefix='mock_') as place:
        yield Path(place)


def build(folder,n=209,mode='valid'):

    rows = layout()
    chosen = [make(i,r) for i,r in enumerate(rows)]
    other = [dict(x) for x in chosen]
    a,b = next((i,j) for i in range(1,40) for j in range(i+1,41)
               if rows[i]['words']==rows[j]['words'] and rows[i]['group']==rows[j]['group'])
    if mode in ('stream-swap','db-swap'):
        src = other if mode=='stream-swap' else chosen
        for k in ('segments','strict_tokens','text_without_comments'):
            src[a][k],src[b][k] = src[b][k],src[a][k]
    if mode=='padded':
        other[a]['locus_id']=other[a]['page']+'.0'+str(other[a]['locus_number'])
    if mode=='noncanonical':
        other[a]=dict(reversed(list(other[a].items())))
    if mode=='key':
        chosen[a]['locus_id'] += '0'
    if mode=='transcriber':
        chosen[a]['transcriber']='D'
    if mode=='stream-duplicate':
        other.append(dict(other[-1],transcriber='F',fake_note='different'))
    if mode=='db-duplicate':
        chosen.append(dict(chosen[-1],transcriber='F'))
    if mode=='ineligible':
        chosen[-1]['line_analysis_eligible']=False
    if mode=='disagree':
        chosen[-1]['segments']=other[-1]['segments']=['x']*len(chosen[-1]['segments'])
    def extend(first):
        yield from first
        yield from (filler(i) for i in range(n-209))
    digest = sha256()
    with (folder/'toy.stream').open('xb') as f:
        for k,r in enumerate(extend(other)):
            end = b'\n' if mode=='framing' and k==2 else b'\r\n'
            line = json.dumps(r,ensure_ascii=False).encode()+end
            need(f.write(line)==len(line))
            digest.update(line)
    archive = Commitment(digest.digest() if mode!='pin' else bytes(32),k+1)
    dbpath = folder/'toy.db'
    with closing(sqlite3.connect(dbpath)) as db:
        db.execute(J.DDL)
        db.executemany('insert into loci values (?,?,?,?,?,?,?,?,?,?)',map(sqlrow,extend(chosen)))
        if mode=='escape':
            db.execute('UPDATE loci SET record_json=? WHERE source_id=? AND locus_id=?',
                (json.dumps(chosen[a],ensure_ascii=False),chosen[a]['source_id'],chosen[a]['locus_id']))
        db.commit()
    return bundle(rows),filehash(dbpath),archive
