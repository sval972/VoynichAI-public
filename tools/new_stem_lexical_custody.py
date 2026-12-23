"""Independent historical lexeme custody. Never fits or calls the learner."""
import json,gzip,random,secrets,hmac
from collections import Counter,defaultdict
from tools.new_stem_lexical import *
from tools.abbr_direction_custody import immutable

BPATH=Path("tmp/new_stem_lexical_blind")
CPATH=Path("tmp/new_stem_expansion_custody/lexical")
OUT=Path("results/feasibility/new_stem_expansion")
QUERY={
 "Fontenay":[("FRAD021_15_H_249",(1509,5),(1450,5),"filius","filii",["filiam","filiis","filium"])],
 "BnF24432":[("PasSaladin",(3542,3),(3472,2),"vous","vo",["veil","veul","vont"])]}
# Individually checked contexts are the admissible fitting vocabulary. The
# whitelist deliberately omits pronoun, alius, and the entire filius/filia family,
# the tested prepositions, and all French vos/votre/vouloir/aller forms.
FIT={"Fontenay":{"homo","frater","aqua","anima","ecclesia","mater","pars","noster","habeo","perpetuus","dominus"},
     "BnF24432":{"grand","moult","plus","honneur","renom","homme","monde","temps","parler","terre","femme",
                 "grain","douleur","pain","donner","dire","devoir","vilain","vertu","aimier"}}
# Source-side context inspection before any inference. These context pairs
# retain recognizably the same formula after weaker spelling normalization.
# Remove both members; no replacement draw.
BAD_IDS={("Fontenay",(3611,3)),("Fontenay",(3554,2)),
         ("Fontenay",(495,3)),("Fontenay",(540,11)),
         ("BnF24432",(1994,2)),("BnF24432",(2394,2)),
         ("BnF24432",(2085,3)),("BnF24432",(2496,3))}

def choose(coll):
    import unicodedata as ud
    pool=readerows(coll)
    def formula(row):
        tokens=row[4].split()
        assert len(tokens)==5
        def conservative(s):
            s=s.casefold().replace("ſ","s").replace("δ","d").replace("ꝛ","r").replace("v","u").replace("j","i")
            return "".join(c for c in ud.normalize("NFD",s) if not ud.category(c).startswith("M"))
        return tuple(conservative(s) for s in tokens[:2]+tokens[3:])
    repetitions=Counter(formula(r) for r in pool)
    rr=[r for r in pool if repetitions[formula(r)]==1]
    ref=lexicon(coll)
    def names(word):
        return {x for x,pos in ref.get(word,[])}
    held={q[0] for q in QUERY[coll]}
    fitg={g for g,*_ in rr if g not in held and int(digest(("crosswalk-fit-v1|"+g).encode()),16)%3==0}
    attg={g for g,*_ in rr}-held-fitg
    marks=defaultdict(list)
    observed=defaultdict(list)
    for row in rr:
        g,ij,a,b,ctx=row
        if g in fitg and len(names(b))==1 and names(b)<=FIT[coll]:
            marks[next(iter(names(b)))].append(row)
        if g in attg and a==b and len(names(b))==1 and (coll,ij) not in BAD_IDS:
            observed[b].append(row)
    fitrows=[]
    for lemma,valid in sorted(marks.items()):
        byhash=sorted(valid,key=lambda x:digest(("fit-custody-v1|"+str(x[:2])).encode()))
        fitrows.extend((lemma,r) for r in byhash[:6] if (coll,r[1]) not in BAD_IDS)
    answers=[]
    att_pool={}
    rows={r[1]:r for r in rr}
    for group,qi,ui,b,u,wrong in QUERY[coll]:
        q,y=rows[qi],rows[ui]
        assert q[0]==y[0]==group and q[3]==b and y[2]==y[3]==u
        aq,au,bb=map(lambda z:units(z,"exact"),(q[2],u,b))
        width=len(bb)-len(aq)+1
        pos=[i for i in range(len(aq)) if aq[:i]+bb[i:i+width]+aq[i+1:]==bb]
        assert len(pos)==1 and len(aq)==len(au)
        i=pos[0];assert aq[:i]==au[:i] and aq[i+1:]==au[i+1:]
        for s in [b]+wrong:
            sw=units(s,"exact")
            assert observed[s] and len(sw)==len(bb) and aq[:i]==sw[:i] and aq[i+1:]==sw[i+width:]
            att_pool[s]=observed[s]
        answers.append((q,y,i,width,wrong))
    return fitrows,att_pool,answers,dict(held=sorted(held),fit=sorted(fitg),attestation=sorted(attg))

