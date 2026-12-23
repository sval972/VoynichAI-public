"""Predict the first pair from the attached predecessor or earlier page mix."""
from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import sha256
from itertools import product
from math import fsum, log2
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1916 as previous

base,page,encode = previous.base,previous.page,previous.encode
context,markers = previous.context,previous.markers
SOURCE,LINKS = previous.SOURCE,previous.LINKS
OUT = 'results/E1930'
REG = 'data/metadata/E1930_registration.json'
PROTOCOL = 'experiments/E1930_ATTACHED_LINE_ONSET_PROTOCOL.md'
CODE = 'tools/E1930.py'
MODELS = ('RESET','ATTACHED','POOLED','WRAP')
CONTRASTS = (('ATTACHED','RESET'),('ATTACHED','POOLED'),('POOLED','RESET'),('WRAP','RESET'))
K = previous.STRENGTH
MARGIN = .02


def ordinal(locus):
    return int(locus.rsplit('.',1)[1])


def donor_map(src,texts,pairs,audit):
    by_page=defaultdict(list)
    linked={b:a for a,b in pairs}
    for l,r in src.items():
        by_page[r['page']].append(l)
    output={}
    for _,members in sorted(by_page.items()):
        ordered=sorted(members,key=ordinal)
        assert len({ordinal(l) for l in members})==len(members)
        if audit:
            for l in ordered:
                if l in linked:
                    output[l]=[(a,texts[a][-2:]) for a in ordered if ordinal(a)<ordinal(l)]
        else:
            prefix=[]
            for l in ordered:
                if l in linked:
                    output[l]=list(prefix)
                prefix.append((l,texts[l][-2:]))
    assert output.keys()==linked.keys()
    for target,rows in output.items():
        attached=linked[target]
        assert rows and rows[-1][0]==attached
        assert all(src[a]['page']==src[target]['page'] and ordinal(a)<ordinal(target) for a,_ in rows)
    return output


class StartLaw:
    def __init__(self,fit,links,alphabet,audit):
        self.fit=fit
        self.audit=audit
        self.size=len(alphabet)
        self.n=len(links)
        self.start_count=fit.starts.total()
        self.starts=Counter(s for _,s in links)
        self.ends=Counter(p for p,_ in links)
        self.links=Counter(links)
        assert self.starts.total()==self.ends.total()==self.links.total()==self.n

    def reset(self,s):
        a,b=self.fit.starts[s]*self.size**2+1,(self.start_count+1)*self.size**2
        p=Fraction(a,b) if self.audit else a/b
        return (self.starts[s]+K*p)/(self.n+K)

    def attached(self,p,s,reset):
        return (self.links[p,s]+K*reset)/(self.ends[p]+K)

    def predict(self,p,s,donors):
        reset=self.reset(s)
        attached=self.attached(p,s,reset)
        if self.audit:
            counts=Counter(donors)
            pooled=sum(n*self.attached(e,s,reset) for e,n in counts.items())/len(donors)
        else:
            pooled=fsum(self.attached(e,s,reset) for e in donors)/len(donors)
        wrap=previous.base_probability(self.fit,p+s[0],self.size,self.audit)*(
             previous.base_probability(self.fit,p[1]+s,self.size,self.audit))
        return dict(zip(MODELS,(reset,attached,pooled,wrap),strict=True))


def comparison(ledger,seed,audit):
    results={}
    for i,(a,b) in enumerate(CONTRASTS):
        d={g:fsum(r['score'][a]-r['score'][b] for r in rows)/len(rows) for g,rows in ledger.items()}
        e=previous.context.partition.effects.effect(d,seed+i,audit)[0]
        vals=(e['mean'],*e['deletion'],*e['range'])
        results[a+'-'+b]=e | dict(positive=min(e['mean'],e['deletion'][0])>MARGIN and e['range'][0]>0.,
            negative=max(e['mean'],e['deletion'][1])<-MARGIN and e['range'][1]<0.,
            equivalent=max(map(abs,vals))<MARGIN)
    return results


