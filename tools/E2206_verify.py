"""Verify new emitted artifacts only, with independent scalar laws and sampler."""
from collections import Counter,defaultdict
from fractions import Fraction
from itertools import accumulate
from math import fsum,log,log2,sqrt
from pathlib import Path
from random import Random
import json,sys,time
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E2206 as run
from tools.E2206_independent import Law
from src.statistics.prefix_count_separability import properties

def matching(a,b):
    if isinstance(a,float) or isinstance(b,float):
        assert abs(a-b)<1e-9,(a,b)
    elif isinstance(a,dict):
        assert a.keys()==b.keys()
        for k in a:matching(a[k],b[k])
    elif isinstance(a,(tuple,list)):
        assert len(a)==len(b)
        for x,y in zip(a,b,strict=True):matching(x,y)
    else:assert a==b,(a,b)

class Hazard:
    def __init__(self,texts,law):
        self.total=[Counter(),Counter()]
        self.one=defaultdict(Counter)
        self.two=defaultdict(Counter)
        self.law=law
        for text in texts:
            a=b=law.start;wi=0
            for j,char in enumerate(text):
                a,b=b,law.index[char]
                if char==" ":wi+=1;continue
                event=2 if j+1==len(text) else 1 if text[j+1]==" " else 0
                role=int(wi>0)
                self.total[role][event]+=1
                self.one[role,b][event]+=1
                self.two[role,a,b][event]+=1
    def row(self,first,a,b,scale=1.):
        role=0 if first else 1;width=2 if first else 3
        totals=self.total[role];one=self.one.get((role,b),{});two=self.two.get((role,a,b),{})
        values=[]
        for event in range(width):
            p0=(totals[event]+1)/(sum(totals.values())+width)
            p1=(20*p0+one.get(event,0))/(20+sum(one.values()))
            values.append((20*p1+two.get(event,0))/(20+sum(two.values())))
        if first:return [*values,0.]
        total=values[1]+values[2]
        denominator=values[1]+scale*values[2]
        return [values[0],total*values[1]/denominator,total*scale*values[2]/denominator]

class Features:
    def __init__(self,law,params,local):
        self.law,self.params,self.local=law,params,local
        self.counts=Counter();self.totals=Counter();self.pool=[]
    def begin(self):
        self.a=self.b=self.law.start
        self.free,self.one,self.many=1.,0.,0.
        self.chars=[];self.pending=None
        self.single=Counter(c for c,_ in self.pool)
        self.following=Counter(c for j,(c,flag) in enumerate(self.pool) if flag and j+1<len(self.pool))
        self.pairs=Counter((self.pool[j-1][0],c) for j,(c,_) in enumerate(self.pool) if j and self.pool[j-1][1])
        self.links=Counter((self.pool[j-1][0],c) for j,(c,flag) in enumerate(self.pool)
            if j and self.pool[j-1][1] and flag and j+1<len(self.pool))
        self.triples=Counter((self.pool[j-2][0],self.pool[j-1][0],c) for j,(c,_) in enumerate(self.pool)
            if j>=2 and self.pool[j-2][1] and self.pool[j-1][1])
    def raw(self):
        if self.pending is not None:return self.pending[0]
        prior=self.law.row(self.a,self.b)
        values=[];ones=[];manys=[]
        t,r=self.params["onset"],self.params["persistence"]
        a=self.law.alphabet[self.a] if self.a<self.law.start else None
        b=self.law.alphabet[self.b] if self.b<self.law.start else None
        for c,char in enumerate(self.law.alphabet):
            q=(20*prior[c]+self.counts[self.a,self.b,c])/(20+self.totals[self.a,self.b])
            raw=q;one=many=0.
            if self.local and self.pool:
                old=self.one*self.pairs[b,char]/self.following[b] if self.one else 0.
                if self.many:old+=self.many*self.triples[a,b,char]/self.links[a,b]
                raw=self.free*((1-t)*q+t*self.single[char]/len(self.pool))+old
                one=self.free*t*r*self.following[char]/len(self.pool)
                many=old*r*self.links[b,char]/self.pairs[b,char] if self.pairs[b,char] else 0.
            values.append(raw);ones.append(one);manys.append(many)
        self.pending=(values,ones,manys)
        return values
    def letters(self):
        raw=self.raw()
        normal=fsum(p for p,c in zip(raw,self.law.alphabet) if c!=" ")
        return [p/normal if c!=" " else 0. for p,c in zip(raw,self.law.alphabet)]
    def observe(self,char):
        c=self.law.index[char];raw=self.raw()
        if self.local:
            self.one=self.pending[1][c]/raw[c];self.many=self.pending[2][c]/raw[c]
            self.free=1-self.one-self.many
        self.counts[self.a,self.b,c]+=1;self.totals[self.a,self.b]+=1
        self.a,self.b=self.b,c
        self.chars.append(char);self.pending=None
    def finish(self):
        text="".join(self.chars)
        self.pool=(self.pool+[(c,j+1<len(text)) for j,c in enumerate(text)])[-512:]
        return text

