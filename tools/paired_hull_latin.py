"""Exposed ordered practice. No raw files or predictions persist."""
from pathlib import Path
import sys
import subprocess
import json
from collections import Counter
sys.path.insert(0,str(Path(__file__).resolve().parent))
import exposed_latin_hull as data
from exposed_latin_hull import need,encode,pack,sha
import free_hull_limits as guard

OUT=data.ROOT/'results/preparation/phase1/ordered_hull_latin'
SIZES=(12,48,149,315,502,1154)


def swap(training):
    types=list(dict.fromkeys(training))
    for i,a in enumerate(types):
        for b in types[i+1:]:
            if len(a)==len(b):
                return [{a:b,b:a}.get(w,w) for w in training]
    raise ValueError('no pair')


def offers(books,sizes):
    a,b=data.planted()
    questions=[[encode(a,w) for w in data.words_for_queries(t)] for t in books[1:]]
    return [[[encode(a,w) for w in books[0][:n]],[encode(b,w) for w in rhs],questions]
            for n in sizes for rhs in (books[0][:n],swap(books[0][:n]))]


def grade(books,calls,sizes):
    _,b=data.planted()
    result=[]
    for (n,changed),(ok,answers) in zip(((n,z) for n in sizes for z in [False,True]),calls,strict=True):
        need(type(ok) is bool and (changed or ok))
        known=set(books[0][:n])
        row=dict(n=n,negative=changed,accepted=ok,train_types=len(known))
        for name,words,outputs in zip(data.BOOKS[1:],books[1:],answers,strict=True):
            queries=data.words_for_queries(words)
            need(len(outputs)==len(queries) and all(len(v)==2 for v in outputs))
            repeated=[i for i,w in enumerate(queries) if w in known]
            unique=[i for i,w in enumerate(queries) if w not in known]
            truth=[encode(b,queries[i]) for i in unique]
            scores=[data.score([outputs[i][j] for i in unique],truth) for j in range(2)]
            need(all(v[1] is None or v[1]==v[0] for v in outputs))
            need(ok or all(v==[None,None] for v in outputs))
            if not changed:
                need(all(t[1]==0 for t in scores))
            row[name]=dict(repeated_types=len(repeated),repeated_positions=sum(w in known for w in words[:1154]),
                    novel_types=len(unique),hull=scores[0],whole=scores[1],
                    added=scores[0][0]-scores[1][0],silent_mispair=bool(changed and ok and not scores[0][1]))
        result.append(row)
    return result


def fixture():
    import paired_hull_reader as reader
    from free_hull_verify import uniquely_decodable
    a,b=data.planted()
    for d in (a,b):
        need(uniquely_decodable(set(d.values())))
    need(not any(x!=y and x.startswith(y) for x in a.values() for y in a.values()))
    need(any(x!=y and x.startswith(y) for x in b.values() for y in b.values()))
    need(reader.predict([['aa','aaa'],['bb','bbb'],[['a','aaaa','z']]])==
         [True,[[['b',None],['bbbb','bbbb'],[None,None]]]])
    need(reader.learn(('a','b','ab'),('x','y','yx')) is None)
    need(reader.learn(('a','b','ab'),('y','x','yx')) is not None)
    need(reader.predict([['aa'],['xx'],[['a']]])==[True,[[[None,None]]]])
    need(swap(['a','bb','bb','cc','c'])==['c','bb','bb','cc','a'])
    tokens=[dict(eligible=True,kind='word',surface=w,detail={'qq':'"}'}) for w in ['jukh','w','y','h','?','b']]
    need(data.prefix([pack(dict(tokens=tokens))[:-2]+b',bad'],4)==['ivc','vv','i','b'])
    tests=[['aa','aaa','b','a'],['a','ac','aa','b'],['aaaa','a','a']]
    outcomes=grade(tests,[reader.predict(r) for r in offers(tests,[4])],[4])
    need(not outcomes[1]['accepted'] and outcomes[0]['LEV']['hull']==[1,0,0])


def main():
    need(sys.flags.isolated and sys.dont_write_bytecode and __debug__)
    stop=guard.start()
    if sys.argv[1:]==['fixture']:
        fixture()
        print('fixture pass')
    elif sys.argv[1:]==['reader']:
        from paired_hull_reader import predict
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
        rows=grade(books,predictions,SIZES)
        need(seal==sha(pack(predictions)) and len(rows)==12)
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
