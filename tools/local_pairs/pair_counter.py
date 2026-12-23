"""Internal structural gates followed by exact-key supply. No file inputs or diagnostics."""
from collections import Counter
import json
import sqlite3
from locality_guard import VIEWS, Row, require, masks, number, windows, COLUMNS, blob, index

# The original line_analysis_exclusions is an array of fixed builder reason names.
# Evaluate only the four veto predicates and array validity. Never return the reasons.
CHECKS = ",".join(
    f"""instr(json_extract(record_json,'$.line_analysis_exclusions'),'"{reason}"')>0"""
    for reason in ("drawing_interruption","linked_fragment","truncated","not_eva_witness"))
GATE = f"""SELECT locus_id,locus_type,eligible,
  CASE WHEN json_type(record_json,'$.locus_number')='integer'
       THEN json_extract(record_json,'$.locus_number') END,
  json_type(record_json,'$.paragraph_start'),json_type(record_json,'$.paragraph_end'),
  json_type(record_json,'$.line_analysis_eligible'),json_type(record_json,'$.invalid_locus'),
  json_extract(record_json,'$.locator'),json_type(record_json,'$.line_analysis_exclusions'),
  json_array_length(record_json,'$.line_analysis_exclusions')=0,{CHECKS},
  alphabet IN ('Eva-','EvaT'),json_type(record_json,'$.page_variables'),
  coalesce(json_extract(record_json,'$.page_variables.L')=? AND
           json_extract(record_json,'$.page_variables.I')=?,0)
  FROM main.loci INDEXED BY sqlite_autoindex_loci_1
  WHERE source_id=? AND locus_id>=? COLLATE BINARY AND locus_id<? COLLATE BINARY
  AND page=? AND folio_group=? AND split=?"""
SUPPLY = """SELECT json_type(record_json,'$.segments'),json_array_length(record_json,'$.segments'),
  json_type(record_json,'$.boundaries'),json_extract(record_json,'$.boundaries')
  FROM main.loci INDEXED BY sqlite_autoindex_loci_1
  WHERE source_id=? AND locus_id=? COLLATE BINARY AND page=? AND folio_group=? AND split=?"""
PLAN = "SEARCH main.loci USING INDEX sqlite_autoindex_loci_1 (source_id=? AND locus_id"
PLANS = {GATE: PLAN+">? AND locus_id<?)", SUPPLY: PLAN+"=?)"}
PARTS = ("train","validation")
ARMS = ("strict","local")


def permit(op,a,b,schema,origin):
    ok = origin is None and (op==sqlite3.SQLITE_SELECT
        or (op==sqlite3.SQLITE_READ and schema=="main" and a=="loci" and b in COLUMNS|{"alphabet"})
        or (op==sqlite3.SQLITE_FUNCTION and b in
            ("json_type","json_extract","json_array_length","instr","coalesce")))
    return sqlite3.SQLITE_OK if ok else sqlite3.SQLITE_DENY


def check_plan(db, sql, args):
    plan=list(db.execute("EXPLAIN QUERY PLAN "+sql,args))
    require(len(plan)==1 and plan[0][-1]==PLANS[sql])


def paris(pages, packets, pins):
    require(len(packets)==len(pins)==2 and tuple(map(blob,packets))==pins)
    found=set()
    aux=sqlite3.connect(":memory:")
    try:
        aux.execute("PRAGMA temp_store=MEMORY")
        aux.execute("PRAGMA query_only=ON")
        for data in packets:
            text=data.decode("utf-8-sig")
            require(sorted(aux.execute("SELECT key FROM json_each(?)",(text,)))==[("IT",),("ZL",)])
            for w in VIEWS:
                # Project the keys only. Even a page with no assigned triples is retained.
                rows=list(aux.execute("SELECT key FROM json_each(?,?)",(text,f"$.{w}.per_page")))
                keys={k for k, in rows}
                require(rows and len(keys)==len(rows) and keys<=pages.keys())
                found.update(keys)
    finally:
        aux.close()
    return found


def paragraphs(rows):
    table=index(rows,frozenset(),True)
    denied=set()
    active=False
    previous=None
    for i,pair in sorted(table.items()):
        if previous!=i-1:
            active=False
        previous=i
        if (len(pair)!=2 or any(a.kind=="other" for a in pair.values()) or
                (pair[0].start,pair[0].end)!=(pair[1].start,pair[1].end)):
            active=False
            continue
        if pair[0].start:
            active=True
        if active:
            denied.add(i)
        if pair[0].end:
            active=False
    return denied


def opportunities(boundaries):
    require(type(boundaries) is list and all(x in ("certain","uncertain") for x in boundaries))
    edges=matched=0
    end=-1
    for i in range(1,len(boundaries)-1):
        if boundaries[i-1:i+2]==["certain"]*3:
            edges+=1
            if i>end:
                matched+=1
                end=i+1
    return edges,matched