def score(texts,law,hazard,params,local):
    f=Features(law,params,local);words=Counter();heads=Counter()
    rate=run.model.UnnormalizedRate()
    integral=base_total=cache_total=0.
    records=[]
    for text in texts:
        f.begin();base_record=cache_record=0.
        parts=text.split(" ")
        for wi,word in enumerate(parts):
            sep=2 if wi+1==len(parts) else 1
            first=log2(f.letters()[law.index[word[0]]]);base=first
            f.observe(word[0])
            for char in word[1:]:
                base+=log2(hazard.row(wi==0,f.a,f.b)[0])
                base+=log2(f.letters()[law.index[char]])
                f.observe(char)
            h=hazard.row(wi==0,f.a,f.b)
            base+=log2(h[sep])
            copied=base if not heads[word[0]] else -np.inf if not words[word] else (
                first+log2(words[word]/heads[word[0]])+log2(h[sep]/(h[1]+h[2])))
            rate.add((copied-base)*log(2))
            current=rate.log_integral()
            base_record+=base;cache_record+=base+(current-integral)/log(2);integral=current
            if sep==1:f.observe(" ")
            words[word]+=1;heads[word[0]]+=1
        assert f.finish()==text
        records.append([base_record,cache_record])
        base_total+=base_record;cache_total+=cache_record
    return dict(full=[base_total,cache_total],records=records,integral=integral,
        row_digest=run.digest([[a,b,c,n] for (a,b,c),n in sorted(f.counts.items())]),
        word_digest=run.digest(sorted(words.items())))

def emit(f,hazard,weight,rng,scale):
    f.begin();memory=f.memory;heads=f.heads;wi=0
    def letter():
        c=rng.choices(range(f.law.start),cum_weights=tuple(accumulate(f.letters())),k=1)[0]
        char=f.law.alphabet[c];f.observe(char);return char
    while True:
        head=letter()
        cached=weight is not None and heads[head] and rng.random()<weight
        if cached:
            word=memory[head][rng.randrange(len(memory[head]))]
            for char in word[1:]:f.observe(char)
            h=hazard.row(wi==0,f.a,f.b,scale)
            sep=rng.choices((1,2),weights=h[1:],k=1)[0]
        else:
            chars=[head];sep=0
            while sep==0:
                sep=rng.choices((0,1,2),weights=hazard.row(wi==0,f.a,f.b,scale),k=1)[0]
                if sep==0:chars.append(letter())
                assert len(f.chars)<=65536
            word="".join(chars)
        memory[head].append(word);heads[head]+=1;wi+=1
        assert wi<=16384 and len(f.chars)<=65536
        if sep==2:return f.finish()
        f.observe(" ")

def replay(members,law,hazard,stock,params,seed,mi,draw):
    pages=defaultdict(list)
    for row in members:pages[row["page"]].append(row)
    output=[];allcounts=[];sufficient={}
    scale=Random(seed+90000000+draw).gammavariate(2,1)
    components=[]
    for pi,(p,rows) in enumerate(sorted(pages.items())):
        rng=Random(seed+1000000*mi+10000*pi+draw)
        direction=rng.randrange(2);weight=rng.random() if mi>=2 else None
        features=Features(law,params,mi in (1,3))
        features.memory=defaultdict(list);features.heads=Counter()
        texts=[None]*len(rows)
        for ri in list(range(len(rows)))[::(-1 if direction else 1)]:
            texts[ri]=emit(features,hazard,weight,rng,scale)
        output.append([p,[[r["locus"],t] for r,t in zip(rows,texts,strict=True)]])
        counts,suff=run.metrics.page_statistics(texts,stock,law.alphabet,True)
        allcounts.append(counts);sufficient[p]=suff
        components.append([p,direction,weight])
    return dict(sha256=run.digest(output),extent_scale=scale,components=components,
        counts=run.metrics.combine_counts(allcounts),page_sufficient=sufficient)

