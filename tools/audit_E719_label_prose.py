"""Independent header-first selection and readiness/count reconstruction."""
from pathlib import Path
from datetime import datetime,timezone
from collections import Counter,defaultdict
import sys,json,gzip,re,time
sys.path.insert(0,str(Path.cwd()))
from src.corpus.ivtff import parse_ivtff
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
start=time.perf_counter();out=Path('results/E719/v1');reg=load('data/metadata/E719_preregistration.json')
for n in ('preregistration','code_freeze','output_freeze','audit_code_freeze'):verify_bindings(load('data/metadata/E719_'+n+'.json')['bindings'])
split=load('data/metadata/folio_split.json');page_groups={p:g for g,r in split.items() for p in r['pages']};train={p for p,g in page_groups.items() if split[g]['split']=='train'}
with gzip.open(out/'TRAIN_source_rows.jsonl.gz','rt',encoding='utf8') as f:stored=[json.loads(line) for line in f]
rebuilt=[];selected_pages={};protected_metadata_headers=0
for source,path in [('ZL','data/raw/transcriptions/ZL3b-n.txt'),('IT','data/raw/transcriptions/IT2a-n.txt')]:
    lines=Path(path).read_text(encoding='utf-8-sig').splitlines();blocks=[];active=None;last=None
    for i,line in enumerate(lines[1:],2):
        m=re.match(r'^<(f[^.>]+)>',line)
        if m:
            if active is not None:blocks.append(active)
            page=m[1];assert page in page_groups
            active=dict(page=page,lines=[lines[0],line],positions=[1,i]) if page in train else None
            if active is None:protected_metadata_headers+=1
        elif active is not None:active['lines'].append(line);active['positions'].append(i)
    if active is not None:blocks.append(active)
    selected_pages[source]=[b['page'] for b in blocks]
    for b in blocks:
        rr,_=parse_ivtff('\n'.join(b['lines'])+'\n',source,sha(path))
        for r in rr:
            r['source_line_start']=b['positions'][r['source_line_start']-1];r['source_line_end']=b['positions'][r['source_line_end']-1]
            assert r['split']=='train' and r['page'] in train and r['folio_group']==page_groups[r['page']]
            assert '\n'.join(lines[r['source_line_start']-1:r['source_line_end']])==r['raw_source_lines']
            rebuilt.append(r)
assert stored==rebuilt and len(stored)==5464
L={'L0','La','Lc','Lf','Ln','Lp','Ls','Lt','Lx','Lz'};ready=[]
for r in stored:
    k=r['locus_type'];reasons=[]
    if k not in L|{'P0','P1'}:reasons.append('other_role')
    if r['alphabet'] not in {'Eva-','EvaT'}:reasons.append('unsupported_alphabet')
    if r['invalid_locus'] or r['locator']=='!':reasons.append('invalid_locus')
    if r['locator'] not in '@+*=&~/':reasons.append('undocumented_locator')
    if r['flags']:reasons.append('parser_flags')
    if r['strict_tokens'] in (None,[]):reasons.append('no_strict_tokens')
    if set(r['boundaries'])-{'certain'}:reasons.append('uncertain_boundary')
    allowed=[]
    for comment in r['inline_annotations']:
        if k in L:
            m=re.fullmatch(r'!(\d{1,2}):(\d{2})',comment);valid=bool(m and 1<=int(m[1])<=12 and 0<=int(m[2])<=59 and m[1] in [str(int(m[1])),f'{int(m[1]):02d}'])
        else:valid=comment in ('%','$') or bool(re.fullmatch(r'@[A-Z]=.',comment))
        allowed.append(valid)
    if not all(allowed):reasons.append('unapproved_comment')
    plain=len(reasons)==0
    ready.append(dict(plain=plain,single_token=plain and len(r['strict_tokens'])==1 and not r['boundaries'],reasons=reasons,linked_locator=r['locator'] in '=~&/',nominal_role_only=True))
