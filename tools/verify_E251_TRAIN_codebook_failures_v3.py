from pathlib import Path
from collections import Counter,defaultdict
import sys,time,json,subprocess
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,readgz,prior_checks
O=Path('results/E251/v1');reg=load('data/metadata/E251_preregistration.json');begin=time.perf_counter()
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h
amend=load('data/metadata/E251_verifier_resource_amendment_v2.json')
for p,h in amend['hashes'].items():assert sha(p)==h
count_amend=load('data/metadata/E251_record_count_amendment_v3.json')
for p,h in {**count_amend['hashes'],**count_amend['preserved']}.items():assert sha(p)==h
assert not (O/'validation.json').exists();q=subprocess.run([sys.executable,'-m','unittest','tests.test_codebook_failure_diagnostics','tests.test_reading_graph','tests.test_E205_codebook_contract'],capture_output=True,text=True);assert q.returncode==0 and 'Ran 57 tests' in q.stderr,(q.stdout,q.stderr)
books={m:defaultdict(set) for m in ('v1','v2')}
for name,binary in (('results/E201/v1/unigrams.jsonl',False),('results/E201/v1/bigrams.jsonl',True)):
    for line in Path(name).read_text(encoding='utf-8').splitlines():
        r=json.loads(line)
        if not r['active']:continue
        for m in ('v1','v2'):
            if not binary or r['v1_accepted' if m=='v1' else 'v2_safe']:books[m][r['ciphertext']].add(r['plaintext'])
books={m:{g:sorted(ps) for g,ps in sorted(book.items())} for m,book in books.items()};original=load('results/E205/v1/codebooks.json');assert books==original['author_labels'];alphabet='abcdefghilmnopqrstuvxyz';assert len(alphabet)==23;reverse=dict(zip(alphabet,reversed(alphabet)));assert {m:{g:sorted({''.join(reverse[a] for a in p) for p in ps}) for g,ps in b.items()} for m,b in books.items()}==original['reversed_labels']
categories=('SUPPORTED','OUTSIDE_CHARACTER_INVENTORY','KNOWN_CHARACTERS_BLOCKED_AT_START','KNOWN_CHARACTERS_DEAD_END');inventories={m:set(''.join(b)) for m,b in books.items()}

def diagnose(word,book,characters):
    forward=[1]+[0]*len(word)
    for i in range(len(word)):
        for glyph,labels in book.items():
            if word.startswith(glyph,i):forward[i+len(glyph)]+=len(set(labels))*forward[i]
    outside=[dict(index=i,character=c) for i,c in enumerate(word) if c not in characters];cuts=[i for i in range(len(forward)) if forward[i]>0];end=cuts[-1]
    category=categories[0] if forward[-1]>0 else categories[1] if outside else categories[2] if end==0 else categories[3]
    return dict(token=word,paths=forward[-1],supported=forward[-1]>0,category=category,outside_characters=sorted({p['character'] for p in outside}),outside_positions=outside,forward_path_counts=forward,reachable_cuts=cuts,farthest_reachable_cut=end,remaining_suffix=word[end:],scope='literal fixed-codebook syntax diagnosis only; no repair, glyph equivalence, key, language or translation')

words=load('results/E205/v1/unique_words.json');saved=readgz(O/'word_diagnostics.jsonl.gz');assert len(words)==4479 and len(saved)==8958;lookup={};j=0
for m in ('v1','v2'):
    for i,w in enumerate(words):
        z=diagnose(w,books[m],inventories[m]);assert saved[j]==dict(word_id=i,model=m,diagnosis=z);lookup[i,m]=z;j+=1
        if j%500==0:dump(O/'audit_progress.json',dict(word_book_records=j,seconds=time.perf_counter()-begin));print(load(O/'audit_progress.json'),flush=True)
        if time.perf_counter()-begin>900:dump(O/'audit_incomplete.json',dict(word_book_records=j,gates_not_scored=True));sys.exit(2)
baseline=readgz('results/E205/v1/native_baseline_graphs.jsonl.gz');assert len(baseline)==17916
for r in baseline:
    z=lookup[r['word_id'],r['model']];g=r['result'];assert z['token']==g['ciphertext'] and z['paths']==g['paths'] and z['forward_path_counts']==g['forward_path_counts'] and z['supported']==g['supported']
oldcontrols=readgz('results/E205/v1/source_controls.jsonl.gz');controls=readgz(O/'source_controls.jsonl.gz');assert len(oldcontrols)==len(controls)==2668
for a,b in zip(oldcontrols,controls):
    z=diagnose(a['author_graph']['ciphertext'],books[a['model']],inventories[a['model']]);assert b==dict(fixture=a['fixture'],model=a['model'],kind=a['kind'],diagnosis=z) and z['paths']==a['author_graph']['paths'] and z['forward_path_counts']==a['author_graph']['forward_path_counts'];assert z['category']==('SUPPORTED' if a['kind']=='positive' else 'OUTSIDE_CHARACTER_INVENTORY')

def aggregate(rows,m):
    counts={c:0 for c in categories};types=set();failed=set();unknown=Counter()
    for r in rows:
        z=lookup[r['word_id'],m];counts[z['category']]+=1;types.add(r['word_id'])
        if z['category']!='SUPPORTED':failed.add(r['word_id'])
        unknown.update(z['outside_characters'])
    assert sum(counts.values())==len(rows)
    return dict(occurrences=len(rows),types=len(types),failed_types=len(failed),category_counts=counts,unknown_character_token_occurrences=dict(sorted(unknown.items())))

