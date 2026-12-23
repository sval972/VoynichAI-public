from pathlib import Path
from collections import defaultdict,Counter
from itertools import product
from math import prod
import sys,json,time,subprocess
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,readgz,prior_checks
O=Path('results/E258/v1');reg=load('data/metadata/E258_preregistration.json');begin=time.perf_counter()
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h
assert not (O/'validation.json').exists();q=subprocess.run([sys.executable,'-m','unittest','tests.test_component_cut_necessity','tests.test_boundary_component_inventory','tests.test_codebook_failure_diagnostics','tests.test_reading_graph','tests.test_E205_codebook_contract'],capture_output=True,text=True);assert q.returncode==0 and 'Ran 87 tests' in q.stderr,(q.stdout,q.stderr)
glyphs=['a','b','aa','ab','ba','bb'];count=barrierchecks=0;totals=dict(mandatory_cuts=0,optional_cuts=0,never_cuts=0,zero_path_cuts=0,positive_minimum_no_mandatory_cases=0);illustrations={}
def result(text,cuts,book,paths):
    ix=[0]+cuts+[len(text)];tokens=[text[i:j] for i,j in zip(ix,ix[1:])];total=sum(w for p,w in paths);hist=Counter();roles=[]
    for p,w in paths:hist[sum(any(i<c<j for i,j,g in p) for c in cuts)]+=w
    for index,c in enumerate(cuts):
        crossed=[(p,w) for p,w in paths if any(i<c<j for i,j,g in p)];cross=sum(w for p,w in crossed);avoid=total-cross;edgecounts=Counter()
        for p,w in crossed:
            for e in p:
                if e[0]<c<e[1]:edgecounts[e]+=w
        role='NO_COMPLETE_PATH' if total==0 else 'MANDATORY_CROSSING' if avoid==0 else 'OPTIONAL_CROSSING' if cross else 'NEVER_CROSSED';edges=[dict(start=i,end=j,glyph=g,label_choices=len(book[g]),labelled_complete_paths_through_edge=w) for (i,j,g),w in sorted(edgecounts.items())];roles.append(dict(cut_index=index,offset=c,left_token_index=index,right_token_index=index+1,avoiding_paths=avoid,crossing_paths=cross,role=role,viable_crossing_edges=edges))
    return dict(original_tokens=tokens,derived_literal_string=text,recorded_word_cuts=cuts,total_labelled_paths=total,crossing_count_histogram={str(k):v for k,v in sorted(hist.items())},minimum_crossed_cuts=None if not hist else min(hist),boundary_respecting_paths=hist.get(0,0),cut_roles=roles,scope='fixed book counterfactual cut necessity; no physical unit, probability or translation')
for mask in range(1,64):
    book={g:['X','Y'] if len(g)==1 else ['Z'] for j,g in enumerate(glyphs) if mask&(1<<j)};saved=readgz(O/'sourcefree'/f'{mask:02d}.jsonl.gz');idx=0
    for n in range(1,7):
        for letters in product('ab',repeat=n):
            text=''.join(letters);paths=[]
            for pm in range(1<<(n-1)):
                p=[0]+[i+1 for i in range(n-1) if pm&(1<<i)]+[n];edges=tuple((i,j,text[i:j]) for i,j in zip(p,p[1:]))
                if all(g in book for i,j,g in edges):paths.append((edges,prod(len(book[g]) for i,j,g in edges)))
            for cm in range(1<<(n-1)):
                cuts=[i+1 for i in range(n-1) if cm&(1<<i)];r=result(text,cuts,book,paths);expected=dict(book_mask=mask,text=text,cut_mask=cm,result=r);assert saved[idx]==expected;idx+=1;count+=1
                for c in r['cut_roles']:totals[{'MANDATORY_CROSSING':'mandatory_cuts','OPTIONAL_CROSSING':'optional_cuts','NEVER_CROSSED':'never_cuts','NO_COMPLETE_PATH':'zero_path_cuts'}[c['role']]]+=1
                if r['minimum_crossed_cuts'] and all(c['role']!='MANDATORY_CROSSING' for c in r['cut_roles']):totals['positive_minimum_no_mandatory_cases']+=1;illustrations.setdefault('positive_minimum_no_mandatory',expected)
                for bm in range(1<<len(cuts)):
                    forbid=[c for j,c in enumerate(cuts) if bm&(1<<j)];literal=sum(w for p,w in paths if not any(i<c<j for i,j,g in p for c in forbid));dp=[0]*(n+1);dp[0]=1
                    for end in range(1,n+1):dp[end]=sum(dp[end-len(g)]*len(labels) for g,labels in book.items() if end>=len(g) and text[end-len(g):end]==g and not any(end-len(g)<c<end for c in forbid))
                    assert dp[-1]==literal;barrierchecks+=1
    assert idx==2730;dump(O/'audit_progress.json',dict(book_mask=mask,cases=count,barrier_subset_checks=barrierchecks,seconds=time.perf_counter()-begin));print(load(O/'audit_progress.json'),flush=True)
    if time.perf_counter()-begin>1200:dump(O/'audit_incomplete.json',dict(book_mask=mask,gates_not_scored=True));sys.exit(2)
assert (count,barrierchecks)==(171990,1175706);assert load(O/'sourcefree_summary.json')==dict(cases=count,barrier_subset_checks_planned=barrierchecks,totals=totals,illustrations=illustrations)
books={m:defaultdict(set) for m in ('v1','v2')}
for name,binary in (('unigrams',False),('bigrams',True)):
    for line in Path('results/E201/v1/'+name+'.jsonl').read_text(encoding='utf-8').splitlines():
        r=json.loads(line)
        if r['active']:
            for m in books:
                if not binary or r['v1_accepted' if m=='v1' else 'v2_safe']:books[m][r['ciphertext']].add(r['plaintext'])
