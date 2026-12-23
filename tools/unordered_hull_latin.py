"""Exposed calibration, unordered sets. Keep no predictions beyond their commitment."""
from pathlib import Path
import sys
import subprocess
import json
sys.path.insert(0,str(Path(__file__).resolve().parent))
import exposed_latin_hull as data
from exposed_latin_hull import need,encode,pack,sha
import free_hull_limits as guard

OUT=data.ROOT/'results/preparation/phase1/unordered_hull_latin'
SIZES=(149,315,502,1154)


def offers(books,sizes):
    a,b=data.planted()
    questions=[[encode(a,w) for w in data.words_for_queries(t)] for t in books[1:]]
    def unlabeled(d,ws):
        # Independent ciphertext-only presentation. Reader converts each back to a set.
        unique=frozenset(encode(d,w) for w in ws)
        return sorted(unique,key=lambda w:sha(pack(w)))
    tasks=[]
    for n in sizes:
        distinct=set(books[0][:n])
        drop=books[0][0]
        replacement=next(w for w in books[0][n:] if w not in distinct)
        wrong=(distinct-{drop})|{replacement}
        need(len(wrong)==len(distinct))
        for right in (distinct,wrong):
            tasks.append([unlabeled(a,distinct),unlabeled(b,right),questions])
    return tasks


def grade(books,calls,sizes,paired):
    _,b=data.planted()
    result=[]
    for (n,changed),(info,answers) in zip(((n,z) for n in sizes for z in [False,True]),calls,strict=True):
        ok=info['state']=='verified'
        need(changed or ok or info['state']=='unresolved')
        known=set(books[0][:n])
        row=dict(n=n,negative=changed,meta=info,train_types=len(known))
        for name,words,outputs in zip(data.BOOKS[1:],books[1:],answers,strict=True):
            queries=data.words_for_queries(words)
            need(len(outputs)==len(queries) and all(len(v)==2 for v in outputs))
            novel=[i for i,w in enumerate(queries) if w not in known]
            truth=[encode(b,queries[i]) for i in novel]
            scores=[data.score([outputs[i][j] for i in novel],truth) for j in range(2)]
            need(all(v[1] is None or v[1]==v[0] for v in outputs))
            need(ok or all(v==[None,None] for v in outputs))
            prior=paired[n][name]
            need(len(novel)==prior['novel_types'])
            if not changed:
                need(all(t[1]==0 for t in scores) and scores[0][0]<=prior['hull'][0])
            row[name]=dict(repeated_types=len(queries)-len(novel),novel_types=len(novel),
                        refined=scores[0],shape=scores[1],extra=scores[0][0]-scores[1][0],
                        paired_correct=prior['hull'][0])
        result.append(row)
    return result


def prior():
    b=(OUT.parent/'ordered_hull_latin/summary.json').read_bytes()
    need(sha(b)=='1794b4ff37139db5150349b678440cd8235d04f6f6f52c81746c86e73dd31d76')
    return {row['n']:row for row in json.loads(b)['rows'] if not row['negative']}


def main():
    need(sys.flags.isolated and sys.dont_write_bytecode and __debug__)
    stop=guard.start()
    if sys.argv[1:]==['fixture']:
        import unordered_hull_reader as reader
        tests=[['a','ab','b','b','bb'],['b','abb','abb'],['aa','aba']]
        jobs=offers(tests,[4])
        need(all(len(x)==len(y)==3 for x,y,q in jobs))
        calls=[reader.predict(r) for r in jobs]
        dummy={4:{'EXO':dict(novel_types=1,hull=[1]),'LEV':dict(novel_types=2,hull=[2])}}
        outcomes=grade(tests,calls,[4],dummy)
        need(outcomes[0]['LEV']['refined']==[2,0,0] and outcomes[1]['meta']['state']!='verified')
        print('fixture pass')
    elif sys.argv[1:]==['reader']:
        from unordered_hull_reader import predict
        tasks=json.loads(sys.stdin.buffer.read())
        sys.stdout.buffer.write(pack([[predict(t) for t in tasks],guard.check()]))
    else:
        need(sys.argv[1:]==['practice'] and Path.cwd()==data.ROOT and OUT.resolve()==OUT)
        OUT.mkdir(exist_ok=False)
        (OUT/'started').open('xb').close()
        books=data.project()
        pending=pack(offers(books,SIZES))
        need(len(pending)<8*2**20)
        r=subprocess.run([sys.executable,'-I','-B',__file__,'reader'],input=pending,capture_output=True,timeout=70)
        need(r.returncode==0 and not r.stderr and len(r.stdout)<8*2**20)
        predictions,cost=json.loads(r.stdout)
        seal=sha(pack(predictions))
        data.commit(OUT/'calls.json',dict(offers=sha(pending),calls=seal,count=len(predictions),reader=cost))
        rows=grade(books,predictions,SIZES,prior())
        need(seal==sha(pack(predictions)) and len(rows)==8)
        digest=data.commit(OUT/'summary.json',dict(rows=rows,calls=seal,parent=guard.check()))
        print('complete',digest,guard.check(),cost)
    stop.set()


if __name__=='__main__':
    try:
        main()
    except BaseException:
        if sys.argv[1:]==['fixture']:
            raise
        sys.exit('Stop and preserve. No retry.')
