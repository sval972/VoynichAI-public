"""Count exchanged cuts. Only lengths, booleans and source addresses leave SQLite."""
from collections import Counter, defaultdict
from itertools import accumulate
from pathlib import Path
import json
import sqlite3

from tools.gc_compulsory_opportunity import projection
from tools.multiset_forecast_frame import snapshot
from tools.narrow_space_projection import SKELETON, geometry
from tools.reader_vote_address import connection
from tools.soft_space_opportunity import read


def exchanged(a, b):
    if len(a) != len(b) or sum(a) != sum(b):
        return None
    ca, cb = (set(accumulate(v, initial=0)) for v in (a, b))
    u, v = ca-cb, cb-ca
    if len(u) != 1 or len(v) != 1:
        return None
    x, y = min(u), min(v)
    if any(min(x,y) < c < max(x,y) for c in ca & cb):
        return None
    return max(c for c in ca & cb if c < min(x,y)), x, y, min(c for c in ca & cb if c > max(x,y))


def grade_fixture(raw, x, y):
    # Synthetic only. The census never registers this function with SQLite.
    from tools.reader_vote_address import CROSS
    pos = 0
    cuts = {}
    for sign in raw:
        if sign in '.,':
            cuts[pos] = sign
        else:
            pos += len(CROSS[sign])
    if ',' in (cuts.get(x),cuts.get(y)):
        return 'unknown'
    return ('neither','IT','ZL','both')[(x in cuts)+2*(y in cuts)]


BARE = "replace(replace(replace(replace(json_extract(record_json,'$.text_without_comments'),'.',''),',',''),' ',''),char(9),'')"
WHERE = "folio_group=? AND split=? AND page=? AND locus_id=? AND locus_type IN ('P0','P1')"


def gc_status(signs, tape, x, y):
    p = projection(signs or '')
    if not p or not signs:
        return 'unmapped'
    if p[0] != tape:
        return 'different_stream'
    if not {x,y} <= p[1]:
        return 'inside_one_gc_character'
    return 'both_offsets_located'


def protected_ceiling(sa, ba, sb, bb):
    # Necessary conditions only. Keep opposite vowels indistinguishable even
    # when their equal-width alternatives are bracketed. No grade is requested.
    a,ar,ab=geometry(sa,ba,'!',True)
    b,br,bbanned=geometry(sb,bb,'?',True)
    if len(ar)!=len(br):return 'unequal_count'
    if '!' in a or '?' in b:return 'unknown_extent_equal_count'
    if a!=b:return 'different_masked_stream'
    cuts=exchanged([hi-lo for lo,hi in ar],[hi-lo for lo,hi in br])
    if cuts is None:return 'no_exchange_on_common_stream'
    lo,_,_,hi=cuts
    if any(i in blocked and left<hi and right>lo for spans,blocked in ((ar,ab),(br,bbanned))
           for i,(left,right) in enumerate(spans)):
        return 'exchange_overlaps_barrier'
    return 'local_exchange_whole_stream_unverified'


def fixtures():
    pair = ([1,1,2,1],[1,2,1,1])
    assert exchanged(*pair) == (1,2,3,4)
    assert exchanged([1,1,3,1],[2,2,1,1]) is None
    assert exchanged([1,2,1,2],[3,1,1,1]) is None
    con = sqlite3.connect(':memory:')
    con.create_function('gc_status',4,gc_status)
    con.execute('create table sample(record_json)')
    for raw, expected in [('aa.aaa','IT'),('aaa.aa','ZL'),('aa.a.aa','both'),('aaaaa','neither'),('aa,aaa','unknown')]:
        con.execute('delete from sample')
        con.execute('insert into sample values (?)',(json.dumps({'text_without_comments':raw}),))
        assert con.execute("select gc_status("+BARE+",'aaaaa',2,3) from sample").fetchone() == ('both_offsets_located',)
        assert grade_fixture(raw,2,3) == expected
    assert gc_status('ama','aiina',2,4)=='inside_one_gc_character'
    for v in ('~','[~:~]'):
        a=json.dumps(['q','ch'+v,'a','bc','x'])
        b=json.dumps(['q','ch~','ab','c','x'])
        z=json.dumps(['certain']*4)
        assert protected_ceiling(a,z,b,z)=='local_exchange_whole_stream_unverified'
    con.close()


