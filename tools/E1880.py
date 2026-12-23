"""Test complete fragment orientation in two stored sign representations."""
from collections import Counter, defaultdict
from hashlib import sha256
from math import log2
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1874 as orientation

base,page,edits,aligned,encode = orientation.base,orientation.page,orientation.edits,orientation.aligned,orientation.encode
fused,spelling = orientation.fused,orientation.spelling
SOURCE = orientation.SOURCE
OUT = 'results/E1880'
REG = 'data/metadata/E1880_registration.json'
PROTOCOL = 'experiments/E1880_ORIENTATION_ACROSS_UNIT_MAPS_PROTOCOL.md'
CODE = 'tools/E1880.py'
MODES = ('EVA','STA1')


def mappings(lines):
    canonical = {}
    inverse = defaultdict(set)
    width_changes = 0
    for z in lines.values():
        for w,u in zip(z['tokens'],z['units'],strict=True):
            key = tuple(u)
            assert canonical.setdefault(w,key)==key
            inverse[key].add(w)
            width_changes += len(w)!=len(key)
    collisions = [len(z) for z in inverse.values() if len(z)>1]
    return canonical,dict(literal_types=len(canonical),unit_types=len(inverse),
                          shared_unit_types=len(collisions),literal_types_in_collisions=sum(collisions),
                          width_changed_words=width_changes)


def evaluate_view(rows,lines,canonical,mode,audit,budget,checkpoint,view,seed):
    def word(w):
        return w if mode=='EVA' else canonical[w]
    pairs = [r|dict(word=word(r['word'])) for r in rows]
    identity = sha256(encode([(r['locus'],r['i'],r['role'],r['fold'],r['novel']) for r in pairs])).hexdigest()
    groups,query = defaultdict(list),[]
    laws,weights,stocks,training = {},{},{},{}
    supported,disagreement = Counter(),Counter()
    for held in sorted({r['fold'] for r in pairs}):
        budget()
        train = [r for r in pairs if r['fold']!=held]
        test = [r for r in pairs if r['fold']==held]
        assert not ({r['group'] for r in train}&{r['group'] for r in test})
        tuned = orientation.tune(train,audit,budget)
        weights[held] = [z['weight'] for z in tuned]
        law = laws[held] = orientation.OrientationLaw(train,audit)
        sh = law.shared
        vocab = {word(w) for z in lines.values() if z['fold']!=held for w in z['tokens']}
        stocks[held] = {sh.convert(w) for w in vocab if all(s in sh.alphabet for s in w)}
        for i,r in enumerate(test):
            if i%250==0:
                budget()
            w = r['word']
            b,*parts = law.probabilities(w)
            scores = [log2(b),*(log2(fused.mix(b,p,t)) for p,t in zip(parts,weights[held],strict=True))]
            final = r['role']==2
            role = 'FINAL' if final else 'BODY'
            groups[r['group']].append((final,r['novel'],scores))
            supported[role] += r['novel'] and law.edge_supported(len(w))
            disagreement[role] += r['novel']!=(w not in vocab)
            if final:
                query.append((r['group'],held,sh.convert(w)))
        training[str(held)] = dict(fit=len(train),query=len(test),tuning=tuned)
        checkpoint(dict(view=view,fold=held,query=len(test),weights=weights[held]))
    forecast = orientation.score(groups,seed,audit)
    generation = orientation.generate(query,laws,weights,stocks,budget,checkpoint,seed+40,view)
    decisions = {}
    for role in ('FINAL','BODY'):
        q,a = forecast['NOVEL_'+role],forecast[role]
        support = q['groups']>=25 and q['words']>=200 and supported[role]>=100
        passes = support and all(q['contrasts']['NORMAL_'+x]['passes'] for x in ('BASE','SWAP','POOL')) and all(
            a['contrasts']['NORMAL_'+x]['mean']>=-.025 for x in ('SWAP','POOL'))
        decisions[role] = dict(support=support,passes=passes,novel_supported=supported[role])
    return dict(forecast=forecast,generation=generation,training=training,decisions=decisions,
                literal_novelty_disagreement=dict(disagreement),identity=identity)


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    data,policy = edits.parse_records(raw,split,folds,audit,budget,owned)
    views = {}
    for wi,(witness,lines) in enumerate(data.items()):
        rows = spelling.project(lines,audit,budget)
        mapping,receipt = mappings(lines)
        local = []
        for mi,mode in enumerate(MODES):
            v = witness.split('_')[0]+'_'+mode
            result = evaluate_view(rows,lines,mapping,mode,audit,budget,checkpoint,v,1880000+100*(2*wi+mi))
            views[v] = result|dict(mapping=receipt)
            local.append(result)
        assert local[0]['identity']==local[1]['identity']
        for p in orientation.PANELS:
            assert local[0]['forecast'][p]['words']==local[1]['forecast'][p]['words']
    status = 'NORMAL' if all(v['decisions']['BODY']['passes'] for v in views.values()) else (
        'UNASSESSABLE' if not all(v['decisions']['BODY']['support'] for v in views.values()) else 'OPEN')
    joint = [m for m in orientation.LAWS if all(all(x['passes'] for x in z['generation']['summary'][m].values())
                                                for z in views.values())]
    return dict(outcome='UNIT_ORIENTATION_'+status,decision=dict(status=status,joint_generation=joint),
                views=views,source_policy_counts=policy)


