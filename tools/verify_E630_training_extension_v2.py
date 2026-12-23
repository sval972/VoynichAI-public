from pathlib import Path
import sys,time,gzip,json,collections
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
verify_bindings(load('data/metadata/E630_audit_guard_amendment_v2.json')['bindings']);p=load('data/metadata/E630_preregistration.json');verify_bindings(p['bindings']);verify_bindings(load('data/metadata/E630_output_freeze.json')['bindings']);check_guard('E630_NEXT_TRAIN_TYPES');out=Path('results/E630/v1');start=time.monotonic();views=['ZL|strict-v1','IT|strict-v1'];by_view={v:{} for v in views};split=load('data/metadata/folio_split.json')
with gzip.open('results/E030/v1/records.jsonl.gz','rt',encoding='utf8') as f:
    for line in f:
        r=json.loads(line)
        if r['view'] not in by_view or r['locus_type'] not in ['P0','P1']:continue
        assert r['split']=='train' and split[r['folio_group']]['split']=='train' and r['page'] in split[r['folio_group']]['pages'] and r['locus_id'] not in by_view[r['view']];by_view[r['view']][r['locus_id']]=r
common=sorted(set(by_view[views[0]])&set(by_view[views[1]]));counts={v:collections.Counter() for v in views};groups={v:collections.defaultdict(set) for v in views};refs=[];membership={v:[] for v in views}
for locus in common:
    assert by_view[views[0]][locus]['folio_group']==by_view[views[1]][locus]['folio_group'] and by_view[views[0]][locus]['page']==by_view[views[1]][locus]['page']
    for view in views:
        row=by_view[view][locus];membership[view].append(dict(locus_id=locus,page=row['page'],folio_group=row['folio_group']))
        for index,word in enumerate(row['tokens']):counts[view][word]+=1;groups[view][word].add(row['folio_group']);refs.append(dict(view=view,word=word,locus_id=locus,token_index=index,page=row['page'],folio_group=row['folio_group'],split='train'))
excluded=load('data/metadata/E501_preregistration.json')['queries'];ledger=[]
for word in sorted(set(counts[views[0]])|set(counts[views[1]])):
    reasons=[]
    if word in excluded:reasons.append('ORIGINAL_QUERY')
    if not 3<=len(word)<=12 or not word.isascii() or not word.isalpha() or not word.islower():reasons.append('LITERAL_LENGTH_OR_ALPHABET')
    if any(counts[v][word]<p['min_count'] for v in views):reasons.append('WITNESS_FREQUENCY')
    if any(len(groups[v][word])<p['min_groups'] for v in views):reasons.append('PHYSICAL_GROUP_SUPPORT')
    ledger.append(dict(word=word,counts={v:counts[v][word] for v in views},physical_groups={v:sorted(groups[v][word]) for v in views},minimum_witness_count=min(counts[v][word] for v in views),eligible=not reasons,reasons=reasons))
ranked=sorted((r for r in ledger if r['eligible']),key=lambda r:(-r['minimum_witness_count'],r['word']));selected=[r['word'] for r in ranked[:p['limit']]];assert load(out/'selection.json')==dict(selected_words=selected,ranking=[r['word'] for r in ranked],selection_ledger=ledger,membership=membership,cohort_loci=len(common),witnesses_not_merged=True,no_matched_physical_word_alignment_claim=True)
with gzip.open(out/'selected_occurrences.jsonl.gz','rt',encoding='utf8') as f:assert [r for r in refs if r['word'] in selected]==[json.loads(line) for line in f]
source_rows=load('results/E413/v1/source_relations.json');actual=load(out/'source_option_routes.json');position=0;certificates=[]
for source in source_rows:
    rules=sorted(source['scoped_rules'],key=lambda r:(r['source_line'],r['code'],r['spelling']))
    for word in selected:
        row=actual[position];position+=1;assert row['source']==source['source'] and row['word']==word;result=row['result'];edges=[];outgoing={i:[] for i in range(len(word)+1)}
        for i in range(len(word)+1):
            for rule in rules:
                end=i+len(rule['spelling'])
                if end<=len(word) and word[i:end]==rule['spelling']:
                    edge=dict(start=i,end=end,code=rule['code'],spelling=rule['spelling'],source_line=rule['source_line']);edges.append(edge);outgoing[i].append(edge)
        totals=[0]*(len(word)+1);totals[-1]=1
        for i in range(len(word)-1,-1,-1):totals[i]=sum(totals[e['end']] for e in outgoing[i])
        paths=[]
        def walk(i,path):
            if len(paths)>=p['path_cap']:return
            if i==len(word):paths.append(path);return
            for edge in outgoing[i]:walk(edge['end'],path+[edge])
        walk(0,[]);complete=totals[0]<=p['path_cap'];assert result['word']==word and result['nodes']==list(range(len(word)+1)) and result['edges']==edges and result['paths']==paths and result['exact_total_paths']==totals[0] and result['paths_retained']==len(paths) and result['graph_complete'];assert result['paths_complete']==complete and result['status']==('COMPLETE' if complete else 'CENSORED') and result['no_parse_certified']==(complete and totals[0]==0) and result['unique_route_certified']==(complete and totals[0]==1);assert result['code_sequences']==[[e['code'] for e in path] for path in paths] and row['negative_allowed_only_if_paths_complete']==complete
        for path in paths:assert ''.join(e['spelling'] for e in path)==word
        certificates.append(dict(source=source['source'],word=word,total_paths=totals[0],retained_paths=len(paths),complete=complete))
old=load('results/E609/v1/selection.json');new=load(out/'selection.json');assert selected[:12]==old['selected_words'] and len(selected)==36
for field in ['ranking','selection_ledger','membership','cohort_loci']:assert new[field]==old[field]
oldroutes=load('results/E609/v1/source_option_routes.json');assert [row for row in actual if row['word'] in old['selected_words']]==oldroutes
assert position==len(actual)==2*len(selected) and 'Ran 7 tests' in (out/'fixtures.stderr.txt').read_text(encoding='utf8');exposure=load('data/metadata/E630_TRAIN_exposure.json');assert exposure['selected_words']==selected and exposure['cohort_loci']==len(common) and exposure['protected_rows_used']==0 and exposure['training_folio_groups']==sorted({r['folio_group'] for rows in membership.values() for r in rows});assert time.monotonic()-start<=p['max_seconds'];dump(out/'independent_shared_selection_route_audit.json',dict(status='pass_independent_shared_TRAIN_selection_and_routes',P1=True,P2=True,P3=True,P4=True,P5=True,selected_words=selected,cohort_loci=len(common),eligible_types=len(ranked),selected_counts=[r for r in ledger if r['word'] in selected],source_routes=certificates,no_selection_or_relation_helper_import=True,no_protected_exposure=True,no_translation_or_language_claim=True));print(dict(status='AUDITED',selected=selected,cohort=len(common),routes=certificates))