def reserved():
    alloc = read('results/E2402/allocation.json')
    lines = {row[2][0] for view in alloc.values() for rows in view.values() for row in rows}
    historical = {row[1] for row in read('results/exploratory/20261202_reeds_sign_support.json')['addresses']}
    old_copy = {row[2] for v in read('results/preparation/whole_copy_dispute_frame.json')['strata'].values() for row in v['locations']}
    return lines | historical | old_copy | {f'f1r.{i}' for i in range(1,7)}


def census():
    counts = Counter()
    masked = Counter()
    sheets = defaultdict(set)
    pool = []
    matches = []
    def add(label):
        counts[label] += 1
        sheets[label].add(sheet)
    with connection() as db:
        roster = snapshot(db)
        db.create_function('gc_status',4,gc_status)
        db.create_function('protected_ceiling',4,protected_ceiling)
        blocked = reserved()
        for g,sp,page,loc,sheet,hand,section,protected,sources in roster:
            add('previously_admitted_geometry')
            if loc in blocked or set(sources)!={'IT','ZL'}:
                continue
            add('clear_addresses_both')
            args=(g,sp,page,loc)
            # Fail closed at line level when a protected Parisel word is present
            # or could be hidden by an undecidable length. No vowels exported.
            records="SELECT source_id,record_json FROM loci WHERE "+WHERE+" AND source_id IN ('IT','ZL')"
            spans="""SELECT source_id,group_concat(value,'') tape,
                    json_group_array(length(value)) widths
                    FROM (SELECT source_id, j.key, j.value FROM rec,json_each(record_json,'$.segments') j
                          ORDER BY source_id,j.key) GROUP BY source_id"""
            cte="WITH rec AS ("+records+"), span AS ("+spans+") "
            safe="WITH rec AS ("+records+"), sk AS (SELECT source_id,"+SKELETON+" s,json_extract(record_json,'$.boundaries') b FROM rec) "
            guard=safe+""", skeleton_tapes AS (SELECT group_concat(value,'') tape FROM
                    (SELECT source_id,j.key,j.value FROM sk,json_each(s) j ORDER BY source_id,j.key) GROUP BY source_id)
                    SELECT EXISTS(SELECT 1 FROM skeleton_tapes WHERE tape GLOB '*[cs]h*' OR tape GLOB '*[^a-z~]*')"""
            if protected and db.execute(guard,args).fetchone()[0]:
                code=db.execute(safe+"""SELECT protected_ceiling(a.s,a.b,z.s,z.b)
                        FROM sk a,sk z WHERE a.source_id='IT' AND z.source_id='ZL'""",args).fetchone()[0]
                masked[code]+=1
                continue
            add('after_protected_bench_gate')
            strict=db.execute("WITH rec AS ("+records+""") SELECT count(*) FROM rec
                    WHERE json_extract(record_json,'$.line_analysis_eligible') AND
                    json_extract(record_json,'$.segments')=json_extract(record_json,'$.strict_tokens') AND
                    NOT EXISTS(SELECT 1 FROM json_each(record_json,'$.boundaries') WHERE value!='certain')
                    AND NOT EXISTS(SELECT 1 FROM json_each(record_json,'$.segments') WHERE value='' OR value GLOB '*[^a-z]*')""",args).fetchone()[0]
            if strict!=2:
                continue
            add('both_strict')
            widths,same=db.execute(cte+"""SELECT json_group_array(json(widths)),count(DISTINCT tape)=1
                        FROM (SELECT * FROM span ORDER BY source_id)""",args).fetchone()
            a,b=json.loads(widths)
            # Keep approved fitting-line metadata only, never any held spelling.
            pool.append((args,sheet,a,b,bool(same)))
            if len(a)!=len(b):continue
            add('equal_word_count')
            if not same:continue
            add('identical_stream')
            if a==b:continue
            add('different_divisions')
            cuts=exchanged(a,b)
            if cuts is None:continue
            add('one_exchange_same_flanks')
            lo,x,y,hi=cuts
            if lo==0 or hi==sum(a):continue
            add('internal_flanks')
            sql=cte+"SELECT gc_status("+BARE+",(SELECT tape FROM span WHERE source_id='IT'),?,?) FROM loci WHERE "+WHERE+" AND source_id='GC'"
            grade=db.execute(sql,(*args,x,y,*args)).fetchall()
            status=grade[0][0] if len(grade)==1 else 'GC_absent_or_duplicated'
            add(status)
            if status=='both_offsets_located':matches.append((args,sheet,cuts))
        summary=dict(cumulative_counts=counts,distinct_sheets={k:len(v) for k,v in sheets.items()},
                     protected_relaxed_screen=masked,aligned=len(matches),eligible_held_sheets=len({r[1] for r in matches}))
        if matches:
            summary.update(training_census(db,pool,matches))
        else:
            summary.update(duplicate_held_contexts=0,off_sheet_supported=0,ceiling_gain_vs_best_constant=0)
        return summary


