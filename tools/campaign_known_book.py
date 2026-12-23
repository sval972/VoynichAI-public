"""Generate a known book, then independently project and measure each reading."""
import argparse
from collections import Counter,defaultdict
import gzip
import hashlib
import json
from statistics import mean
from time import perf_counter

from src.corpus.campaign_slots import project
from src.statistics.campaign_books import ROOT, generate, observation, seed_for
from src.statistics.campaign_order import order_features, unit_map
from src.statistics.campaign_panel import conditional_entropy, entropy, pmf, summarize
from src.statistics.campaign_prediction import predict, section_divergence


def save(path,value,compressed=False):
    data=(json.dumps(value,ensure_ascii=True,sort_keys=True,separators=(",",":"))+"\n").encode()
    temp=path.with_suffix(path.suffix+".partial")
    temp.write_bytes(gzip.compress(data,mtime=0) if compressed else data)
    temp.replace(path)


def load_book(path):
    data=json.loads(gzip.decompress(path.read_bytes()))
    return {(p,i):words for p,i,words in data}


def representations(rows,witness,vocab):
    mapping=unit_map(witness)
    sta,slots={},{}
    classifications=Counter()
    ambiguity=0
    for word,count in vocab.items():
        try:
            sta[word]=mapping.encode(word)[0]
        except ValueError:
            pass
        parsed=project(word)
        classifications[parsed["classification"] if parsed else "unmapped"]+=count
        if parsed:
            slots[word]=parsed["spelling"]
            if parsed["single_count"]+sum(parsed["separable_counts"].values())>1:
                ambiguity+=count
    result={"eva_tokens":vocab.total(),"slot_categories":classifications,"ambiguous_slot_tokens":ambiguity}
    for name,lookup in (("sta",sta),("slot",slots)):
        units,pairs,widths=Counter(),Counter(),Counter()
        positions=defaultdict(Counter)
        for w,signs in lookup.items():
            count=vocab[w]
            widths[len(signs)]+=count
            for i,sign in enumerate(signs):
                units[sign]+=count
                positions[min(i+1,6)][sign]+=count
            for a,b in zip(signs,signs[1:]):
                pairs[a,b]+=count
        first,last=[],[]
        for r in rows:
            if all(w in lookup for w in r["words"]):
                sizes=[len(lookup[w]) for w in r["words"]]
                interior=mean(sizes[1:-1])
                first.append(sizes[0]-interior)
                last.append(sizes[-1]-interior)
        result[name]=dict(tokens=widths.total(),complete_lines=len(first),unit_entropy=entropy(units),
                          conditional_entropy=conditional_entropy(pairs),lengths=pmf(widths),
                          positional_entropy={i:entropy(c) for i,c in positions.items()},
                          start_minus_interior=mean(first) if first else None,
                          end_minus_interior=mean(last) if last else None)
    return result


def measure(book,witness):
    rows,openings=observation(book,witness)
    start=perf_counter()
    core=summarize([(r["page"],r["words"]) for r in rows])
    middle=perf_counter()
    order,support,order_groups=order_features(rows,witness,by_group=True)
    predictive=perf_counter()
    pred,ps,groups=predict(rows,openings=openings)
    ended=perf_counter()
    vocab=Counter(w for r in rows for w in r["words"])
    views=representations(rows,witness,vocab)
    stats=core["statistics"]|order|pred
    if set(stats)!=set(range(1,28)):
        raise ValueError("Incomplete measurement dictionary")
    omissions=[]
    for block in range(4):
        retained={g for g in groups if seed_for("uncertainty",g)%4!=block}
        subset=[r for r in rows if r["group"] in retained]
        values=summarize([(r["page"],r["words"]) for r in subset])["statistics"]
        for k in pred:
            if k==18:
                values[k]=section_divergence(subset)[0]
            else:
                rates=[groups[g][k][0]/groups[g][k][1] for g in retained if groups[g][k][1]]
                values[k]=mean(rates) if rates else None
        for k in order:
            rates=[order_groups[g][k] for g in retained if g in order_groups and order_groups[g][k] is not None]
            values[k]=mean(rates) if rates else None
        omissions.append(values)
    return dict(statistics=stats,core_support=core["support"],order_support=support,
                predictive_support=ps,group_sums=groups,views=views,omissions=omissions,
                lines=len(rows),openings=len(openings),groups=len({r["group"] for r in rows}),
                seconds=dict(core=middle-start,order=predictive-middle,prediction=ended-predictive))


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("folder")
    parser.add_argument("--generate",choices=("naibbe","abbreviate","plain","delete","grille","coordinate","shuffled_code","timm"))
    parser.add_argument("--seed",type=int)
    parser.add_argument("--partition",choices=("reference","band","challenge"))
    parser.add_argument("--witness",choices=("ZL","IT"))
    args=parser.parse_args()
    folder=(ROOT/args.folder).resolve()
    if not folder.is_relative_to(ROOT):
        raise ValueError("Project-local folder required")
    file=folder/"known_book.json.gz"
    if args.generate:
        if file.exists() or args.partition is None or args.seed is None:
            raise ValueError("New book, partition and seed required")
        folder.mkdir(parents=True,exist_ok=True)
        start=perf_counter()
        book,provenance=generate(args.generate,args.seed,args.partition,folder/"timm")
        save(file,[[p,i,words] for (p,i),words in book.items()],True)
        save(folder/"generation.json",dict(family=args.generate,partition=args.partition,seed=args.seed,
             seconds=perf_counter()-start,provenance=provenance,sha256=hashlib.sha256(file.read_bytes()).hexdigest()))
    if args.witness:
        output=folder/(args.witness+".json")
        if output.exists():
            raise ValueError("Retain previous result")
        result=measure(load_book(file),args.witness)
        save(output,result)
        print(args.witness,result["lines"],result["openings"],result["seconds"],
              "missing",[k for k,v in result["statistics"].items() if v is None],flush=True)


if __name__=="__main__":
    main()
