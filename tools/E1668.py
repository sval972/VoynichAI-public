"""Measure a marked historical intervention on fixed-target edit connectivity."""
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import combinations
from math import comb
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from src.statistics import edit_seed_components as graph
from tools import E1658 as historical

base,encode = historical.base,historical.encode
OUT = 'results/E1668'
REG = 'data/metadata/E1668_registration.json'
PROTOCOL = 'experiments/E1668_HISTORICAL_GLOBAL_EDIT_PROTOCOL.md'
CODE = 'tools/E1668.py'
SOURCE = historical.SOURCE
FORMS = historical.FORMS
EXPECTED = dict(accepted=59158,excluded=4068,marked_changed=21275,unchanged=37883)


def project(raw,audit,budget,owned):
    targets,pages,seen = set(),set(),set()
    stock = {f:set() for f in FORMS}
    digests = defaultdict(sha256)
    statuses = defaultdict(Counter)
    previous = -1
    for i,line in enumerate(raw.splitlines()):
        if i%1000==0:
            budget()
        r = json.loads(line)
        rid,start,page = (r[k] for k in ('record_id','byte_start','page_event_path'))
        assert rid not in seen and start>previous
        seen.add(rid)
        previous = start
        digests[page].update(line+b'\n')
        disposition = r['status']
        statuses[page][disposition] += 1
        if disposition=='excluded':
            assert r['reason']
            continue
        assert disposition=='accepted' and page and r['line_event_path']
        kind = r['class']
        chunks,marks = r['outside_chunks'],r['spans']
        assert len(chunks)==len(marks)+1 and kind in ('unchanged','marked_changed')
        assert (kind=='marked_changed')==bool(marks)==(r['facs']!=r['dipl'])
        statuses[page][kind] += 1
        for form in FORMS:
            edits = [x[form]['text'] for x in marks]
            assert all(edits)
            word,_ = historical.historical.spans(chunks,edits,audit)
            assert word and word==r[form]
            stock[form].add(word)
        if kind=='unchanged':
            targets.add(r['facs'])
            pages.add(page)
    total = sum(statuses.values(),Counter())
    assert owned or dict(total)==EXPECTED
    assert owned or sum(p['accepted']>0 for p in statuses.values())==123
    lineage = [[p,digests[p].hexdigest(),dict(statuses[p])] for p in sorted(digests,key=str)]
    return targets,pages,stock,dict(total),lineage


def trie_edges(words,budget):
    nodes = [{}]
    terminals = {}
    for word in sorted(words):
        node = 0
        for c in word:
            if c not in nodes[node]:
                nodes[node][c] = len(nodes)
                nodes.append({})
            node = nodes[node][c]
        assert node not in terminals
        terminals[node] = word
    def follow(node,word,start):
        for j in range(start,len(word)):
            node = nodes[node].get(word[j])
            if node is None:
                return None
        return terminals.get(node)

    edges = set()
    for index,word in enumerate(sorted(words)):
        if index%128==0:
            budget()
        node = 0
        def record(other):
            if other is not None and word<other:
                edges.add((word,other))
        for i,c in enumerate(word):
            record(follow(node,word,i+1))
            for letter,child in nodes[node].items():
                record(follow(child,word,i))
                if c!=letter:
                    record(follow(child,word,i+1))
            node = nodes[node][c]
        for child in nodes[node].values():
            record(terminals.get(child))
        assert len(edges)<=1_000_000
    return edges


def analyze(words,targets,audit,budget):
    assert targets<=words
    edges = trie_edges(words,budget) if audit else graph.edges({w:tuple(w) for w in words},False,budget)
    parts = graph.components(words,edges,audit)
    assignment = {}
    rows = []
    for part in sorted(parts,key=min):
        anchor = sorted(targets.intersection(part))
        key = sha256(min(part).encode()).hexdigest()
        rows.append(dict(identity=key,types=len(part),
            component_sha256=sha256(encode(sorted(part))).hexdigest(),
            anchors=[sha256(x.encode()).hexdigest() for x in anchor]))
        assignment.update({a:key for a in anchor})
    assert set(assignment)==targets
    sizes = Counter(assignment.values())
    return dict(types=len(words),edges=len(edges),edge_sha256=sha256(encode(sorted(edges))).hexdigest(),
                seeds=len(sizes),total_components=len(parts),connected_pairs=sum(comb(n,2) for n in sizes.values()),
                components=rows),assignment