def verify(directory,owned):
    start=time.monotonic()
    result=run.base.readgz(directory+"/producer.json.gz")
    matching(result,run.base.readgz(directory+"/auditor_candidate.json.gz"))
    tables=run.base.readgz(directory+"/producer_model_tables.json.gz")
    matching(tables,run.base.readgz(directory+"/auditor_model_tables.json.gz"))
    receipts=[]
    for phase in ("producer","auditor"):
        receipt=run.base.load(directory+"/"+phase+"_complete.json")
        assert receipt["status"]==("COMPLETE" if phase=="producer" else "AUDIT_PASS")
        assert 0<receipt["seconds"]<1500 and receipt["peak_working_set_bytes"]<768*1024**2
        assert all(run.base.sha(p)==h for p,h in receipt["outputs"].items())
        journal=run.base.load(directory+"/"+phase+"_source_journal.json")
        assert receipt["sources_consumed"]==[journal["path"]]
        assert journal["role"]==("OWNED_INVENTED_STRESS" if owned else "DERIVED_E2205_ALL_TRAIN_FRAMES")
        receipts.append(receipt)
    assert receipts[0]["freeze_commit"]==receipts[1]["freeze_commit"]
    if owned:
        manifest=run.base.load(directory+"/invented_stress_manifest.json")
        assert manifest["original_sha256"]==run.OWNED_SHA and manifest["edits"]
        # Hashing the separately admitted invented base is allowed, with no native archive read.
        assert run.base.sha(manifest["original"])==run.OWNED_SHA
        split,folds=manifest["layout"]["split"],manifest["layout"]["folds"]
    else:
        split,folds=run.reference.markers.aligned.edit.coverage.setup.layout_metadata()
        assert run.SOURCE=={journal["path"]:journal["sha256"]}
    run.reference.projected(result,split,folds,owned)
    counts=dict(records=0,directional_page_families=0,generation_replays=0,component_checks=0,tables=0)
    summaries={}
    for vi,view in enumerate(run.VIEWS):
        data=result["views"][view];frames=data["frames"]
        laws={}
        for fold in range(5):
            fitting=[r for r in frames if r["fold"] not in (fold,(fold+1)%5)]
            texts=[r["text"] for r in fitting]
            law=Law(texts,run.reference.previous.ALPHABET)
            matching(law.export(),tables[view][str(fold)]["spelling"])
            stock={w for text in texts for w in text.split(" ")}
            assert sorted(stock)==tables[view][str(fold)]["stock"]
            hazard=Hazard(texts,law)
            production_hazard=run.model.BoundaryLaw(texts,law.alphabet,True)
            matching(production_hazard.export(),tables[view][str(fold)]["boundary"])
            for role in (False,True):
                for a in range(law.start+1):
                    for b in range(law.start+1):
                        matching(hazard.row(role,a,b),production_hazard.row(role,a,b).tolist())
            info=data["fits"][str(fold)]
            assert info["input_sha256"]==run.digest(texts) and info["stock_sha256"]==run.digest(sorted(stock))
            assert info["train"]==sorted({r["group"] for r in fitting})
            assert info["held"]==sorted({r["group"] for r in frames if r["fold"]==fold})
            params=info["parameters"]
            assert params==run.base.load(run.reference.GATE)["results"]["views"][view]["parameters"][str(fold)]["SPAN"]
            laws[fold]=law,hazard,stock,params
            counts["tables"]+=1
        groups=defaultdict(list)
        for row in frames:groups[row["group"]].append(row)
        for gi,(g,members) in enumerate(sorted(groups.items())):
            saved=data["ledger"][g];law,hazard,stock,params=laws[members[0]["fold"]]
            pages=defaultdict(list)
            for row in members:pages[row["page"]].append(row)
            pagefull=[]
            pagecounts=[];suff={}
            for p,rows in sorted(pages.items()):
                directional=[];aligned=[];integrals=[]
                for reverse in (False,True):
                    texts=[r["text"] for r in (rows[::-1] if reverse else rows)]
                    raw=score(texts,law,hazard,params,False)
                    local=score(texts,law,hazard,params,True)
                    directional.append([raw["full"][0],local["full"][0],raw["full"][1],local["full"][1]])
                    record_values=[[x[0],y[0],x[1],y[1]] for x,y in zip(raw["records"],local["records"],strict=True)]
                    aligned.append(record_values[::-1] if reverse else record_values)
                    integrals.append([raw["integral"],local["integral"]])
                    assert raw["row_digest"]==local["row_digest"]==saved["pages"][p]["row_counts_sha256"]
                    assert raw["word_digest"]==local["word_digest"]==saved["pages"][p]["word_counts_sha256"]
                    counts["directional_page_families"]+=2
                matching(directional,saved["pages"][p]["directional_full"])
                matching(aligned,saved["pages"][p]["record_scores"])
                matching(integrals,saved["pages"][p]["rate_log_integrals"])
                full=[]
                for j in range(4):
                    peak=max(row[j] for row in directional)
                    full.append(peak+log2(fsum(2**(row[j]-peak) for row in directional))-1)
                matching(full,saved["pages"][p]["full"]);pagefull.append(full)
                here,ss=run.metrics.page_statistics([r["text"] for r in rows],stock,law.alphabet,True)
                pagecounts.append(here);suff[p]=ss
            assert run.metrics.combine_counts(pagecounts)==saved["observed"]
            assert suff==saved["observed_sufficient"]
            odds=[];endings=[]
            for row in members:
                a=b=law.start;wi=0;text=row["text"]
                for j,char in enumerate(text):
                    a,b=b,law.index[char]
                    if char==" ":wi+=1;continue
                    if wi and (j+1==len(text) or text[j+1]==" "):
                        h=hazard.row(False,a,b)
                        odds.append(log(h[2]/h[1]));endings.append(j+1==len(text))
            integrated=run.model.extent_log_probability(np.array(odds),np.array(endings,dtype=bool),True)
            at_one=fsum(x for x,end in zip(odds,endings) if end)-fsum(np.logaddexp(0.,odds))
            correction=(integrated-at_one)/log(2)
            matching(dict(eligible=len(odds),endings=sum(endings),log_integral=integrated,
                log_at_one=at_one,correction_bits=correction),saved["common_ending"])
            matching([fsum(row[j] for row in pagefull)+correction for j in range(4)],saved["full"])
            seed=220600000000+100000000000*vi+100000000*gi
            assert saved["generation_seed"]==seed
            for mi,name in enumerate(run.MODELS):
                for draw,cohort in enumerate(saved["generation"][name]):
                    assert cohort["extent_scale"]==Random(seed+90000000+draw).gammavariate(2,1)
                    expected=[]
                    for pi,p in enumerate(sorted(pages)):
                        rng=Random(seed+1000000*mi+10000*pi+draw)
                        expected.append([p,rng.randrange(2),rng.random() if mi>=2 else None])
                        counts["component_checks"]+=1
                    assert cohort["components"]==expected and cohort["counts"][0]==len(members)
                    assert cohort["counts"][1]>=2*len(members) and cohort["counts"][6]==0
                    run.metrics.rates(cohort["counts"])
                    assert len(cohort["sha256"])==64
                matching(replay(members,law,hazard,stock,params,seed,mi,gi%19),
                    saved["generation"][name][gi%19])
                counts["generation_replays"]+=1
            counts["records"]+=len(members)
        # Independent page-centered correlation, with old qualified direct centering.
        ps=[]
        for p in sorted({r["page"] for r in frames}):
            rows=[r for r in frames if r["page"]==p]
            ps.append(dict(K=[len(r["text"].split(" "))+1 for r in rows],
                L=[len(r["text"].split(" ")[0]) for r in rows]))
        correlation=properties(ps,True)["r"]
        matching(correlation,run.metrics.correlation([s for r in data["ledger"].values()
            for s in r["observed_sufficient"].values()],True))
        matching(run.assess(data["ledger"],vi,True),data["assessment"])
        summaries[view]=data["assessment"]
    assert result["outcome"]==run.verdict(result["views"])
    encoded=len(run.encode(result));encoded_tables=len(run.encode(tables))
    assert encoded<8*1024**2 and encoded_tables<4*1024**2
    size=sum(p.stat().st_size for p in (ROOT/directory).rglob("*") if p.is_file())
    assert size<128*1024**2
    record=dict(status="PASS",outcome=result["outcome"],counts=counts,views=summaries,receipts=receipts,
        main_uncompressed_bytes=encoded,tables_uncompressed_bytes=encoded_tables,package_bytes=size,
        actual_source_reads=0,protected_source_reads=0,seconds=time.monotonic()-start)
    run.base.write(directory+"/independent_verification.json",record)
    print(json.dumps({k:v for k,v in record.items() if k not in ("views","receipts")}))

if __name__=="__main__":
    directory=sys.argv[1] if len(sys.argv)>1 else run.OUT
    verify(directory,"/owned/" in directory)
