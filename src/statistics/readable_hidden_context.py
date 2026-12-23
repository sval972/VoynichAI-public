"""Matched lexical and part-of-speech observations on a common held-name task."""
from collections import Counter, defaultdict
from hashlib import sha256
from math import fsum, log
import numpy as np
from src.statistics import hidden_word_context as hidden
from src.statistics.annotated_substitution_surplus import corpus_blocks

TAGS=tuple("ADJ ADP ADV AUX CCONJ DET INTJ NOUN NUM PART PRON PROPN PUNCT SCONJ SYM VERB X".split())
INDEX={t:i for i,t in enumerate(TAGS)}
COUNTS={"Latin":(22775,334407),"Gothic":(3387,34983)}


def project(raw,name):
    total=0
    rows=[]
    dispositions=Counter()
    for block in corpus_blocks(raw):
        for sid,tail,drops,had_first in block:
            total+=len(tail)+int(had_first)
            dispositions.update(drops)
            rows.append((sid,[(w,tag) for w,lemma,tag,attrs,end in tail]))
    assert len({sid for sid,r in rows})==len(rows)
    if name in COUNTS:
        assert (len(rows),total)==COUNTS[name]
    assert len(rows)>=2400
    books={}
    kept=[]
    for group in range(48):
        start=group*len(rows)//48
        nxt=(group+1)*len(rows)//48
        assert start+50<=nxt
        for side,offset in (("r",0),("v",25)):
            selected=rows[start+offset:start+offset+25]
            ids=[sid for sid,r in selected]
            books[str(group),side]=[r for sid,r in selected]
            kept.append([group,side,start+offset,sha256("\n".join(ids).encode()).hexdigest(),sum(len(r) for _,r in selected)])
    return books,dict(sentences=len(rows),eligible_before_first_removal=total,dispositions=dict(dispositions),selection=kept)


class TaggedFit:
    def __init__(self,books,forms,held):
        self.literal=hidden.Fit(forms,held)
        counts=defaultdict(Counter)
        self.sides=[defaultdict(Counter),defaultdict(Counter)]
        for (g,side),rows in books.items():
            if g==held:
                continue
            for row in rows:
                for w,t in row:
                    counts[w][INDEX[t]]+=1
                for (w,t),(z,u) in zip(row,row[1:]):
                    self.sides[1][w][z,INDEX[u]]+=1
                    self.sides[0][z][w,INDEX[t]]+=1
        self.base={}
        self.base_total=np.zeros(len(TAGS))
        for w,c in counts.items():
            n=c.total()
            assert self.literal.words[w]==n
            weights=np.array([c[i]+1/len(TAGS) for i in range(len(TAGS))])
            self.base[w]=weights*n/((n+1)*self.literal.total)
            self.base_total+=self.base[w]
        assert abs(self.base_total.sum()-1)<1e-10

    def laws(self,w,blocked,audit):
        prior=self.base_total.copy()
        for z in sorted(blocked):
            prior-=self.base[z]
        cs=[]
        for table in self.sides:
            counts=np.zeros(len(TAGS))
            for (z,t),n in table[w].items():
                if z not in blocked:
                    counts[t]+=n
            cs.append(counts)
        fit=self.literal
        bag=(cs[0]+cs[1]+8*prior)/(fit.bcount[w]+8)
        result={}
        for side in (0,1):
            directed=(cs[side]+8*bag)/(fit.scount[side][w]+8)
            if audit:
                excluded=[fit.probability(w,z,side) for z in sorted(blocked)]
                for m,q in enumerate((bag,directed)):
                    assert abs(q.sum()-(1-fsum(x[m] for x in excluded)))<1e-9
            result[side]=(bag/bag.sum(),directed/directed.sum())
        return result


def face(rows,model,audit):
    fit=model.literal
    roles=defaultdict(lambda:[0,0,0,0])
    contexts=defaultdict(list)
    labels=defaultdict(set)
    for row in rows:
        for i,(w,pos) in enumerate(row):
            roles[w][0 if len(row)==1 else 1 if i==0 else 3 if i==len(row)-1 else 2]+=1
            labels[w].add(pos)
            if i:contexts[w].append((0,*row[i-1]))
            if i+1<len(row):contexts[w].append((1,*row[i+1]))
    cells=defaultdict(list)
    for w,r in roles.items():
        if fit.leaves[w]>=2:
            cells[len(w),w[0],w[-1],*r].append(w)
    eligible=[]
    for cell,words in sorted(cells.items()):
        words.sort(key=lambda w:sha256(("E2274/pair/"+w).encode()).digest())
        for a,b in zip(words[::2],words[1::2]):
            blocked=fit.excluded(a)|fit.excluded(b)
            tracks=[[t for t in contexts[w] if t[1] in fit.words and t[1] not in blocked] for w in (a,b)]
            if not all(tracks):continue
            literal=hidden.question(fit,a,b,[[(s,z) for s,z,t in track] for track in tracks],blocked,audit)
            assert literal and literal["exposures"]==list(map(len,tracks))
            pa,pb=[model.laws(w,blocked,audit) for w in (a,b)]
            odds=[]
            for m in (0,1):
                values=[(1 if i==0 else -1)*(log(pa[s][m][INDEX[t]])-log(pb[s][m][INDEX[t]]))
                        for i,track in enumerate(tracks) for s,z,t in track]
                odds.append(fsum(values))
            tag=dict(bits=[round(1+hidden.bitprob(x),10) for x in odds],
                     credit=[1 if x>1e-10 else 0 if x< -1e-10 else .5 for x in odds])
            cat="mixed"
            if len(labels[a])==len(labels[b])==1:
                cat="same" if labels[a]==labels[b] else "different"
            eligible.append(dict(literal=literal,tag=tag,target_pos=cat,
                pair_hash=sha256(("E2274/"+a+"/"+b).encode()).hexdigest()))
    if audit:
        standard=hidden.face([[w for w,t in row] for row in rows],fit,False)
        assert [(r["pair_hash"],r["literal"]["bits"]) for r in eligible]==[(r["pair_hash"],r["bits"]) for r in standard["eligible"]]
    return eligible


def compare(groups):
    def evaluate(channel,subset):
        projected={}
        for g,recs in groups.items():
            out=[]
            for r in recs:
                if subset!="all" and subset!=r["target_pos"]:continue
                if channel in ("literal","tag"):
                    out.append(r[channel])
                else:
                    out.append({k:[r["literal"][k][1],r["tag"][k][1]] for k in ("bits","credit")})
            projected[g]=[dict(eligible=out)]
        return hidden.evaluate(projected,2275001)
    return {s:{m:evaluate(m,s) for m in (("literal","tag","paired") if s=="all" else ("paired",))}
            for s in ("all","same","different","mixed")}