def qualify():
    orientation.qualify()
    lines = {'x':dict(tokens=('ai','abc','o'),units=[['B1'],['A1','A2','A3'],['A4']]),
             'y':dict(tokens=('ai','o'),units=[['B1'],['A4']])}
    mapping,report = mappings(lines)
    assert mapping['ai']==('B1',) and report['width_changed_words']==2 and report['shared_unit_types']==0
    for audit in (False,True):
        model = orientation.OrientationLaw(
            [dict(word=w,role=0,locus=j,i=i) for j,z in enumerate([
                [('B1',),('A3',),('B1','A3')],[('A3',),('B1',),('A3','B1')]]) for i,w in enumerate(z)],audit)
        assert model.parts.lengths[1]==4 and model.parts.lengths[2]==2
        assert model.probabilities(('B1','A3'))[0]>0


def fixture():
    alphabet = aligned.edit.ALPHABET
    codes = '123456789abcdefghijklmnopq'
    merges = {'ai':'B1','ch':'B2','ii':'B3'}
    for row,split,folds in orientation.fixture():
        units,spans = [],[]
        for w in row['tokens']:
            mapped,track = [],[]
            j = 0
            while j<len(w):
                pair = w[j:j+2]
                take = 2 if pair in merges else 1
                code = merges[pair] if take==2 else 'A'+codes[alphabet.index(w[j])]
                mapped.append(code)
                track.append(dict(start=j,end=j+take,code=code,rule_line=1))
                j += take
            units.append(mapped)
            spans.append(track)
        yield row|dict(units=units,spans=spans),split,folds


def run_once(path,digest,split,folds,out,audit,freeze,owned=False):
    phase = 'auditor' if audit else 'producer'
    start,peak,consumed = time.monotonic(),0,[]
    base.write(f'{out}/{phase}_started.json',dict(freeze=freeze,owned=owned))
    def budget():
        nonlocal peak
        peak = max(peak,page.working_set())
        assert peak<512*1024**2 and time.monotonic()-start<300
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
        assert len(encode(result)) <= 16*1024**2
        return page.finalize(result,audit,freeze,out,consumed,time.monotonic()-start,peak)
    except BaseException as error:
        base.write(f'{out}/{phase}_original_failure.json',dict(freeze=freeze,error_type=type(error).__name__,error=str(error),
                   consumed=consumed,remaining_passes_retired=True))
        raise


def owned():
    out = OUT+'/owned/'+str(time.time_ns())
    base.write(out+'/started.json',dict(native_payload_reads=0))
    try:
        qualify()
        path = out+'/invented.jsonl.gz'
        with gzip.open(ROOT/path,'xb') as f:
            for r,split,folds in fixture():
                f.write(encode(r))
        for audit in (False,True):
            receipt = run_once(path,base.sha(path),split,folds,out,audit,'0'*40,True)
        assert receipt['status']=='AUDIT_PASS'
        r = base.readgz(out+'/producer.json.gz')
        assert len(r['views'])==4 and all(p['mapping']['width_changed_words'] for p in r['views'].values())
        for name,p in r['views'].items():
            assert p['forecast']['FINAL']['words']>=(682 if name.startswith('ZL') else 1575)
            assert len(p['generation']['simulations']['NORMAL'])==spelling.REPLICATES
    except BaseException as error:
        base.write(out+'/original_owned_failure.json',dict(error_type=type(error).__name__,error=str(error),native_payload_reads=0))
        raise
    base.write(out+'/qualification.json',dict(status='PASS',native_payload_reads=0,complete=receipt,
        checks=['paired identities and nontrivial unit grouping','separate normalized fragment laws and support','nested folds and same held novelty labels','both full-size invented phases']))
    print(out+'/qualification.json')


def main():
    if sys.argv[1:]==['--owned']:
        owned()
        return
    audit = '--audit' in sys.argv
    freeze = sys.argv[sys.argv.index('--freeze-commit')+1]
    reg = base.load(REG)
    assert reg['source']==SOURCE and not (SOURCE.keys()&reg['bindings'].keys())
    assert all(base.sha(p)==h for p,h in reg['bindings'].items())
    assert base.load(reg['qualification'])['status']=='PASS'
    assert len(freeze)==40 and subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==freeze
    for p in (REG,PROTOCOL,CODE):
        assert sha256(subprocess.check_output(['git','show',f'{freeze}:{p}'],cwd=ROOT)).hexdigest()==base.sha(p)
    if '--preflight' in sys.argv:
        print('PREFLIGHT_PASS')
        return
    split,folds = aligned.edit.coverage.setup.layout_metadata()
    print(json.dumps(run_once(*next(iter(SOURCE.items())),split,folds,OUT,audit,freeze)))


if __name__=='__main__':
    main()