def evaluate(raw,links,split,folds,audit,budget,checkpoint,owned):
    entries,policy=markers.edits.parse_records(raw,split,folds,audit,budget,owned)
    views,frames={},{}
    alphabet=previous.ALPHABET
    for view,src in entries.items():
        texts=previous.projection(src)
        assert all(len(t)>=3 and set(t)<=set(alphabet) for t in texts.values())
        pairs=context.link_rows(src,links[view],owned,view)
        pools=donor_map(src,texts,pairs,audit)
        mobile=[b for a,b in pairs if any(x!=texts[a][-2:] for _,x in pools[b])]
        groups={src[b]['group'] for b in mobile}
        held_counts=Counter(src[b]['fold'] for _,b in pairs)
        minimum_fit=len(pairs)-max(held_counts.values())
        support=dict(lines=len(src),links=len(pairs),groups=len({src[b]['group'] for _,b in pairs}),
            variable_links=len(mobile),variable_groups=len(groups),minimum_fit=minimum_fit,
            link_sha=sha256(encode(pairs)).hexdigest(),
            passes=len(mobile)>=100 and len(groups)>=25 and minimum_fit>=100)
        views[view]=dict(support=support)
        frames[view]=(texts,pairs,pools)
        checkpoint(dict(view=view,stage='EARLIER_DONOR_SUPPORT',**support))
    prefix='ATTACHED_LINE_ONSET_'
    if not all(v['support']['passes'] for v in views.values()):
        return dict(outcome=prefix+'UNASSESSABLE',views=views,source_policy_counts=policy)
    for i,(view,src) in enumerate(entries.items()):
        texts,pairs,pools=frames[view]
        by_group,fits=defaultdict(list),{}
        for fold in sorted({r['fold'] for r in src.values()}):
            budget()
            fit_lines=[l for l,r in src.items() if r['fold']!=fold]
            fit_groups={src[l]['group'] for l in fit_lines}
            fit=previous.counts([texts[l] for l in fit_lines],audit)
            native=[(texts[a][-2:],texts[b][:2]) for a,b in pairs if src[b]['group'] in fit_groups]
            law=StartLaw(fit,native,alphabet,audit)
            query=[(a,b) for a,b in pairs if src[b]['fold']==fold]
            assert law.n>=100 and len(native)+len(query)==len(pairs)
            for a,b in query:
                budget()
                g=src[b]['group']
                assert g not in fit_groups
                current=texts[b]
                candidates=pools[b]
                d=[z for _,z in candidates]
                probabilities=law.predict(texts[a][-2:],current[:2],d)
                scores={k:log2(p) for k,p in probabilities.items()}
                tail=fsum(log2(previous.base_probability(fit,current[j-2:j+1],len(alphabet),audit))
                          for j in range(2,len(current)))
                by_group[g].append(dict(pair=[a,b],donors=len(d),distinct=len(set(d)),
                    history_sha=sha256(encode(candidates)).hexdigest(),score=scores,common_tail=tail))
            info=dict(links=len(query),fit_groups=len(fit_groups),fit_links=len(native),
                      fit_events=fit.n,link_sha=sha256(encode(query)).hexdigest())
            fits[str(fold)]=info
            checkpoint(dict(view=view,stage='HELD_ONSETS',fold=fold,**info))
        views[view].update(ledger=by_group,fits=fits,comparison=comparison(by_group,1930000+100*i,audit))
    test=lambda a,k:all(x['comparison'][a][k] for x in views.values())
    if test('ATTACHED-RESET','positive') and test('ATTACHED-POOLED','positive'):
        status='ATTACHED_WINS'
    elif test('POOLED-RESET','positive') and test('ATTACHED-POOLED','equivalent'):
        status='POOLED_SUFFICES'
    else:
        status='OPEN'
    return dict(outcome=prefix+status,views=views,source_policy_counts=policy)


def qualify():
    words=['aabababa','abbaabbb','bbaaaabb']
    fit=previous.counts(words,True)
    links=[('ab','ba')]*9+[('aa','ab')]*8+[('ba','aa')]*9
    law=StartLaw(fit,links,'ab',True)
    approximate=StartLaw(previous.counts(words,False),links,'ab',False)
    p=[law.predict('ab',''.join(s),['ab','aa','ba','aa']) for s in product('ab',repeat=2)]
    q=[approximate.predict('ab',''.join(s),['ab','aa','ba','aa']) for s in product('ab',repeat=2)]
    assert all(sum(r[k] for r in p)==1 for k in MODELS)
    assert max(abs(x[k]-y[k]) for x,y in zip(p,q,strict=True) for k in MODELS)<1e-12
    assert p[2]['ATTACHED']>p[2]['POOLED']>0.
    assert law.predict('ab','ba',['ab'])['ATTACHED']==law.predict('ab','ba',['ab'])['POOLED']
    frame={l:dict(page=l.rsplit('.',1)[0]) for l in ('f1r.2','f1v.1','f1r.4','f1r.1','f1r.3')}
    t={l:s for l,s in zip(frame,('aaab','abbb','abbb','abaa','aaba'),strict=True)}
    expected={'f1r.3':[('f1r.1','aa'),('f1r.2','ab')]}
    assert donor_map(frame,t,[('f1r.2','f1r.3')],True)==expected
    assert donor_map(frame,t,[('f1r.2','f1r.3')],False)==expected


def fixture():
    alphabet=previous.ALPHABET
    codes={glyph:'123456789abcdefghijklmnopq'[i] for i,glyph in enumerate(alphabet)}
    for row,split,folds in context.adjacent_fixture():
        words=list(row['tokens'])
        role=ordinal(row['locus_id'])%3
        ending=alphabet[2]+alphabet[3+role]
        start=alphabet[6]+alphabet[7+(role-1)%3]
        words[0]=start+words[0][2:]
        words[-1]=words[-1][:-2]+ending
        units=[['A'+codes[c] for c in w] for w in words]
        spans=[[dict(start=i,end=i+1,code=c,rule_line=1) for i,c in enumerate(u)] for u in units]
        yield row | dict(tokens=words,units=units,spans=spans),split,folds