def supply(db,args,ok):
    (item,)=db.execute(SUPPLY,args)
    kind,n,bkind,array=item
    require(kind==bkind=="array" and type(n) is int and n>0)
    b=json.loads(array)
    require(type(b) is list and len(b)==n-1)
    require(not ok or (n>=3 and all(x=="certain" for x in b)))
    return opportunities(b)


def compute(db,packets,seal,pages,strata,extra_pins,paris_count):
    require(tuple((k,*v) for k,v in pages.items())==seal.scope)
    require(type(seal.prior) is frozenset and all(
        p in pages and type(i) is int and i>0 for p,i in seal.prior))
    require(strata.keys()<=pages.keys())
    keys,blocks=masks(pages,packets[:5],seal)
    candidates=paris(pages,packets[5:],extra_pins)
    fixed=blocks|seal.prior
    for bank in keys:
        for key in bank:
            p=key.partition(".")[0]
            fixed.add((p,number(p,key)))
    db.set_authorizer(permit)
    ordinary,strict,early=Counter(),Counter(),Counter()
    hits=[[0]*5 for _ in VIEWS]
    unchecked=set.union(*keys)
    total=0
    ready=[]
    for p,(g,part,sheet) in pages.items():
        rows=[]
        potential=[]
        locs={}
        linked=set()
        for v,w in enumerate(VIEWS):
            args=(*strata.get(p,(None,None)),w,p+".",p+"/",p,g,part)
            check_plan(db,GATE,args)
            for data in db.execute(GATE,args):
                (key,t,ok,i,start,end,eligible,invalid,loc,kind,empty,drawing,link,
                 truncated,wrong,eva,variables,known)=data
                require(type(i) is int and number(p,key)==i)
                require(type(t) is str and len(t)==2 and "A"<=t[0]<="Z"
                        and t[1] in "abcdefghijklmnopqrstuvwxyz0123456789")
                require(type(loc) is str and len(loc)==1 and kind=="array" and variables=="object")
                require(all(x in ("true","false") for x in (start,end,eligible,invalid)))
                require(all(type(x) is int and x in (0,1)
                            for x in (ok,empty,drawing,link,truncated,wrong,eva,known)))
                require((eligible=="true")==bool(ok)==bool(empty) and eva!=wrong
                        and (invalid=="true")==(loc=="!"))
                require((v,i) not in locs)
                locs[v,i]=link
                if loc in ("=","~","&","/"):
                    linked.update(((v,i),(v,i-1)))
                normal=t in ("P0","P1")
                require(normal or not ok)
                rows.append(Row(v,i,t if normal else "other",start=="true",end=="true",0))
                if not normal:
                    continue
                ordinary[w]+=1
                early[w]+=(p=="f1r" and 1<=i<=6)
                strict[w]+=ok
                unchecked.discard(key)
                for j,bank in enumerate(keys):
                    hits[v][j]+=key in bank
                hits[v][-1]+=(p,i) in blocks
                if (eva and invalid=="false" and not (drawing or link or truncated or wrong)
                        and loc in ("@","+","*") and i!=1 and start=="false"
                        and p in strata and known):
                    potential.append((i,(w,key,p,g,part),ok,sheet))
        require(all(bool(link)==(k in linked) for k,link in locs.items()))
        veto=paragraphs(rows) if p in candidates else set()
        total+=len(veto)
        denied=windows(rows)|veto|{i for side,i in fixed if side==p}
        ready.extend(item[1:] for item in potential if item[0] not in denied)

    # Finish *all* mask, metadata and denominator checks before the first segment query.
    require(total==paris_count and not unchecked and tuple(early[w] for w in VIEWS)==(5,5))
    require(tuple(map(tuple,hits))==seal.hits)
    for counts,expected in ((ordinary,seal.ordinary),(strict,seal.strict)):
        require(tuple(counts[w] for w in VIEWS)==expected)
    sums={(w,part,arm):[0,0,0,set()] for w in VIEWS for part in PARTS for arm in ARMS}
    for args,ok,sheet in ready:
        check_plan(db,SUPPLY,args)
        edges,matched=supply(db,args,ok)
        if edges:
            for arm in ARMS if ok else ("local",):
                cell=sums[args[0],args[-1],arm]
                cell[0]+=edges
                cell[1]+=matched
                cell[2]+=1
                cell[3].add(sheet)
    def stats(cell):
        a,b,c,d=cell
        return dict(opportunities=a,disjoint=b,lines=c,sheets=len(d))
    return {w:{part:{arm:stats(sums[w,part,arm]) for arm in ARMS}
               for part in PARTS} for w in VIEWS}