def inspect():
    for c in QUERY:
        f,p,q,d=choose(c)
        print(c,'fit',len(f), 'attest',dict((w,len(v)) for w,v in p.items()))
        for l,r in f:
            print(l,r[1],ascii(r[4]))
        for w,rs in p.items():
            rr=sorted(rs,key=lambda x:digest(("attest-custody-v1|"+str(x[:2])).encode()))[0]
            print('attest',w,rr[1],ascii(rr[4]))


def build():
    import hashlib
    CPATH.mkdir(parents=True,exist_ok=True)
    seed=CPATH/"seed.bin"
    if not seed.exists():
        immutable(seed,secrets.token_bytes(32))
    secret=seed.read_bytes()
    def tag(*xs):
        return hmac.new(secret,dump(xs),"sha256").hexdigest()
    keys={}
    info={}
    packets={}
    for c in QUERY:
        fitrows,att,triads,split=choose(c)
        lex=lexicon(c)
        lemma=lambda w:sorted({a for a,pos in lex.get(w,[])})
        fit=Counter(row[2] for sense,row in fitrows)
        assert all(lemma(row[3])==[sense] for sense,row in fitrows)
        info[c]=dict(groups=split,fit_families=sorted({sense for sense,r in fitrows}), fit=fitrows,
                     fit_tokens=len(fitrows),fit_types=len(fit),attestation=att,
                     checked_external_senses={w:sorted(lex[w]) for w in att},
                     excluded_near_formula=[ij for col,ij in sorted(BAD_IDS) if col==c])
        for q,un,i,width,alternatives in triads:
            assert q[3] not in alternatives and len(set(alternatives))==3
            # Disjoint entire lexical families from fitting. In Latin combine
            # filia/filius; in French combine the vous/votre possessive family.
            named=set(lemma(q[3])+lemma(un[3]))
            named.update(l for w in alternatives for l in lemma(w))
            assert not named.intersection(FIT[c]) and not set(att).intersection(fit)
            for kind,query in (("present",q),("absent",q),("unchanged",un)):
                bid=tag("block",c,kind)[:24]
                qid=tag("query",c,kind)[:24]
                rnd=random.Random(int(tag("anonymous",bid),16))
                options=[q[3]]+rnd.sample(alternatives,2) if kind=="present" else alternatives[:]
                if kind=="unchanged":
                    options=rnd.sample([q[3]]+alternatives,3)
                assert len(set(options))==3 and (query[3] in options)==(kind=="present")
                alphabet=sorted({x for s in [*fit,query[2],*options] for x in units(s,"exact")})
                encoded=dict(zip(alphabet,rnd.sample(range(1,65536),len(alphabet))))
                def anon(s):return [encoded[t] for t in units(s,"exact")]
                offers=[dict(w=anon(w),n=len(att[w])) for w in options]
                rnd.shuffle(offers)
                fitpacket=[dict(w=anon(w),n=n) for w,n in fit.items()]
                rnd.shuffle(fitpacket)
                packets[bid]=dump(dict(id=bid,fit=fitpacket,queries=[dict(id=qid,word=anon(query[2]),offer=offers)]))
                keys[qid]=dict(block=bid,collection=c,kind=kind,occurrence=query,substitution=[i,width],
                               expanded=query[3],external_lemma=lemma(query[3]),all_options=options,
                               correct_option=next((j for j,o in enumerate(offers) if o["w"]==anon(q[3])),None)
                               if kind=="present" else None)
    kr=dump(dict(offers=keys,source_checks=info))
    immutable(CPATH/"key.json",kr)
    manifest=dict(key_sha256=digest(kr),builder_sha256=digest(Path(__file__).read_bytes()),
                  lexical_reader_sha256=digest(Path("tools/new_stem_lexical.py").read_bytes()),
                  payload_sha256={k:digest(v) for k,v in sorted(packets.items())})
    immutable(OUT/"lexical_preflight.json",dump(manifest))
    for key,raw in sorted(packets.items()):
        immutable(BPATH/(key+".json"),raw)

if __name__=="__main__":
    build()
