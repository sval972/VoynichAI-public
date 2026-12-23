"""Window-local disclosure gate. First database pass receives no vowel distinction."""
from itertools import accumulate,pairwise
import json,re,sqlite3


def geometry(skeleton,bounds,sentinel,protected):
    words=json.loads(skeleton or "[]")
    bounds=json.loads(bounds or "[]")
    if len(bounds)!=max(len(words)-1,0) or any(x not in ("certain","uncertain") for x in bounds):
        raise ValueError("invalid boundary schema")
    units=[]; blocked=set()
    for i,w in enumerate(words):
        if not isinstance(w,str) or 'e' in w or 'o' in w:raise ValueError("unsafe projection")
        def collapse(m):
            variants=m[1].split(":")
            return variants[0] if len(set(variants))==1 else sentinel
        x=re.sub(r"\[([^\[\]]+)\]",collapse,w)
        if not re.fullmatch("[a-z~]+",x):
            x=sentinel
            # Unknown letters or extent can hide a bench across a token edge.
            # Protect adjacent tokens on this side and their spans on the other.
            blocked.update([i-1,i,i+1] if protected else [i])
        elif not re.fullmatch("[a-z~]+",w) or protected and re.search("[cs]h",x):
            blocked.add(i)
        units.append(x)
    for i,(x,y) in enumerate(pairwise(units)):
        if bounds[i]=="uncertain" or protected and x.endswith(("c","s")) and y.startswith("h"):
            blocked.update((i,i+1))
    # Keep the previous edge targets concealed at every address.
    if words:blocked.update((0,len(words)-1))
    offsets=list(accumulate(map(len,units),initial=0))
    return "".join(units),list(pairwise(offsets)),blocked


def plan(sa,ba,sb,bb,protected):
    tapes=[geometry(sa,ba,"!",protected),geometry(sb,bb,"?",protected)]
    (a,ar,ab),(b,br,bb)=tapes
    def common(x,y):
        return next((i for i,(u,v) in enumerate(zip(x,y)) if u!=v),min(len(x),len(y)))
    prefix=common(a,b);suffix=common(a[::-1],b[::-1])
    def side(x,y,spans,other,blocked,ob):
        safe={}; twins={}
        prohibited={u for i,(u0,u1) in enumerate(other) if i in ob for u in range(u0,u1)}
        byspan={s:i for i,s in enumerate(other)}
        for i,(lo,hi) in enumerate(spans):
            if i in blocked:continue
            shifts=set()
            if hi<=prefix:shifts.add(0)
            if lo>=len(x)-suffix:shifts.add(len(y)-len(x))
            if protected:
                if len(shifts)!=1:continue
                delta,=shifts
                # Reject any possible second alignment even partially overlapping this token.
                if len(x)!=len(y) and lo<prefix and hi>len(x)-suffix:continue
                if any(u in prohibited for u in range(lo+delta,hi+delta)):continue
            safe[i]=1
            if len(shifts)==1:
                d,=shifts
                j=byspan.get((lo+d,hi+d))
                if j is not None and j not in ob:twins[i]=j
        return safe,twins
    aa,abmap=side(a,b,ar,br,ab,bb)
    zz,bamap=side(b,a,br,ar,bb,ab)
    pairs=[[i,j] for i,j in abmap.items() if i in aa and j in zz and bamap.get(j)==i]
    return json.dumps([len(ar),len(br),sorted(aa),sorted(zz),pairs],separators=(",",":"))


SKELETON="replace(replace(json_extract(record_json,'$.segments'),'e','~'),'o','~')"
FILTER="source_id=? AND folio_group=? AND split=? AND page=? AND locus_id=? AND locus_type IN ('P0','P1')"


