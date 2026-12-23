"""Compare whole-interior forecasts from one edit, two edits and a splice."""
from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import sha256
from itertools import combinations, product
from math import comb, fsum, log2
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1620 as previous, E1665 as owned_source

model,base,edits,encode = previous.model,previous.base,previous.edits,previous.encode
OUT = 'results/E1670'
REG = 'data/metadata/E1670_registration.json'
PROTOCOL = 'experiments/E1670_HIDDEN_INTERMEDIATE_PREDICTION_PROTOCOL.md'
CODE = 'tools/E1670.py'
SOURCE = previous.SOURCE
LAWS = ('BASE','EDIT1','EDIT2','SPLICE')
ACTIVE = LAWS[1:]
COHORTS = ('ALL','NOVEL')


def distance_index(words):
    one,two = Counter(),Counter()
    for word in words:
        for i in range(1,len(word)-1):
            one[i,word[:i]+word[i+1:]] += 1
            for j in range(i+1,len(word)-1):
                two[i,j,word[:i]+word[i+1:j]+word[j+1:]] += 1
    return one,two


def distances(word,words,index,audit):
    if audit:
        counts = [0,0,0]
        for donor in words:
            misses = 0
            for a,b in zip(word,donor,strict=True):
                if a!=b:
                    misses += 1
                    if misses>2:
                        break
            if misses<=2:
                counts[misses] += 1
        return tuple(counts)
    one,two = index
    same = int(word in words)
    m = len(word)-2
    middle = range(1,len(word)-1)
    d1 = sum(one[i,word[:i]+word[i+1:]] for i in middle)-m*same
    d2 = (sum(two[i,j,word[:i]+word[i+1:j]+word[j+1:]] for i,j in combinations(middle,2))
          -comb(m,2)*same-(m-1)*d1)
    assert 0<=d1 and 0<=d2 and same+d1+d2<=len(words)
    return same,d1,d2


def edit_probabilities(m,alphabet_size,donors,counts):
    d0,d1,d2 = counts
    moves = m*(alphabet_size-1)
    return Fraction(d1,donors*moves),Fraction(d0*moves+d1*(alphabet_size-2)+2*d2,donors*moves**2)


class Stock:
    def __init__(self,words,audit):
        self.words = frozenset(words)
        self.audit = audit
        self.distances = None if audit else distance_index(self.words)
        left,right = defaultdict(set),defaultdict(set)
        for word in self.words:
            for cut in range(2,len(word)-1):
                left[cut,word[:cut]].add(word)
                right[cut,word[cut:]].add(word)
        self.prefix,self.suffix = left,right
        self.cache = {}

    def probabilities(self,word):
        if word in self.cache:
            return self.cache[word]
        words = self.words
        counts = distances(word,words,self.distances,self.audit)
        first,second = edit_probabilities(len(word)-2,len(model.ALPHABET),len(words),counts)
        cut_list = range(2,len(word)-1)
        good = 0
        for i in cut_list:
            a,b = self.prefix.get((i,word[:i]),set()),self.suffix.get((i,word[i:]),set())
            same = len(a&b) if self.audit else counts[0]
            good += len(a)*len(b)-same
        splice = Fraction(good,len(words)*(len(words)-1)*len(cut_list))
        result = dict(EDIT1=first,EDIT2=second,SPLICE=splice),counts
        assert all(0<=x<=1 for x in result[0].values())
        self.cache[word] = result
        return result


def prepare(rows,audit,budget):
    folds,known,stock,stocks,all_types = {},{},{},{},[]
    for fold in sorted({r['fold'] for r in rows}):
        budget()
        other = [r for r in rows if r['fold']!=fold]
        folds[fold] = model.fit(other)
        known[fold] = {r['word'] for r in other}
        bins = defaultdict(set)
        for w in known[fold]:
            bins[model.shape(w)].add(w)
        stock[fold] = bins
        for shape,words in sorted(bins.items()):
            if len(words)>=2:
                budget()
                key = (fold,*shape)
                stocks[key] = Stock(words,audit)
                all_types.append([list(key),sorted(edits.word_hash(w) for w in words)])
    queries,disposition = [],[]
    for row in rows:
        w,fold = row['word'],row['fold']
        key = (fold,*model.shape(w))
        novel = w not in known[fold]
        count = len(stock[fold].get(key[1:],()))
        identity = ({k:row[k] for k in ('group','page','fold','locus','position','role')} |
                    dict(word_sha256=edits.word_hash(w),shape=list(key[1:]),novel=novel,donors=count))
        if count>=2:
            queries.append((w,identity,key))
        else:
            disposition.append(identity)
    return queries,disposition,folds,stocks,all_types