assert ready==load(out/'readiness.json')
lookup={(r['source_id'],r['locus_id']):i for i,r in enumerate(stored)};assert len(lookup)==len(stored)
pairs=[]
for locus in sorted({r['locus_id'] for r in stored}):
    zi=lookup.get(('ZL',locus));ii=lookup.get(('IT',locus));z=stored[zi] if zi is not None else None;t=stored[ii] if ii is not None else None
    base=z if z is not None else t;both=z is not None and t is not None;same=both and z['locus_type']==t['locus_type']
    if both:assert z['page']==t['page'] and z['folio_group']==t['folio_group']
    plain=both and ready[zi]['plain'] and ready[ii]['plain'];equal=both and z['text_without_comments']==t['text_without_comments'];paired=same and plain and equal
    pairs.append(dict(locus_id=locus,page=base['page'],folio_group=base['folio_group'],source_indices={'ZL':zi,'IT':ii},witness_roles={'ZL':z['locus_type'] if z else None,'IT':t['locus_type'] if t else None},both_present=both,same_role=same,role=z['locus_type'] if same else None,both_plain=plain,exact_full_literal_equal=equal,paired_plain_equal=paired,paired_single=paired and ready[zi]['single_token'] and ready[ii]['single_token']))
assert pairs==load(out/'pairs.json')
prose_pages={r['page'] for r in pairs if r['paired_plain_equal'] and r['role'] in ('P0','P1')}
candidates=[r for r in pairs if r['role'] in ('Lf','Lp') and r['paired_single'] and r['page'] in prose_pages]
assert candidates==load(out/'candidates.json') and len(candidates)==17
assert {r['folio_group'] for r in candidates}=={'f88'} and {r['page'] for r in candidates}=={'f88r','f88v'}
page_counts={}
for page in sorted({r['page'] for r in stored}):
    keys=sorted({r['source_id']+'|'+r['locus_type'] for r in stored if r['page']==page});page_counts[page]={}
    for key in keys:
        indices=[i for i,r in enumerate(stored) if r['page']==page and r['source_id']+'|'+r['locus_type']==key]
        page_counts[page][key]=dict(rows=len(indices),plain=sum(ready[i]['plain'] for i in indices),plain_single=sum(ready[i]['single_token'] for i in indices))
assert page_counts==load(out/'page_role_counts.json')
summary=load(out/'summary.json')
for source in ('ZL','IT'):
    ix=[i for i,r in enumerate(stored) if r['source_id']==source]
    assert summary['per_source'][source]==dict(rows=len(ix),label_rows=sum(stored[i]['locus_type'] in L for i in ix),prose_rows=sum(stored[i]['locus_type'] in ('P0','P1') for i in ix),plain_labels=sum(stored[i]['locus_type'] in L and ready[i]['plain'] for i in ix),plain_prose=sum(stored[i]['locus_type'] in ('P0','P1') and ready[i]['plain'] for i in ix))
assert summary['unique_loci']==len(pairs)==2817 and summary['shared_loci']==sum(r['both_present'] for r in pairs)==2647
assert summary['missing_witness_loci']==sum(not r['both_present'] for r in pairs)==170 and summary['role_mismatches']==0
for role in sorted(L|{'P0','P1'}):
    pp=[r for r in pairs if r['role']==role]
    assert summary['roles'][role]==dict(shared=len(pp),paired_plain_equal=sum(r['paired_plain_equal'] for r in pp),paired_single=sum(r['paired_single'] for r in pp))
assert summary['paired_prose_pages']==sorted(prose_pages) and summary['candidate_labels']==17
assert summary['candidate_pages']==sorted({r['page'] for r in candidates}) and summary['candidate_physical_groups']==['f88']
assert not summary['recurrence_measured'] and not summary['meaning_or_physical_role_verified'] and not summary['independent_witness_truth']
receipt=load(out/'run_receipt.json');assert receipt['all_complete'] and receipt['fixtures']==19 and receipt['TRAIN_rows']==5464 and receipt['protected_page_bodies_parsed']==0
assert time.perf_counter()-start<reg['phase_seconds']
dump(out/'independent_audit.json',dict(all_complete=True,utc=datetime.now(timezone.utc).isoformat(),fixtures=19,TRAIN_rows_rebuilt=5464,all_source_spans_and_parser_fields_identical=True,protected_metadata_headers_skipped=protected_metadata_headers,protected_bodies_parsed=0,unique_loci=2817,paired_loci=2647,missing_witness_loci=170,candidate_labels=17,candidate_pages=['f88r','f88v'],candidate_physical_groups=['f88'],recurrence_measured=False,source_role_or_meaning_certified=False,seconds=time.perf_counter()-start,limits='Independent metadata-first selection/readiness/count code; uses unchanged independently qualified IVTFF parser. Concordance is not independent physical reading or object-role truth; one physical-group candidate set.'))
print(load(out/'independent_audit.json'))
