from pathlib import Path
from collections import defaultdict,Counter
import json,sys,time,subprocess
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,readgz,prior_checks
O=Path('results/E253/v1');reg=load('data/metadata/E253_preregistration.json');begin=time.perf_counter()
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h
assert not (O/'validation.json').exists();q=subprocess.run([sys.executable,'-m','unittest','tests.test_exact_line_concordance','tests.test_codebook_failure_diagnostics','tests.test_reading_graph','tests.test_E205_codebook_contract'],capture_output=True,text=True);assert q.returncode==0 and 'Ran 69 tests' in q.stderr,(q.stdout,q.stderr)
split=load('data/metadata/folio_split.json');folds=load('data/metadata/E005_development_folds.json')['folds'];groups=sorted(g for g,r in split.items() if r['split']=='train');assert len(groups)==47;views=('ZL_strict-v1','IT_strict-v1');archives=[readgz(f'results/E205/v1/{v}_original_row_references.jsonl.gz') for v in views];keys=[];sourcehash={}
for a in archives:
    current=set()
    for r in a:
        x=r['input_row'];g=x['folio_group'];assert split[g]['split']=='train' and x['page'] in split[g]['pages'] and x['fold']==folds[g] and len(x['token'])==x['length'];current.add((g,x['page'],x['locus_id']));p=r['source_archive']
        if p not in sourcehash:sourcehash[p]=sha(p)
        assert sourcehash[p]==r['source_archive_sha256']
    keys.append(current)
lines=[];paired=[]
for i,key in enumerate(sorted(keys[0]|keys[1])):
    lists=[[r for r in a if (r['input_row']['folio_group'],r['input_row']['page'],r['input_row']['locus_id'])==key] for a in archives]
    for seq in lists:assert [r['input_row']['token_index'] for r in seq]==list(range(len(seq)))
    l,r=lists
    if l and r:
        same=len(l)==len(r) and all(a['input_row']['token']==b['input_row']['token'] for a,b in zip(l,r));status='identical' if same else 'different'
    else:status='left_only' if l else 'right_only'
    lines.append(dict(folio_group=key[0],page=key[1],locus_id=key[2],status=status,left_references=l,right_references=r))
    if status=='identical':
        for a,b in zip(l,r):assert a['word_id']==b['word_id'];paired.append(dict(line_index=i,token_index=a['input_row']['token_index'],left_reference=a,right_reference=b))
    if (i+1)%128==0:
        dump(O/'audit_progress.json',dict(lines=i+1,seconds=time.perf_counter()-begin))
        if time.perf_counter()-begin>1800:dump(O/'audit_incomplete.json',dict(lines=i+1,gates_not_scored=True));sys.exit(2)
assert lines==readgz(O/'line_concordance.jsonl.gz');assert sum(len(r['left_references'])+len(r['right_references']) for r in lines)==19933;books={m:defaultdict(set) for m in ('v1','v2')}
for name,binary in (('unigrams',False),('bigrams',True)):
    for line in Path('results/E201/v1/'+name+'.jsonl').read_text(encoding='utf-8').splitlines():
        r=json.loads(line)
        if r['active']:
            for m in ('v1','v2'):
                if not binary or r['v1_accepted' if m=='v1' else 'v2_safe']:books[m][r['ciphertext']].add(r['plaintext'])
assert {m:{g:sorted(p) for g,p in sorted(b.items())} for m,b in books.items()}==load('results/E205/v1/codebooks.json')['author_labels'];chars={m:set(''.join(b)) for m,b in books.items()};cache={};categories=('SUPPORTED','OUTSIDE_CHARACTER_INVENTORY','KNOWN_CHARACTERS_BLOCKED_AT_START','KNOWN_CHARACTERS_DEAD_END')
def diagnosis(word,m):
    key=(word,m)
    if key in cache:return cache[key]
    f=[1]+[0]*len(word)
    for i in range(len(word)):
        for g,p in books[m].items():
            if word.startswith(g,i):f[i+len(g)]+=len(p)*f[i]
    outside=[dict(index=i,character=c) for i,c in enumerate(word) if c not in chars[m]];cuts=[i for i,v in enumerate(f) if v];last=cuts[-1];category=categories[0] if f[-1] else categories[1] if outside else categories[2] if last==0 else categories[3]
    z=dict(token=word,paths=f[-1],supported=bool(f[-1]),category=category,outside_characters=sorted({r['character'] for r in outside}),outside_positions=outside,forward_path_counts=f,reachable_cuts=cuts,farthest_reachable_cut=last,remaining_suffix=word[last:],scope='literal fixed-codebook syntax diagnosis only; no repair, glyph equivalence, key, language or translation');cache[key]=z;return z
saved=readgz(O/'identical_line_token_diagnoses.jsonl.gz');assert len(saved)==len(paired)
for a,b in zip(paired,saved):
    a['diagnoses']={m:diagnosis(a['left_reference']['input_row']['token'],m) for m in ('v1','v2')};assert a==b
def counts(rows):return {m:{c:sum(r['diagnoses'][m]['category']==c for r in rows) for c in categories} for m in ('v1','v2')}
coverage=dict(line_statuses={s:sum(r['status']==s for r in lines) for s in ('identical','different','left_only','right_only')},original_row_counts=dict(zip(views,map(len,archives))),identical_line_paired_positions=len(paired),categories=counts(paired));assert coverage==load(O/'coverage.json');bygroup={g:dict(line_statuses={s:sum(r['folio_group']==g and r['status']==s for r in lines) for s in ('identical','different','left_only','right_only')},paired_positions=sum(r['left_reference']['input_row']['folio_group']==g for r in paired),categories=counts([r for r in paired if r['left_reference']['input_row']['folio_group']==g])) for g in groups};assert bygroup==load(O/'group_summary.json')
known={m:sum(coverage['categories'][m][c] for c in categories[2:]) for m in ('v1','v2')};failedgroups={m:[g for g in groups if sum(bygroup[g]['categories'][m][c] for c in categories[2:])>0] for m in ('v1','v2')};pred={m:dict(at_least_one_known_character_failure=known[m]>0,known_character_failures_at_least_two_groups=len(failedgroups[m])>=2) for m in ('v1','v2')};prior=prior_checks();dump(O/'summary.json',dict(predictions=pred,joint_descriptive_pass=all(v for p in pred.values() for v in p.values()),known_character_failure_paired_positions=known,known_character_failure_groups=failedgroups,coverage=coverage,no_independent_witness_ground_truth_or_historical_cipher_claim=True));dump(O/'validation.json',dict(status='pass',verifier_sha256=sha(__file__),fixtures=69,original_reference_rows=19933,independent_line_records=len(lines),independent_concordant_positions=len(paired),independent_literal_word_book_diagnoses=len(cache),all47_groups=True,no_production_concordance_or_diagnosis_import_for_expected=True,prior_unique_hash_checks=len(prior),seconds=time.perf_counter()-begin));print(dict(status='audited',lines=len(lines)))