def compact(scored):
    rows,indices,values = [],{},[]
    fields = ('locus','position','group','page','fold','role','word_sha256','shape','novel','donors')
    for r in scored:
        key = r['fold'],r['role'],r['word_sha256']
        value = [r['base'],[r['active'][k] for k in ACTIVE],list(r['distances']),[r['bits'][k] for k in LAWS]]
        i = indices.get(key)
        if i is None:
            i = len(values)
            values.append(value)
            indices[key] = i
        else:
            assert value==values[i]
        rows.append([*(r[k] for k in fields),i])
    return dict(rows=rows,fields=[*fields,'score_index'],scores=values,
                score_fields=['base','active','distances','bits'],active_order=ACTIVE,law_order=LAWS)


def summarize(scored,audit,index):
    results = {}
    boot = base.reference_bootstrap if audit else base.bootstrap
    for j,label in enumerate(COHORTS):
        groups = defaultdict(list)
        hits,beyond = Counter(),Counter()
        for row in scored:
            if label=='NOVEL' and not row['novel']:
                continue
            groups[row['group']].append(row['bits'])
            hits.update(k for k,v in row['active'].items() if v!='0')
            if row['novel'] and not row['distances'][1]:
                beyond['words'] += 1
                beyond.update(k for k,v in row['active'].items() if v!='0')
        metrics = {}
        for left,right in combinations(LAWS,2):
            per_group = [dict(group=g,glyphs=len(rows),gain_bits=fsum(x[left]-x[right] for x in rows))
                         for g,rows in sorted(groups.items())]
            metrics[f'{left}-{right}'] = boot(per_group,1670000+2*index+j)
        results[label] = dict(active_hits=dict(hits),beyond_one_edit=dict(beyond),contrasts=metrics)
    return results


def evaluate(raw,split,folds,audit,budget,checkpoint,owned=False,limits=((120,20),(50,12))):
    entries,policy = edits.parse_records(raw,split,folds,audit,budget,owned)
    views,prepared = {},{}
    for name in edits.VIEWS:
        rows,ledger,coverage = previous.project(entries[name],budget)
        queries,rejected,tables,stocks,roster = prepare(rows,audit,budget)
        support = {}
        for label in COHORTS:
            accepted = [r for _,r,_ in queries if label=='ALL' or r['novel']]
            support[label] = dict(words=len(accepted),groups=len({r['group'] for r in accepted}))
        checkpoint(dict(view=name,support=support,excluded=coverage))
        views[name] = dict(support=support,rejected=rejected,coverage=coverage,identities=ledger,stock=roster)
        prepared[name] = queries,tables,stocks
    for view in views.values():
        for i,label in enumerate(COHORTS):
            a,b = limits[i]
            s = view['support'][label]
            if s['words']<a or s['groups']<b:
                return dict(outcome='UNASSESSABLE_HIDDEN_INTERMEDIATE_SUPPORT',views=views,source_policy_counts=policy)
    for i,name in enumerate(edits.VIEWS):
        queries,tables,stocks = prepared[name]
        scored = []
        for word,r,key in queries:
            budget()
            p = model.baseline(r['role'],word,tables[r['fold']],audit)
            active,counts = stocks[key].probabilities(word)
            full = {k:(1-model.ACTIVE)*p+model.ACTIVE*v for k,v in active.items()} | dict(BASE=p)
            assert all(0<v<=1 for v in full.values())
            bits = {k:log2(v.numerator)-log2(v.denominator) for k,v in full.items()}
            scored.append(r | dict(base=str(p),active={k:str(v) for k,v in active.items()},distances=counts,bits=bits))
        views[name].update(scored=compact(scored),cohorts=summarize(scored,audit,i))
    def wins(law,rival):
        direct = LAWS.index(law)<LAWS.index(rival)
        key = f'{law}-{rival}' if direct else f'{rival}-{law}'
        sign = 1 if direct else -1
        return all(sign*c['contrasts'][key]['summary']['mean']>.02 and
                   sign*c['contrasts'][key]['summary']['low' if direct else 'high']>1e-10
                   for view in views.values() for c in view['cohorts'].values())
    winners = [law for law in LAWS if all(wins(law,r) for r in LAWS if r!=law)]
    assert len(winners)<=1
    return dict(outcome=(winners[0]+'_WINS') if winners else 'UNRESOLVED_HIDDEN_INTERMEDIATE',
                views=views,source_policy_counts=policy)


def run_once(path,digest,split,folds,out,audit,freeze,owned=False):
    phase = 'auditor' if audit else 'producer'
    start = time.monotonic()
    peak,consumed = 0,[]
    base.write(f'{out}/{phase}_started.json',dict(freeze=freeze,owned=owned))
    def budget():
        nonlocal peak
        peak = max(peak,previous.prior.prior.prior.working_set())
        assert peak<512*1024**2 and time.monotonic()-start<180
    try:
        with (ROOT/out/f'{phase}_progress.jsonl').open('xb') as progress:
            def checkpoint(row):
                progress.write(encode(row))
                progress.flush()
                assert progress.tell()<4*1024**2
            base.write(f'{out}/{phase}_source_journal.json',dict(path=path,sha256=digest))
            consumed.append(path)
            result = evaluate(edits.read_archive(path,digest,True),split,folds,audit,budget,checkpoint,owned)
        budget()
        return previous.prior.prior.prior.finalize(result,audit,freeze,out,consumed,time.monotonic()-start,peak)
    except BaseException as error:
        base.write(f'{out}/{phase}_original_failure.json',dict(error_type=type(error).__name__,error=str(error),
                   consumed=consumed,remaining_passes_retired=True))
        raise