def evaluate(raw,audit,budget,checkpoint,owned=False,limits=(1000,50)):
    targets,pages,stock,statuses,lineage = project(raw,audit,budget,owned)
    support = dict(targets=len(targets),pages=len(pages))
    checkpoint(dict(stage='SUPPORT',support=support,statuses=statuses))
    result = dict(support=support,statuses=statuses,lineage=lineage)
    if len(targets)<limits[0] or len(pages)<limits[1]:
        return result | dict(outcome='UNASSESSABLE_HISTORICAL_CONNECTIVITY_SUPPORT')
    views,assignment = {},{}
    for name,words in [('UNCHANGED',targets),*stock.items()]:
        views[name],assignment[name] = analyze(words,targets,audit,budget)
        checkpoint(dict(view=name,**{k:views[name][k] for k in ('types','seeds','edges')}))
    fac,dipl = FORMS
    a,b = assignment[fac],assignment[dipl]
    cross = Counter((a[t],b[t]) for t in targets)
    both = sum(comb(n,2) for n in cross.values())
    ac,bc = (views[v]['connected_pairs'] for v in FORMS)
    union,discordant = ac+bc-both,ac+bc-2*both
    assert 0<=both<=min(ac,bc) and discordant<=union
    assert all(views['UNCHANGED']['seeds']>=views[v]['seeds'] for v in FORMS)
    delta = views[fac]['seeds']-views[dipl]['seeds']
    outcome = ('MATERIAL_SEED_COUNT_SHIFT' if abs(delta)*50>=len(targets) else
               'MATERIAL_PARTITION_SHIFT' if union and discordant*50>=union else
               'NO_MATERIAL_SHIFT_AT_FROZEN_MARGINS')
    return result | dict(outcome=outcome,views=views,abbreviated_minus_expanded_seeds=delta,
        connected_both=both,connected_either=union,discordant_pairs=discordant,
        facs_only=ac-both,dipl_only=bc-both,neither=comb(len(targets),2)-union,
        contingency=[[a,b,n] for (a,b),n in sorted(cross.items())])


def run_once(path,digest,out,audit,freeze,owned=False):
    phase = 'auditor' if audit else 'producer'
    start = time.monotonic()
    peak,consumed = 0,[]
    base.write(f'{out}/{phase}_started.json',dict(freeze=freeze,owned=owned))
    def budget():
        nonlocal peak
        peak = max(peak,historical.stretch.working_set())
        assert peak<512*1024**2 and time.monotonic()-start<180
    try:
        with (ROOT/out/f'{phase}_progress.jsonl').open('xb') as progress:
            def checkpoint(row):
                progress.write(encode(row))
                progress.flush()
                assert progress.tell()<4*1024**2
            base.write(f'{out}/{phase}_source_journal.json',dict(path=path,sha256=digest))
            consumed.append(path)
            raw = historical.historical.historical.read(path,digest)
            result = evaluate(raw,audit,budget,checkpoint,owned)
        budget()
        return historical.stretch.finalize(result,audit,freeze,out,consumed,time.monotonic()-start,peak)
    except BaseException as error:
        base.write(f'{out}/{phase}_original_failure.json',dict(error_type=type(error).__name__,error=str(error),
                   consumed=consumed,remaining_passes_retired=True))
        raise


def invented(n):
    word = lambda j: f'{j:05}' + sha256(str(j).encode()).hexdigest()[:2+j%7]
    for i in range(n):
        row = dict(record_id=f'owned-{i}',byte_start=i,page_event_path=f'p{i%123:03}',line_event_path=f'l{i%5}')
        if i>=59158:
            yield row | dict(status='excluded',reason='invented')
            continue
        if i<21275:
            a,b = (word(i%5000+9000)+c for c in ('X','Y'))
            changes = [dict(facs=dict(text=a),dipl=dict(text=b))]
            yield row | dict(status='accepted',**{'class':'marked_changed'},facs=a,dipl=b,spans=changes,outside_chunks=['',''])
        else:
            a = word(i%9000)
            yield row | dict(status='accepted',**{'class':'unchanged'},facs=a,dipl=a,spans=[],outside_chunks=[a])


def qualify():
    pool = {'a','é','å','aé','aa','aaa','aab','abb','bbb','bb','b','x'}
    expected = {(a,b) for a,b in combinations(sorted(pool),2) if graph.adjacent(tuple(a),tuple(b))}
    assert expected==trie_edges(pool,lambda:None)==graph.edges({w:tuple(w) for w in pool})
    a = {'aaa','bbb'}
    for audit in (False,True):
        base_view,_ = analyze(a,a,audit,lambda:None)
        bridge,_ = analyze(a|{'aab','abb'},a,audit,lambda:None)
        assert (base_view['seeds'],bridge['seeds'])==(2,1)
        assert (base_view['connected_pairs'],bridge['connected_pairs'])==(0,1)


def owned():
    out = OUT+'/owned/'+str(time.time_ns())
    base.write(out+'/started.json',dict(native_payload_reads=0))
    qualify()
    path = out+'/invented.jsonl.gz'
    with gzip.open(ROOT/path,'xb') as handle:
        for row in invented(63226):
            handle.write(encode(row))
    digest = base.sha(path)
    for audit in (False,True):
        receipt = run_once(path,digest,out,audit,'0'*40,True)
    assert receipt['status']=='AUDIT_PASS'
    r = base.readgz(out+'/producer.json.gz')
    assert r['statuses']==EXPECTED and r['support']['targets']==9000
    assert all(r['views'][v]['types']==14000 for v in FORMS)
    base.write(out+'/qualification.json',dict(status='PASS',native_payload_reads=0,complete=receipt,
        checks=['Unicode edit enumeration and trie','known bridge effect','63,226 lines','14,000 types',
                'same target and lineage','exact contingency','gzip and complete retention']))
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
    print(json.dumps(run_once(*next(iter(SOURCE.items())),OUT,audit,freeze)))


if __name__ == '__main__':
    main()