def project(db,g,split,page,locus,protected,sources,indices=None):
    # Both passes run in the same read transaction. No raw JSON or protected
    # token reaches Python. Only SQL-selected, positively allowed indices can
    # enter the second pass. Structural failure in either witness fails closed.
    if not db.in_transaction:raise RuntimeError("snapshot required")
    args=[(w if w in sources else "",g,split,page,locus) for w in ("IT","ZL")]
    sql="WITH a AS (SELECT "+SKELETON+" s,json_extract(record_json,'$.boundaries') b FROM loci WHERE "+FILTER+"), z AS (SELECT "+SKELETON+" s,json_extract(record_json,'$.boundaries') b FROM loci WHERE "+FILTER+") SELECT narrow_plan((SELECT s FROM a),(SELECT b FROM a),(SELECT s FROM z),(SELECT b FROM z),?)"
    n,m,aa,zz,pairs=json.loads(db.execute(sql,(*args[0],*args[1],int(protected))).fetchone()[0])
    if indices is not None:
        pairs=[(i,j) for i,j in pairs if i in indices]
        aa=[i for i,j in pairs]
        zz=[j for i,j in pairs]
    output=[]
    for params,allowed,size in zip(args,(aa,zz),(n,m)):
        tokens=[None]*size
        if allowed:
            for i,value in db.execute("""SELECT idx.value,json_extract(record_json,'$.segments['||idx.value||']')
                        FROM loci,json_each(?) idx WHERE """+FILTER,(json.dumps(allowed),*params)):
                if not isinstance(value,str) or not re.fullmatch("[a-z]+",value):raise ValueError("unsafe admitted token")
                if protected and re.search("[cs]h",value):raise ValueError("blocked token")
                tokens[i]=value
        output.append(tokens)
    # Equality here is restricted to positive, two-sided safe physical matches.
    left,right=output
    matched={i:j for i,j in pairs if left[i] is not None and left[i]==right[j]}
    return output,matched


def fixtures():
    db=sqlite3.connect(":memory:")
    db.create_function("narrow_plan",5,plan)
    db.execute("CREATE TABLE loci(source_id,folio_group,split,page,locus_id,locus_type,record_json)")
    def run(a,b,ba=None,bb=None,indices=None):
        db.execute("DELETE FROM loci")
        for w,t,bounds in (("IT",a,ba),("ZL",b,bb)):
            if t is None:continue
            rec=dict(segments=t,boundaries=bounds or ["certain"]*(len(t)-1))
            db.execute("INSERT INTO loci VALUES (?,?,?,?,?,?,?)",(w,"g","train","p","l","P0",json.dumps(rec)))
        return project(db,"g","train","p","l",True,("IT","ZL"),indices=indices)
    for c in ("c","s"):
        def sample(v,other):
            return run(["aa","dd",c+"h"+v,"kk","ii","tt","pp"],
                       ["aa","dd",c,"h"+other,"kk","ii","tt","pp"])
        normal=sample("e","o")
        assert normal==sample("o","e")==sample("[e:o]","[o:e]")
        assert normal[0]==[[None,"dd",None,"kk","ii","tt",None],[None,"dd",None,None,"kk","ii","tt",None]]
        def absent_bench(v):
            return run(["aa","dd",c+"h"+v,"kk","ii","tt"],["aa","dd","x"+v,"kk","ii","tt"])
        a=absent_bench("e")
        assert a==absent_bench("o") and a[0][1][2] is None
    a=["aa","dd","q?","la","tiny","book","fin"]
    assert run(a,a)[0][0][4:6]==["tiny","book"]
    assert all(w is None for w in run(a,None)[0][0])
    a=["aa","dd","la","mi","fa","tt"]
    b=["certain","certain","uncertain","certain","certain"]
    assert run(a,a,b,None)[0][1][2:4]==[None,None]
    # Indistinguishable insertion in repeated material must not acquire a partner.
    a=["aa","rd","rd","rd","bb"];b=["aa","rd","rd","bb"]
    assert not run(a,b)[1]
    a=["q","ak","che","rtl","a","y"];b=["q","ak","c","hoe","rtl","a","y"]
    z=run(a,b,indices={1,2,3})
    assert z[1]=={1:1,3:4} and z[0]==[[None,"ak",None,"rtl",None,None],[None,"ak",None,None,"rtl",None,None]]
    db.close()

if __name__=="__main__":fixtures()