views=tuple(f'{w}_{p}' for w in ('ZL','IT') for p in ('strict-v1','uncertain-split-v1','uncertain-join-v1'));split=load('data/metadata/folio_split.json');folds=load('data/metadata/E005_development_folds.json')['folds'];groups=sorted(g for g,v in split.items() if v['split']=='train');assert len(groups)==47;old=load('results/E205/v1/summary.json');oldgroups=load('results/E205/v1/group_summary.json');summaries={};grouped={};rowcount=0;allwords=set();layouts={};firstlayout={}
for view in views:
    refs=readgz(f'results/E205/v1/{view}_original_row_references.jsonl.gz');saved=readgz(O/(view+'_row_diagnostics.jsonl.gz'));assert len(saved)==len(refs)==old['views'][view]['occurrences'];previous=None;closed=set();index=0;layout=[]
    for a,b in zip(refs,saved):
        r=a['input_row'];assert b==dict(original_reference=a,diagnostics={m:lookup[a['word_id'],m] for m in ('v1','v2')});assert r['token']==words[a['word_id']] and len(r['token'])==r['length'] and r['folio_group'] in groups and r['page'] in split[r['folio_group']]['pages'] and r['fold']==folds[r['folio_group']];allwords.add(r['token']);rowcount+=1
        assert a['source_archive']==f'results/E180/v1/{view}/token_predictions.jsonl.gz' and a['row_index']==index;index+=1
        if r['locus_id']!=previous:
            if previous is not None:closed.add(previous)
            assert r['locus_id'] not in closed;previous=r['locus_id'];next_index=0
        assert r['token_index']==next_index;next_index+=1;layout.append(tuple(r[k] for k in ('page','folio_group','fold','locus_id','token_index','token','length')))
    if refs:
        archive_hash=sha(refs[0]['source_archive']);assert all(r['source_archive_sha256']==archive_hash for r in refs)
    identity=tuple(layout);alias=firstlayout.get(identity);firstlayout.setdefault(identity,view);assert alias==old['views'][view]['calculation_alias'];summaries[view]=dict(calculation_alias=alias,models={m:aggregate(refs,m) for m in ('v1','v2')});bygroup=defaultdict(list)
    for r in refs:bygroup[r['input_row']['folio_group']].append(r)
    grouped[view]={g:{m:aggregate(bygroup[g],m) for m in ('v1','v2')} for g in groups}
    for m in ('v1','v2'):
        c=summaries[view]['models'][m]['category_counts'];assert c['SUPPORTED']==old['views'][view]['models'][m]['supported_tokens'] and sum(v for k,v in c.items() if k!='SUPPORTED')==old['views'][view]['models'][m]['unparseable_tokens']
        for g in groups:assert grouped[view][g][m]['category_counts']['SUPPORTED']==oldgroups[view][g][m]['supported_tokens'] and grouped[view][g][m]['occurrences']==oldgroups[view][g][m]['occurrences']
    dump(O/'audit_progress.json',dict(views=len(summaries),original_row_view_occurrences=rowcount,seconds=time.perf_counter()-begin));print(load(O/'audit_progress.json'),flush=True)
    if time.perf_counter()-begin>900:dump(O/'audit_incomplete.json',dict(views=len(summaries),gates_not_scored=True));sys.exit(2)
assert rowcount==69716 and allwords==set(words) and summaries==load(O/'view_summary.json') and grouped==load(O/'group_summary.json');prediction_rows=[]
for view,z in summaries.items():
    if z['calculation_alias'] is not None:continue
    for m,a in z['models'].items():
        c=a['category_counts'];known=c['KNOWN_CHARACTERS_BLOCKED_AT_START']+c['KNOWN_CHARACTERS_DEAD_END'];failedgroups=sum(grouped[view][g][m]['occurrences']>grouped[view][g][m]['category_counts']['SUPPORTED'] for g in groups);prediction_rows.append(dict(view=view,model=m,known_character_failure_occurrences=known,failed_physical_groups=failedgroups,known_sequence_failure_present=known>0,multiple_failure_groups=failedgroups>1))
assert len(prediction_rows)==8;predictions=dict(known_character_sequence_failures_each_distinct_view_book=all(r['known_sequence_failure_present'] for r in prediction_rows),failures_span_multiple_train_groups_each_distinct_view_book=all(r['multiple_failure_groups'] for r in prediction_rows));prior=prior_checks();gates=dict(all8958_native_paths_cuts_categories_exact=True,all2668_source_controls_correct=True,both_label_variants17916_graphs_exact=True,all69716_original_row_role_order_exact=True,all_category_denominators_match_E205=True,aliases_all47_group_and_zero_group_counts_exact=True,all_prior_seals_exact=True);dump(O/'prediction_rows.json',prediction_rows);dump(O/'summary.json',dict(integrity_gates=gates,joint_integrity_pass=all(gates.values()),predictions=predictions,joint_descriptive_prediction_pass=all(predictions.values()),word_book_records=8958,old_graph_comparisons=17916,source_controls=2668,row_view_occurrences=69716,views=6,distinct_views=4,groups=47,no_new_native_exposure=True,no_edit_repair_or_family_adoption=True));dump(O/'actual_exposure.json',dict(scope='six already exposed E205derived E180TRAIN row-reference archives; exact4479words only',groups=load('results/E205/v1/actual_exposure.json')['physical_groups'],CAL_FINAL_or_global_native_parse=False,source_roles_unchanged=True,original_tokens_and_witnesses_unchanged=True));dump(O/'validation.json',dict(status='pass',verifier_sha256=sha(__file__),fixtures=57,new_classifier_imported_for_expected_values=False,independent_word_book_records=8958,old_author_reversed_graph_comparisons=17916,independent_source_controls=2668,original_row_view_occurrences=69716,groups_each_view=47,prior_unique_hash_checks=len(prior),seconds=time.perf_counter()-begin));print(load(O/'summary.json'))
