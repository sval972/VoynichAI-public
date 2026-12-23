"""Off-fold forecasts of a following initial from insertion/deletion relatives."""
from collections import Counter,defaultdict
from fractions import Fraction
from math import fsum,log2
from string import ascii_lowercase as LETTERS

LAWS=("BASE","RELATIVE","MATCHED")


def role(i):
    return "first" if i==0 else "interior"  # The last token never has a successor.


def delete_forms(word):
    return {word[:i]+word[i+1:] for i in range(len(word))}


class Fit:
    def __init__(self,records,audit=False):
        self.audit=audit
        self.vocab=set()
        self.global_heads=Counter()
        self.base=defaultdict(Counter)
        self.cells=defaultdict(lambda:defaultdict(Counter))
        self.indices=defaultdict(lambda:defaultdict(list))
        self.by_form=defaultdict(set)
        self.extending=defaultdict(set)
        self.for_audit=defaultdict(list)
        frequencies=Counter((r["page"],w) for r in records for w in r["text"].split())
        self.vocab.update(w for page,w in frequencies)
        self.cache={}
        for w in self.vocab:
            for short in delete_forms(w):
                self.extending[short].add(w)
        occurrence=0
        for r in records:
            words=r["text"].split()
            for i,(w,nxt) in enumerate(zip(words,words[1:])):
                pos=role(i)
                head=nxt[0]
                j=len(nxt)
                self.global_heads[head]+=1
                self.base[pos,len(w),w[-1],j][head]+=1
                key=(r["page"],len(w),w[0],w[-1],pos,j,frequencies[r["page"],w])
                self.cells[key][w][head]+=1
                self.indices[key][w].append(occurrence+i)
                self.by_form[pos,j,w].add(key)
                if audit:self.for_audit[pos,j].append((w,key,head))
            occurrence+=len(words)

    def donors(self,q,pos,width):
        if self.audit:
            short=delete_forms(q)
            buckets=defaultdict(lambda:(Counter(),Counter()))
            for w,key,h in self.for_audit[pos,width]:
                if abs(len(w)-len(q))!=1:continue
                related=w in short or len(w)>len(q) and q in delete_forms(w)
                buckets[key][0 if related else 1][h]+=1
            return {k:value for k,value in buckets.items() if value[0]}
        candidates=self.extending.get(q,set()) | (delete_forms(q)&self.vocab)
        keys={k for w in candidates for k in self.by_form.get((pos,width,w),())}
        buckets={}
        for k in keys:
            yes,no=Counter(),Counter()
            for w,counts in self.cells[k].items():
                (yes if w in candidates else no).update(counts)
            buckets[k]=(yes,no)
        return buckets

    def forecast(self,q,pos,width):
        index=(q,pos,width)
        if index in self.cache:return self.cache[index]
        base=self.base.get((pos,len(q),q[-1],width),{})
        global_n=self.global_heads.total()
        prior=[(base.get(h,0)+26*(self.global_heads[h]+.5)/(global_n+13))/(sum(base.values())+26) for h in LETTERS]
        selected=[]
        discarded=0
        for key,(yes,no) in sorted(self.donors(q,pos,width).items()):
            if not no:
                discarded+=yes.total()
                continue
            selected_ids=[]
            control_ids=[]
            for word,indices in self.indices[key].items():
                small,large=sorted((q,word),key=len)
                destination=selected_ids if small in delete_forms(large) else control_ids
                destination.extend(indices)
            assert len(selected_ids)==yes.total() and len(control_ids)==no.total()
            selected.append(dict(cell=list(key),related=dict(sorted(yes.items())),control=dict(sorted(no.items())),
                                 related_indices=sorted(selected_ids),control_indices=sorted(control_ids)))
        vectors=probabilities(prior,selected,self.audit)
        answer=dict(prior=prior,selected=selected,unmatched_related_occurrences=discarded,
                    vectors=vectors,responsive=bool(selected and max(abs(a-b) for a,b in zip(vectors[1],vectors[2]))>1e-12))
        self.cache[index]=answer
        return answer


def probabilities(prior,cells,audit=False):
    yes=Counter()
    weighted=Counter()
    for cell in cells:
        related=cell["related"]
        control=cell["control"]
        m=sum(related.values());n=sum(control.values())
        assert m and n
        yes.update(related)
        for h,n_h in control.items():
            weighted[h]+=Fraction(m*n_h,n) if audit else m*n_h/n
    mass=sum(yes.values())
    assert abs(float(sum(weighted.values()))-mass)<1e-8
    vectors=[prior,*[[(26*p+float(distribution[h]))/(26+mass) for h,p in zip(LETTERS,prior)]
                     for distribution in (yes,weighted)]]
    assert all(len(v)==26 and min(v)>0 and abs(fsum(v)-1.)<1e-12 for v in vectors)
    return vectors


def evaluate(records,audit=False):
    output=[]
    for fold in sorted({r["fold"] for r in records}):
        training=[r for r in records if r["fold"]!=fold]
        query=[r for r in records if r["fold"]==fold]
        assert not {r["group"] for r in training}&{r["group"] for r in query}
        fit=Fit(training,audit)
        cache={}
        items=[]
        for r in query:
            words=r["text"].split()
            for i,w in enumerate(words):
                item=dict(group=r["group"],page=r["page"],locus=r["locus"],record_start=r["start"],retained_index=i,word=w)
                if i==len(words)-1:item["status"]="NO_SUCCESSOR"
                elif w in fit.vocab:item["status"]="FAMILIAR"
                else:
                    nxt=words[i+1]
                    pos=role(i)
                    key=f"{w}/{pos}/{len(nxt)}"
                    if key not in cache:cache[key]=fit.forecast(w,pos,len(nxt))
                    item.update(status="SUPPORTED" if cache[key]["selected"] else "NO_MATCHED_DONORS",
                                forecast=key,target=nxt[0])
                items.append(item)
        output.append(dict(fold=fold,forecasts=cache,items=items))
    return output


def assess(folds,audit=False):
    from tools.E2211 import estimate
    groups=defaultdict(list);responsive=set();forms=set();different=0
    statuses=Counter()
    for fold in folds:
        for item in fold["items"]:
            statuses[item["status"]]+=1
            if item["status"]!="SUPPORTED":continue
            p=fold["forecasts"][item["forecast"]]
            h=LETTERS.index(item["target"])
            groups[item["group"]].append([log2(v[h]) for v in p["vectors"]])
            forms.add(item["word"])
            if p["responsive"]:responsive.add(item["group"]);different+=1
    support=dict(targets=sum(map(len,groups.values())),groups=len(groups),forms=len(forms),
                 differing=different,differing_groups=len(responsive))
    ok=support["targets"]>=200 and len(groups)>=20 and len(forms)>=50 and different>=100 and len(responsive)>=15
    if not ok:return dict(status="INSUFFICIENT_SUPPORT",support=support,dispositions=dict(statuses))
    tests={}
    for name,a,b in (("RELATIVE_MATCHED",1,2),("RELATIVE_BASE",1,0),("MATCHED_BASE",2,0)):
        means={g:fsum(row[a]-row[b] for row in rows)/len(rows) for g,rows in groups.items()}
        tests[name]=estimate(means,2245101,.01,audit)
    return dict(status=tests["RELATIVE_MATCHED"]["status"],support=support,tests=tests,dispositions=dict(statuses))
