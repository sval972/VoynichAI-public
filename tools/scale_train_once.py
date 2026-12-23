"""Anonymous block diagnostics for two exposed TRAIN sources. Exclusive output."""
from pathlib import Path
from hashlib import sha256
from itertools import islice
import json,sys,time

ROOT=Path(__file__).resolve().parents[1]
SOURCES={
    'Latin':('20261123_ittb',41136848,'219ab53807a4a02c97bc1851af2fd83ab514ddbfbc1274dfa75e6cc543cd4c7e'),
    'Gothic':('20261123_gothic_dictionary',3310717,'328b605afa4d7f962e5840eb820723ce661b24ded68dfee482d590defe850639')
}
SIZES=(149,315,502,1154)
COUNT=11540


def tokens(L,raw):
    for _,rows in L.sentences(raw):
        keep,_=L.eligible(rows)
        spans=set()
        for _,f in rows:
            if '-' in f[0]:
                lo,hi=map(int,f[0].split('-'))
                spans.update(range(lo,hi+1))
        check=[(int(f[0]),f[1]) for _,f in rows if f[0].isdecimal() and int(f[0]) not in spans
               and f[1].isalpha() and '_' not in f[2:4]]
        assert [(z[0],z[1]) for z in keep]==check and len(set(i for i,_ in check))==len(check)
        for _,word in check[1:]:
            yield word


def summary(rows):
    assert len(rows)==10
    out={}
    for arm in ('literal','pair','cycle'):
        v=[r[arm] for r in rows]
        a={e:sum(z['classification']==e for z in v) for e in ('literal','compound','unresolved')}
        assert sum(a.values())==10 and a['compound']==sum(bool(z['hits']) for z in v)
        a.update(full=sum(z['rank']==z['n'] for z in v),
                 peel=sum(z['peel_literal'] for z in v),
                 either=sum(z['peel_literal'] or z['classification']=='literal' for z in v),
                 hapax_only=sum(z['only_hapax'] for z in v),
                 type_only=sum(z['only_type_singletons'] for z in v),
                 cuts=[sum(z['rank']>k for z in v) for k in (20,22,24)],
                 possible=[sum(z['n']>k for z in v) for k in (20,22,24)])
        out[arm]=a
    out['informative']=min(out['literal']['literal'],out['pair']['compound'],out['cycle']['compound'])>=8
    return out


def checks():
    p=ROOT/'src/statistics/lemma_control.py'
    assert sha256(p.read_bytes()).hexdigest()=='80fe591c693637efc486b4ecc2153b39e2aeeeafcc8bab5fdb294cadea1e6d76'
    sys.path.insert(0,str(ROOT/'src/statistics'))
    sys.path.insert(0,str(ROOT/'tools'))
    import lemma_control as L, invented_scale_diagnostic as M
    assert Path(L.__file__).resolve()==p
    assert Path(M.__file__).resolve()==ROOT/'tools/invented_scale_diagnostic.py'
    return L,M


def practice():
    L,M=checks()
    raw=('1\t!\t!\tPUNCT\t_\t_\t_\t_\t_\t_\n2\tFirst\tx\tNOUN\t_\t_\t_\t_\t_\t_\n'
         '3-4\tspan\t_\t_\t_\t_\t_\t_\t_\t_\n3\ta\tx\tNOUN\t_\t_\t_\t_\t_\t_\n'
         '4\tb\tx\tNOUN\t_\t_\t_\t_\t_\t_\n5\tCase\tx\tVERB\t_\t_\t_\t_\t_\t_\n'
         '5.1\tc\tx\tNOUN\t_\t_\t_\t_\t_\t_\n6\tb\t_\tNOUN\t_\t_\t_\t_\t_\t_\n\n').encode()
    assert list(tokens(L,raw*2))==['Case','Case']
    v=summary([M.trio(['a','b','c'])]*10)
    assert v['literal']['literal']==10 and v['pair']['compound']==10 and v['cycle']['unresolved']==10
    assert not v['informative']
    print('invented boundary checks passed')


def run():
    start=time.process_time()
    def budget():
        if time.process_time()-start>=50:
            raise TimeoutError
    out=ROOT/'reports'/'SCALE_TRAIN_COUNTS.json'
    with out.open('xb') as f:
        phase='checks'
        try:
            L,M=checks()
            result={}
            for lang,(folder,length,pin) in SOURCES.items():
                phase=lang+' load'
                src=ROOT/'results'/'preparation'/folder/'train2'/'body.bin'
                assert src.resolve()==src
                raw=src.read_bytes()
                assert len(raw)==length and sha256(raw).hexdigest()==pin
                words=list(islice(tokens(L,raw),COUNT))
                del raw
                assert len(words)==COUNT
                budget()
                batches={n:[] for n in SIZES}
                for i in range(10):
                    for n in SIZES:
                        phase=f'{lang} {i+1} {n}'
                        block=words[1154*i:1154*i+n]
                        assert len(block)==n and max(map(len,block))<=64 and 2<=len(set(''.join(block)))<=80
                        r=M.trio(block)
                        assert r['literal']['types']==len(set(block))
                        batches[n].append(r)
                        budget()
                result[lang]={n:dict(blocks=v,summary=summary(v)) for n,v in batches.items()}
                del words
                print(lang,'ten complete blocks checked',flush=True)
            result['cpu']=time.process_time()-start
            body=json.dumps(result,sort_keys=True,separators=(',',':')).encode()+b'\n'
            assert len(body)<2**20
            budget()
            assert f.write(body)==len(body)
        except BaseException:
            print('HOLD',phase)
            raise SystemExit(1) from None
    print('complete',result['cpu'])


if __name__=='__main__':
    if not __debug__ or not sys.flags.isolated or not sys.dont_write_bytecode:
        raise SystemExit(1)
    if sys.argv[1:]==['invented']:
        practice()
    elif sys.argv[1:]==['aggregate']:
        run()
    else:
        raise SystemExit(1)