books={m:{g:tuple(sorted(p)) for g,p in sorted(b.items())} for m,b in books.items()};assert {m:{g:list(p) for g,p in b.items()} for m,b in books.items()}==load('results/E205/v1/codebooks.json')['author_labels'];native=load(O/'native_fixed_cases.json');selections=load('results/E255/v1/selection.json');old=[r for p in sorted(Path('results/E256/v1/units').glob('*.jsonl.gz')) for r in readgz(p)];lookup={(r['view'],r['page'],r['locus_id'],r['model']):r for r in old};split=load('data/metadata/folio_split.json');refs=cutschecked=0
for j,case in enumerate(selections):
    slot=next(s for s in case['slots'] if s['kind']=='failure');line=slot['line'];assert split[line['folio_group']]['split']=='train';refs+=len(line['left_references'])+len(line['right_references']);tokens=[r['input_row']['token'] for r in line['left_references']];assert tokens==[r['input_row']['token'] for r in line['right_references']];text=''.join(tokens);cuts=[];p=0
    for t in tokens[:-1]:p+=len(t);cuts.append(p)
    for z,m in enumerate(('v1','v2')):
        saved=native[j*2+z];r=saved['result'];assert saved['original_concordant_line']==line and saved['E255_event_id']==slot['event_id'] and saved['model']==m and saved['page']==line['page'] and saved['locus_id']==line['locus_id'];book=books[m];n=len(text);f=[0]*(n+1);b=[0]*(n+1);f[0]=b[n]=1;h=[Counter() for _ in range(n+1)];h[0][0]=1
        for end in range(1,n+1):
            for g,labels in book.items():
                start=end-len(g)
                if start>=0 and text[start:end]==g:
                    f[end]+=f[start]*len(labels)
                    for degree,w in h[start].items():h[end][degree+sum(start<c<end for c in cuts)]+=w*len(labels)
        for start in range(n-1,-1,-1):b[start]=sum(len(labels)*b[start+len(g)] for g,labels in book.items() if text.startswith(g,start))
        assert r['total_labelled_paths']==f[-1] and r['crossing_count_histogram']=={str(k):v for k,v in sorted(h[n].items())} and r['minimum_crossed_cuts']==(min(h[n]) if h[n] else None) and r['boundary_respecting_paths']==h[n].get(0,0) and r['original_tokens']==tokens and r['derived_literal_string']==text and r['recorded_word_cuts']==cuts
        for ci,c in enumerate(cuts):
            avoid=[0]*(n+1);avoid[0]=1
            for end in range(1,n+1):avoid[end]=sum(avoid[end-len(g)]*len(labels) for g,labels in book.items() if end>=len(g) and text[end-len(g):end]==g and not end-len(g)<c<end)
            cross=f[-1]-avoid[-1];role='NO_COMPLETE_PATH' if not f[-1] else 'MANDATORY_CROSSING' if not avoid[-1] else 'OPTIONAL_CROSSING' if cross else 'NEVER_CROSSED';edges=[]
            for start in range(c):
                for g,labels in book.items():
                    end=start+len(g)
                    if end>c and text.startswith(g,start) and f[start] and b[end]:edges.append(dict(start=start,end=end,glyph=g,label_choices=len(labels),labelled_complete_paths_through_edge=f[start]*len(labels)*b[end]))
            edges.sort(key=lambda e:(e['start'],e['end'],e['glyph']));assert r['cut_roles'][ci]==dict(cut_index=ci,offset=c,left_token_index=ci,right_token_index=ci+1,avoiding_paths=avoid[-1],crossing_paths=cross,role=role,viable_crossing_edges=edges);cutschecked+=1
        for view,side in (('ZL_strict-v1','left_references'),('IT_strict-v1','right_references')):
            prior=lookup[view,line['page'],line['locus_id'],m];assert prior['original_references']==line[side];p=prior['result'];assert (r['total_labelled_paths'],r['boundary_respecting_paths'],r['minimum_crossed_cuts'])==(p['gap_spanning_paths'],p['boundary_respecting_paths'],p['minimum_recorded_gaps_spanned'])
assert (len(native),refs,cutschecked)==(6,50,44);pred=dict(sourcefree_positive_minimum_without_individual_mandatory=totals['positive_minimum_no_mandatory_cases']>0,sourcefree_mandatory_exists=totals['mandatory_cuts']>0,sourcefree_zero_path_exists=totals['zero_path_cuts']>0,fixed_v2_pilot_has_gap_only_support=any(r['model']=='v2' and r['result']['minimum_crossed_cuts'] for r in native));prior=prior_checks();dump(O/'summary.json',dict(predictions=pred,joint_descriptive_pass=all(pred.values()),integrity_pass=True,sourcefree_cases=count,native_records=6,native_cut_records=cutschecked,native_original_both_witness_references=refs,sourcefree_totals=totals));dump(O/'validation.json',dict(status='pass',verifier_sha256=sha(__file__),fixtures=87,independent_partition_cases=count,independent_barrier_subset_checks=barrierchecks,independent_native_records=6,independent_native_cuts=cutschecked,original_both_witness_references=refs,production_cut_kernel_not_imported_for_expected=True,prior_unique_hash_checks=len(prior),seconds=time.perf_counter()-begin));print(load(O/'summary.json'))
