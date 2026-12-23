from pathlib import Path
import sys,json,itertools,math,collections
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
for p in ['data/metadata/E594_preregistration.json','data/metadata/E594_input_freeze.json','data/metadata/E594_output_freeze.json']:verify_bindings(load(p)['bindings'])
check_guard('E594_TIMED_CUSTOM_QUERY_MATRIX');out=Path('results/E594/v1');models=load(out/'models.json');model_lookup={m['model_id']:m['spec'] for m in models};originals=load('results/E570/v1/matrix_inputs.json');demo=load('results/E583/v1/demo_model.json');queries=load(out/'queries.json');oldq=[json.loads(line) for line in Path('results/E583/v1/queries.jsonl').read_text(encoding='utf8').splitlines()];rename={'0':'\ue200','1':'\ue201'}
def render(s):return ''.join(rename[c] for c in s)
for m in models:
    old=demo if m['model_id']=='DEMO' else originals[m['model_id']];expected={k:old[k] for k in ['plaintext_words','observed_occurrences','unit_inventory','atom_alphabet','max_codeword_length']};expected.update(atom_alphabet=['\ue200','\ue201'],observed_occurrences=[render(s) for s in old['observed_occurrences']]);assert m['spec']==expected
assert len(queries)==44805
for q,old in zip(queries,oldq):assert q==dict(old,constraints=[[w,render(raw)] for w,raw in old['constraints']])
alphabet=['\ue200','\ue201'];values=[''.join(v) for n in [1,2] for v in itertools.product(alphabet,repeat=n)];keys=[dict(zip([0,1,2],v)) for v in itertools.permutations(values,3)];assert len(keys)==120;summary=load(out/'summary.json');counts=collections.Counter();indices=[];positive=0;current=None;base=[];words=[];raws=[]
for path in summary['decision_batches']:
    for row in load(path):
        i=row['query_id'];indices.append(i);q=queries[i];spec=model_lookup[q['model']];r=row['result'];assert row['model']==q['model'];counts[r['status']]+=1;assert 0<r['time_limit_seconds']<=5 and r['seconds']>=0 and r['codeword_domain_size']==6
        if current!=q['model']:
            current=q['model'];words=sorted(set(map(tuple,spec['plaintext_words'])));raws=sorted(set(spec['observed_occurrences']));base=[k for k in keys if all(raw in {''.join(k[u] for u in word) for word in words} for raw in raws)]
        fitting=[k for k in base if all(''.join(k[u] for u in word)==raw for word,raw in q['constraints'])];expected='POSSIBLE' if fitting else 'IMPOSSIBLE'
        if r['status']=='UNKNOWN_CENSORED':assert r['witness'] is None and r['stop_reason'] in ['TIME_CAP','NODE_CAP','STATE_CAP'];continue
        assert r['status']==expected and r['stop_reason'] is None
        if expected=='POSSIBLE':
            positive+=1;w=r['witness'];key=dict(w['bindings']);assert len(key)==len(w['bindings'])==len(set(key.values())) and set(key)<=set([0,1,2]) and all(v in values for v in key.values());extensions=[k for k in keys if all(k[u]==v for u,v in key.items())];assert extensions and all(k in fitting for k in extensions);assert w['full_completion_count']==len(extensions)==math.perm(6-len(key),3-len(key));assert w['unassigned_units']==[u for u in [0,1,2] if u not in key];certain=[[j for j,word in enumerate(words) if set(word)<=set(key) and ''.join(key[u] for u in word)==raw] for raw in raws];assert all(certain) and certain==w['certain_lexical_witness_indices']
        else:assert r['witness'] is None and r['negative_certificate']
assert indices==list(range(summary['processed'])) and dict(counts)==summary['counts'];assert 'Ran 20 tests' in (out/'fixtures.stderr.txt').read_text(encoding='utf8');complete=len(indices)==44805 and counts['UNKNOWN_CENSORED']==0
if complete:assert counts['POSSIBLE']==6489 and counts['IMPOSSIBLE']==38316
dump(out/'independent_timed_literal_audit.json',dict(status='pass_timed_custom_literal_oracle',P1=True,P2=True,P3=True,questions=len(indices),registered=44805,counts=dict(counts),all_questions_complete=complete,positive_full_completions_checked=positive,full_rules=120,no_custom_engine_import=True,no_native_inference=True));print(dict(status='AUDITED',questions=len(indices),counts=dict(counts)))