def qualify():
    alphabet = 'abc'
    def neighbors(word):
        return [word[:j]+c+word[j+1:] for j in range(len(word)) for c in alphabet if c!=word[j]]
    for length in range(1,5):
        donor = 'a'*length
        one = Counter(neighbors(donor))
        two = Counter(w for mid in one for w in neighbors(mid))
        counts = [Counter(),Counter()]
        for letters in product(alphabet,repeat=length):
            word = ''.join(letters)
            distance = sum(c!='a' for c in word)
            d = tuple(int(distance==i) for i in range(3))
            first,second = edit_probabilities(length,len(alphabet),1,d)
            assert first==Fraction(one[word],sum(one.values()))
            assert second==Fraction(two[word],sum(two.values()))
            counts[0][word] = first
            counts[1][word] = second
        assert all(sum(x.values())==1 for x in counts)
    words = {'aabbd','aaacd','abbcd'}
    p,q = Stock(words,False),Stock(words,True)
    splices = {a[:i]+b[i:] for a,b in product(words,repeat=2) if a!=b for i in range(2,4)}
    assert sum(p.probabilities(w)[0]['SPLICE'] for w in splices)==1
    assert all(p.probabilities(w)==q.probabilities(w) for w in words|splices)


def fixture():
    codes = '123456789abcdefghijklmnopq'
    counts = Counter()
    for row,split,folds in owned_source.full_fixture():
        source = row['source']
        i = counts[source]
        counts[source] += 1
        additional = i<(226 if source=='ZL' else 1651)
        n = 8 + int(additional)
        if source=='IT' and i<76:
            n += 1
        shapes = (5,6,7,8,9,10,11,12)
        length = shapes[i%len(shapes)]
        fold = row['fold']
        chosen = [*row['tokens'],row['tokens'][0],row['tokens'][1]][:n]
        words = ['a'+w[1:1+min(3,length-3)]+'abcdy'[fold]+
                 'b'*(length-3-min(3,length-3))+'d' for w in chosen]
        units = [['A'+codes[model.ALPHABET.index(c)] for c in word] for word in words]
        spans = [[dict(start=j,end=j+1,code=u,rule_line=1) for j,u in enumerate(s)] for s in units]
        yield row | dict(tokens=words,units=units,spans=spans),split,folds


def owned():
    out = OUT+'/owned/'+str(time.time_ns())
    base.write(out+'/started.json',dict(native_payload_reads=0))
    qualify()
    path = out+'/invented.jsonl.gz'
    with gzip.open(ROOT/path,'xb') as handle:
        for row,split,folds in fixture():
            handle.write(encode(row))
    digest = base.sha(path)
    for audit in (False,True):
        receipt = run_once(path,digest,split,folds,out,audit,'0'*40,True)
    assert receipt['status']=='AUDIT_PASS'
    r = base.readgz(out+'/producer.json.gz')
    assert all(x['support']['NOVEL']['words']>=50 and len(x['scored']['rows'])==x['support']['ALL']['words'] for x in r['views'].values())
    assert sum(sum(v['words'] for v in q['identities']) for q in r['views'].values())>=17676
    base.write(out+'/qualification.json',dict(status='PASS',native_payload_reads=0,complete=receipt,
        checks=['exhaustive two-edit paths','exact edit and splice indices','entire fold withheld','novel cohort',
                'full-size gzip input and output','complete audit retention']))
    print(out+'/qualification.json')


def main():
    if sys.argv[1:]==['--owned']:
        owned()
        return
    audit = '--audit' in sys.argv
    phase = 'auditor' if audit else 'producer'
    freeze = sys.argv[sys.argv.index('--freeze-commit')+1]
    reg = base.load(REG)
    assert reg['source']==SOURCE and all(base.sha(p)==h for p,h in reg['bindings'].items())
    assert base.load(reg['qualification'])['status']=='PASS'
    assert len(freeze)==40 and subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==freeze
    for path in (REG,PROTOCOL,CODE):
        assert sha256(subprocess.check_output(['git','show',f'{freeze}:{path}'],cwd=ROOT)).hexdigest()==base.sha(path)
    split,folds = base.load(owned_source.SPLIT),base.load(owned_source.FOLDS)['folds']
    print(json.dumps(run_once(*next(iter(SOURCE.items())),split,folds,OUT,audit,freeze)))


if __name__=='__main__':
    main()
