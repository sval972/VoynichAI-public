from pathlib import Path
from collections import defaultdict,Counter
from functools import lru_cache
from math import prod
import sys,json,time,subprocess
sys.path.insert(0,str(Path.cwd()));sys.set_int_max_str_digits(0)
from tools.run_positional_inventory import load,dump,sha,readgz,prior_checks
O=Path('results/E256/v1');reg=load('data/metadata/E256_preregistration.json');begin=time.perf_counter()
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h
assert not (O/'validation.json').exists();q=subprocess.run([sys.executable,'-m','unittest','tests.test_boundary_component_inventory','tests.test_codebook_failure_diagnostics','tests.test_reading_graph','tests.test_E205_codebook_contract'],capture_output=True,text=True);assert q.returncode==0 and 'Ran 73 tests' in q.stderr,(q.stdout,q.stderr)
books={m:defaultdict(set) for m in ('v1','v2')}
for name,binary in (('unigrams',False),('bigrams',True)):
    for line in Path('results/E201/v1/'+name+'.jsonl').read_text(encoding='utf-8').splitlines():
        r=json.loads(line)
        if r['active']:
            for m in ('v1','v2'):
                if not binary or r['v1_accepted' if m=='v1' else 'v2_safe']:books[m][r['ciphertext']].add(r['plaintext'])
books={m:{g:tuple(sorted(p)) for g,p in sorted(b.items())} for m,b in books.items()};assert {m:{g:list(p) for g,p in b.items()} for m,b in books.items()}==load('results/E205/v1/codebooks.json')['author_labels'];categories=('ORIGINAL_WORD_BOUNDARIES_SUPPORTED','SUPPORTED_ONLY_WITH_COMPONENTS_SPANNING_GAPS','UNSUPPORTED_EVEN_WITH_GAP_SPANNING')
def analyze(tokens,m):
    text=''.join(tokens);cuts=[];offset=0
    for t in tokens[:-1]:offset+=len(t);cuts.append(offset)
    @lru_cache(None)
    def recur(i):
        if i==len(text):return 1,1,(0,())
        respecting=relaxed=0;best=None
        for g,p in books[m].items():
            if not text.startswith(g,i):continue
            end=i+len(g);a,b,c=recur(end);cross=[v for v in cuts if i<v<end];relaxed+=len(p)*b
            if not cross:respecting+=len(p)*a
            if c is not None:
                candidate=(len(cross)+c[0],((i,end,g),)+c[1])
                if best is None or candidate<best:best=candidate
        return respecting,relaxed,best
    a,b,c=recur(0);path=None if c is None else [dict(start=i,end=j,glyph=g,crossed_word_cuts=[v for v in cuts if i<v<j]) for i,j,g in c[1]];chars=set(''.join(books[m]));outside=[dict(index=i,character=a) for i,a in enumerate(text) if a not in chars];assert a<=b and(not outside or b==0)
    return dict(original_tokens=tokens,derived_gap_ignoring_literal_string=text,recorded_word_cuts=cuts,boundary_respecting_paths=a,gap_spanning_paths=b,category=categories[0] if a else categories[1] if b else categories[2],minimum_recorded_gaps_spanned=None if c is None else c[0],one_minimum_gap_spanning_glyph_partition=path,outside_character_positions=outside,scope='explicit component-barrier counterfactual, not token repair, translation or historical family adoption')