def run_once(sources,split,folds,out,audit,freeze,owned=False):
    phase = 'auditor' if audit else 'producer'
    start,peak,consumed = time.monotonic(),0,[]
    base.write(f'{out}/{phase}_started.json',dict(freeze=freeze,owned=owned,sources=sources))
    def budget():
        nonlocal peak
        peak = max(peak,page.working_set())
        elapsed = time.monotonic()-start
        if peak>=512*1024**2 or elapsed>=300:
            raise RuntimeError(f'cap exceeded at {elapsed:.3f} seconds and {peak} bytes')
    try:
        with (ROOT/out/f'{phase}_source_journal.jsonl').open('xb') as journal, (
             ROOT/out/f'{phase}_progress.jsonl').open('xb') as progress:
            names = ('E008_TRAIN_DERIVED',*LINKS)
            inputs = []
            for i,(name,(path,digest)) in enumerate(zip(names,sources.items(),strict=True)):
                budget()
                journal.write(encode(dict(path=path,sha256=digest,role=name)))
                journal.flush()
                consumed.append(path)
                inputs.append(markers.edits.read_archive(path,digest,True) if i==0 else context.metadata(path,digest))
            def checkpoint(row):
                progress.write(encode(row))
                progress.flush()
                assert progress.tell()<1024**2
            result = evaluate(inputs[0],dict(zip(LINKS,inputs[1:],strict=True)),split,folds,
                              audit,budget,checkpoint,owned)
        budget()
        assert len(encode(result))<=4*1024**2
        return page.finalize(result,audit,freeze,out,consumed,time.monotonic()-start,peak)
    except BaseException as error:
        base.write(f'{out}/{phase}_original_failure.json',dict(freeze=freeze,error_type=type(error).__name__,
            error=str(error),consumed=consumed,remaining_passes_retired=True,elapsed=time.monotonic()-start,
            peak_working_set_bytes=peak))
        raise


def owned():
    out = OUT+'/owned/'+str(time.time_ns())
    base.write(out+'/started.json',dict(source_payload_reads=0))
    try:
        qualify()
        native = out+'/invented.jsonl.gz'
        geometry = {view:{} for view in LINKS}
        with gzip.open(ROOT/native,'xb') as stream:
            for row,split,folds in fixture():
                stream.write(encode(row))
                if row['view'].endswith('|strict-v1'):
                    geometry[row['source']+'_EVA'][row['locus_id']] = row['folio_group']
        sources = {native:base.sha(native)}
        for view,lines in geometry.items():
            synthetic = []
            for loc,g in lines.items():
                p,n = loc.rsplit('.',1)
                next_id = p+'.'+str(int(n)+1)
                synthetic.append(dict(locus=loc,group=g,page=p,next_locus=next_id,eligible=next_id in lines))
            path = out+'/invented_'+view+'.json.gz'
            with gzip.open(ROOT/path,'xb') as stream:
                stream.write(encode(synthetic))
            sources[path] = base.sha(path)
        for audit in (False,True):
            receipt = run_once(sources,split,folds,out,audit,'0'*40,True)
        assert receipt['status']=='AUDIT_PASS'
        result = base.readgz(out+'/producer.json.gz')
        assert all(v['support']['passes'] for v in result['views'].values())
    except BaseException as error:
        base.write(out+'/original_owned_failure.json',dict(error_type=type(error).__name__,error=str(error),
                   source_payload_reads=0))
        raise
    base.write(out+'/qualification.json',dict(status='PASS',source_payload_reads=0,complete=receipt,
        checks=['exact pair normalization and fallback','ordered earlier donor pools','known attached contrast',
                'two full-size invented phases']))
    print(out+'/qualification.json')


def main():
    if sys.argv[1:]==['--owned']:
        owned()
        return
    audit = '--audit' in sys.argv
    freeze = sys.argv[sys.argv.index('--freeze-commit')+1]
    reg = base.load(REG)
    assert reg['source']==SOURCE and reg['source_order']==list(SOURCE)
    assert not (SOURCE.keys()&reg['bindings'].keys())
    assert all(base.sha(p)==h for p,h in reg['bindings'].items())
    assert base.load(reg['qualification'])['status']=='PASS'
    assert len(freeze)==40 and subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==freeze
    for path in (REG,PROTOCOL,CODE):
        assert sha256(subprocess.check_output(['git','show',f'{freeze}:{path}'],cwd=ROOT)).hexdigest()==base.sha(path)
    if '--preflight' in sys.argv:
        print('PREFLIGHT_PASS')
        return
    split,folds = markers.aligned.edit.coverage.setup.layout_metadata()
    print(json.dumps(run_once(SOURCE,split,folds,OUT,audit,freeze)))


if __name__=='__main__':
    main()