def training_census(db,pool,matches):
    # SQLite temp tables live in RAM. Only agreed, internal training ranks are
    # indexed. Contexts and candidate parts never leave the database.
    db.execute('PRAGMA temp_store=MEMORY')
    db.execute('CREATE TEMP TABLE fit(sheet TEXT,w TEXT)')
    db.execute('CREATE TEMP TABLE held(sheet TEXT,tape TEXT,x INT,y INT)')
    for args,sheet,a,b,same in pool:
        if not same:continue
        spans=lambda widths:list(zip(accumulate([0]+widths[:-1]),accumulate(widths)))
        other=set(spans(b)[1:-1])
        ix=[i for i,span in enumerate(spans(a)) if i not in (0,len(a)-1) and span in other]
        db.execute("INSERT INTO fit SELECT ?, j.value FROM loci,json_each(record_json,'$.segments') j WHERE "+WHERE+
                   " AND source_id='IT' AND j.key IN (SELECT value FROM json_each(?))",(sheet,*args,json.dumps(ix)))
    for args,sheet,(lo,x,y,hi) in matches:
        db.execute("""INSERT INTO held SELECT ?,substr(group_concat(value,''),?,?),?,?
                     FROM (SELECT j.value FROM loci,json_each(record_json,'$.segments') j WHERE """+WHERE+
                   " AND source_id='IT' ORDER BY j.key)",(sheet,lo+1,hi-lo,x-lo,y-lo,*args))
    n,distinct=db.execute('SELECT count(*),count(DISTINCT ctx) FROM (SELECT json_array(tape,min(x,y),max(x,y)) ctx FROM held)').fetchone()
    support=db.execute("""SELECT sheet, (EXISTS(SELECT 1 FROM fit WHERE fit.sheet!=held.sheet AND w=substr(tape,1,x))
                     AND EXISTS(SELECT 1 FROM fit WHERE fit.sheet!=held.sheet AND w=substr(tape,x+1))) a,
                     (EXISTS(SELECT 1 FROM fit WHERE fit.sheet!=held.sheet AND w=substr(tape,1,y))
                     AND EXISTS(SELECT 1 FROM fit WHERE fit.sheet!=held.sheet AND w=substr(tape,y+1))) b FROM held""").fetchall()
    return dict(duplicate_held_contexts=n-distinct,off_sheet_supported=sum(a or b for _,a,b in support),
                both_options_supported=sum(a and b for _,a,b in support),supported_sheets=len({s for s,a,b in support if a or b}),
                ceiling_gain_vs_best_constant=n//2)


if __name__=='__main__':
    fixtures()
    result=census()
    Path('results/preparation/shifted_break_census.json').write_text(json.dumps(result,indent=2)+'\n')
    print(result)