lines=readgz('results/E253/v1/line_concordance.jsonl.gz');lookup={(r['word_id'],r['model']):r['diagnosis']['paths'] for r in readgz('results/E251/v1/word_diagnostics.jsonl.gz')};split=load('data/metadata/folio_split.json');folds=load('data/metadata/E005_development_folds.json')['folds'];groups=sorted(g for g,v in split.items() if v['split']=='train');assert len(groups)==47;allrecords=[];record_count=original_rows=0;sourcehash={};summary={};grouped={};pred={}
for view,side in (('ZL_strict-v1','left_references'),('IT_strict-v1','right_references')):
    selected=[(i,r) for i,r in enumerate(lines) if r[side]];archives=readgz(f'results/E205/v1/{view}_original_row_references.jsonl.gz');recovered=sorted([a for i,r in selected for a in r[side]],key=lambda r:r['row_index']);assert recovered==archives;original_rows+=len(archives);saved=[r for p in sorted((O/'units').glob(view+'_*.jsonl.gz')) for r in readgz(p)];assert len(saved)==2*len(selected);rows=[];n=0
    for j,(i,line) in enumerate(selected):
        references=line[side];tokens=[r['input_row']['token'] for r in references]
        for r in references:
            x=r['input_row'];assert x['folio_group']==line['folio_group'] and split[x['folio_group']]['split']=='train' and x['page'] in split[x['folio_group']]['pages'] and x['fold']==folds[x['folio_group']] and x['length']==len(x['token']);p=r['source_archive']
            if p not in sourcehash:sourcehash[p]=sha(p)
            assert r['source_archive_sha256']==sourcehash[p]
        assert [r['input_row']['token_index'] for r in references]==list(range(len(tokens)))
        for m in ('v1','v2'):
            out=analyze(tokens,m);assert out['boundary_respecting_paths']==prod(lookup[r['word_id'],m] for r in references);assert analyze([''.join(tokens)],m)['gap_spanning_paths']==out['gap_spanning_paths'];expected=dict(view=view,view_line_index=j,E253_line_index=i,folio_group=line['folio_group'],page=line['page'],locus_id=line['locus_id'],original_references=references,model=m,result=out);assert expected==saved[n];n+=1;record_count+=1;rows.append(expected)
            path=out['one_minimum_gap_spanning_glyph_partition']
            if path is not None:assert ''.join(e['glyph'] for e in path)==''.join(tokens) and sum(len(e['crossed_word_cuts']) for e in path)==out['minimum_recorded_gaps_spanned'] and(out['minimum_recorded_gaps_spanned']==0)==bool(out['boundary_respecting_paths'])
        if (j+1)%128==0:
            dump(O/'audit_progress.json',dict(view=view,lines=j+1,records=record_count,seconds=time.perf_counter()-begin));print(load(O/'audit_progress.json'),flush=True)
            if time.perf_counter()-begin>1800:dump(O/'audit_incomplete.json',dict(view=view,lines=j+1,gates_not_scored=True));sys.exit(2)
    def aggregate(rr,m):
        r=[a['result'] for a in rr if a['model']==m];return dict(lines=len(r),category_counts={c:sum(a['category']==c for a in r) for c in categories},original_failed_lines=sum(a['boundary_respecting_paths']==0 for a in r),relaxed_failed_lines=sum(a['gap_spanning_paths']==0 for a in r),minimum_crossing_histogram={str(k):v for k,v in sorted(Counter(a['minimum_recorded_gaps_spanned'] for a in r if a['minimum_recorded_gaps_spanned'] is not None).items())},outside_character_lines=sum(bool(a['outside_character_positions']) for a in r))
    summary[view]={m:aggregate(rows,m) for m in ('v1','v2')};grouped[view]={g:{m:aggregate([r for r in rows if r['folio_group']==g],m) for m in ('v1','v2')} for g in groups};pred[view]={m:dict(some_failed_line_counterfactually_supported=summary[view][m]['category_counts'][categories[1]]>0,some_line_unsupported_even_relaxed=summary[view][m]['category_counts'][categories[2]]>0) for m in ('v1','v2')}
assert (record_count,original_rows)==(4514,19933);prior=prior_checks();dump(O/'view_summary.json',summary);dump(O/'group_summary.json',grouped);dump(O/'summary.json',dict(predictions=pred,joint_descriptive_pass=all(v for d in pred.values() for p in d.values() for v in p.values()),all_integrity_checks_pass=True,line_book_records=4514,original_reference_rows=19933,token_arrays_and_witnesses_unchanged=True,no_physical_boundary_or_family_adoption_or_translation_claim=True));dump(O/'validation.json',dict(status='pass',verifier_sha256=sha(__file__),fixtures=73,independent_reverse_line_book_records=4514,independent_partition_invariance_checks=4514,individual_word_product_checks=4514,original_references_exact=19933,all47_groups=True,production_boundary_kernel_imported_for_expected=False,prior_unique_hash_checks=len(prior),seconds=time.perf_counter()-begin));print(load(O/'summary.json'))
