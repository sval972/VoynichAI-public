"""Independent forward-position path DP and actual-record coverage checks."""
from pathlib import Path
import sys,gzip,json,itertools,time,collections
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
start=time.monotonic()
for name in ['preregistration','output_freeze']:verify_bindings(load('data/metadata/E621_'+name+'.json')['bindings'])
check_guard('E621_SOURCE_ROUTE_RECONSTRUCTION');p=load('data/metadata/E621_preregistration.json');out=Path('results/E621/v1')
def forward(text,rules):
    assert all(v for c,v in rules);dp=[set() for _ in range(len(text)+1)];dp[0].add(())
    for at in range(len(text)):
        for code,value in rules:
            if text.startswith(value,at):
                for prefix in dp[at]:dp[at+len(value)].add(prefix+(code,))
    return dp[-1]
fixtures=0
for vals in itertools.product(['a','b','aa'],repeat=2):
    rules=list(zip(['A','B'],vals));table=dict(rules)
    for n in [1,2,3]:
        for chars in itertools.product('ab',repeat=n):
            text=''.join(chars);expected={row for k in range(1,n+1) for row in itertools.product(['A','B'],repeat=k) if ''.join(table[c] for c in row)==text};assert forward(text,rules)==expected;fixtures+=1
assert fixtures==126 and load(out/'fixtures.json')['sourcefree_oracle_cases']==126
labels=p['initial_word_types']+load('results/E609/v1/selection.json')['selected_words'];alphas=load('results/E590/v1/alphabets.json');relations=load('results/E413/v1/source_relations.json');stored=load(out/'literal_source_paths.json');receipts={r['source']:r for r in load(out/'source_receipts.json')};routes={};matrices={}
for source in relations:
    name=source['source'];rows=[line.split() for line in Path(name).read_text(encoding='utf-8-sig').splitlines()[4:] if line.strip()];rules=[tuple(r) for r in rows];a=alphas[name];assert len(rules)==len({c for c,v in rules})==len(a['atom_alphabet']) and a['label_to_atom']==dict(zip(sorted(c for c,v in rules),a['atom_alphabet']));assert receipts[name]['raw_sha256']==sha(name);routes[name]={}
    for word in labels:
        actual=forward(word,rules);assert actual and actual==set(map(tuple,stored[name][word])) and len(stored[name][word])==len(actual)==receipts[name]['path_counts'][word];routes[name][word]=actual
    graphs={g['word']:g['result'] for g in source['graphs']};matrices[name]=list(itertools.product(*[graphs[w]['code_sequences'] for w in labels[:6]]));assert len(matrices[name])==receipts[name]['initial_cartesian_routes']==16
def read(path):
    with gzip.open(path,'rt',encoding='utf8') as f:return [json.loads(x) for x in f]
models={m['model_id']:m['spec'] for m in load('results/E610/v1/models.json')};cells={c['model_id']+'_18':c for c in load('results/E590/v1/native_cells.json') if c['max_codeword_length']==2};coverage=load(out/'native_model_coverage.json');assert len(coverage)==len(cells)==256;seen=set();byaxes={}
for record in coverage:
    mid=record['model_id'];assert mid not in seen;seen.add(mid);s=models[mid];cell=cells[mid]['source_cell'];source=cell['source'];direction=cell['direction'];a=alphas[source];inverse={v:k for k,v in a['label_to_atom'].items()};assert record['source']==source
    assert record['direction']==direction and record['view']==cell['view'] and record['route_index']==cell['route_index'] and s['atom_alphabet']==a['atom_alphabet'] and s['max_codeword_length']==2 and len(s['observed_option_groups'])==18;initial=[]
    for g,word in enumerate(labels):
        recovered=[]
        for raw in s['observed_option_groups'][g]:
            seq=tuple(inverse[c] for c in raw);seq=seq[::-1] if direction=='REVERSED_UNITS' else seq;recovered.append(seq)
        assert len(recovered)==len(set(recovered)) and set(recovered)<=routes[source][word]
        if g<6:assert len(recovered)==1;initial.append(recovered[0])
        else:assert set(recovered)==routes[source][word]
    assert tuple(initial)==tuple(map(tuple,matrices[source][cell['route_index']]));byaxes.setdefault((source,direction,cell['view']),set()).add(tuple(initial))
assert len(byaxes)==16 and all(len(v)==16 for v in byaxes.values()) and seen==set(cells)
questions={q['question_id']:q for q in read('results/E610/v1/questions.jsonl.gz')};sourcecases=[c for c in read('results/E616/v1/cases.jsonl.gz') if c['kind']=='NATIVE_FIXED_MAP'];proposals={r['proposal_id']:r for r in load('results/E602/v1/proposals.json')};targets=load(out/'fixed_proposal_coverage.json');targetby={r['question_id']:r for r in targets};best=load('results/E619/v1/best_native_answers_AUDIT_DERIVED.json');counts=collections.Counter();axes={}
for case in sourcecases:
    qid=case['question_id'];q=questions[qid];s=models[q['model_id']];pidset={r['proposal_id'] for r in q['origin_refs'] if r.get('proposal_id')};assert len(pidset)==1;pid=next(iter(pidset));identity=proposals[pid]['identity'];cell=cells[q['model_id']]['source_cell'];r=targetby[qid];assert r['proposal_id']==pid and r['model_id']==q['model_id'] and r['source']==cell['source'] and r['route_index']==cell['route_index'] and r['registered_direction']==identity['direction']==cell['direction'] and r['view']==identity['view']==cell['view'];expected={(tuple(identity['word_assignment'][word]),s['observed_option_groups'][i][0]) for i,word in enumerate(labels[:6])};assert expected=={(tuple(w),raw) for w,raw in q['positive_queries']} and best[qid]['status']==r['eighteen_group_status']=='IMPOSSIBLE';counts[pid]+=1;axes.setdefault(pid,set()).add((cell['source'],cell['route_index']))
assert len(targetby)==len(targets)==len(sourcecases)==224 and set(targetby)=={c['question_id'] for c in sourcecases} and len(counts)==7 and all(v==32 for v in counts.values()) and all(v==set(itertools.product(alphas,range(16))) for v in axes.values());assert time.monotonic()-start<p['max_seconds'];dump(out/'independent_source_route_coverage_audit.json',dict(status='pass_complete_source_defined_route_and_fixed_direction_coverage',P1=True,P2=True,P3=True,P4=True,P5=True,sources=2,initial_route_combinations_per_source=16,native_models=256,fixed_native_targets=224,proposal_counts=dict(counts),sourcefree_inverse_oracle_cases=126,all_initial_source_routes_covered=True,all_additional_or_route_groups_complete=True,each_fixed_proposal_its_own_registered_direction=True,opposite_direction_for_same_word_assignment_not_in_this_fixed_proposal_identity=True,full_alphabet_sizes={r['source']:r['atoms'] for r in receipts.values()},full_L2_domains={r['source']:r['full_L2_domain'] for r in receipts.values()},direct_renderer_equivalent_route_union_not_new_route_evidence=True,no_physical_glyph_or_language_completeness_claim=True,no_source_adapter_or_producer_import=True,seconds=time.monotonic()-start));print(load(out/'independent_source_route_coverage_audit.json'))
