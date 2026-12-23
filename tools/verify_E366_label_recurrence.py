"""Independent raw-literal matcher/support audit; shared unchanged IVTFF parser."""
from pathlib import Path
import sys,re,json,gzip,time,hashlib,collections
sys.path.insert(0,str(Path.cwd()))
from src.corpus.ivtff import parse_ivtff,folio_group
from tools.run_anchor_transcription import select_pages
from tools.research_checkpoint_helpers import check_guard
root=Path.cwd();start=time.perf_counter()
def read(p):return json.loads((root/p).read_text(encoding='utf-8-sig'))
def sha(p):
    with (root/p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def dump(p,v):(root/p).write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
reg=read('data/metadata/E366_preregistration.json')
for p,h in reg['bindings'].items():assert sha(p)==h,p
check_guard('E366_label_recurrence_producer_v1');assert read('results/E366/v1/fixtures.json')==dict(tests=8,failures=0,errors=0)
with gzip.open(root/'results/E366/v1/TRAIN_source_row_ledger.jsonl.gz','rt',encoding='utf-8') as f:saved=[json.loads(line) for line in f]
original=[]
for source,path in reg['sources'].items():
    pages=select_pages((root/path).read_text(encoding='utf-8-sig'),reg['allowed_pages'][source])
    for page in reg['allowed_pages'][source]:
        assert read('data/metadata/folio_split.json')[folio_group(page)]['split']=='train'
        text,pos=pages[page];batch,_=parse_ivtff(text,source,sha(path))
        for r in batch:
            assert r['split']=='train';r['source_line_start']=pos[r['source_line_start']-1];r['source_line_end']=pos[r['source_line_end']-1];original.append(r)
assert saved==original
expected=[]
for r in original:
    literal=re.sub(r'<([^<>]*)>',lambda m:'.' if m.group(1) in ('-','~') else '',r['raw_text']);literal=re.sub(r'\s+','',literal)
    assert literal==r['text_without_comments']
    # Detection oracle uses boundary regex, not production segment comparisons.
    allowed=bool(re.fullmatch('[abcdefghijklmnopqrstuvxyz]+(?:\\.[abcdefghijklmnopqrstuvxyz]+)*',literal)) and not r['flags'] and not r['invalid_locus'] and all(b=='certain' for b in r['boundaries'])
    candidates=[];starts=[0];square=curly=0
    for j,ch in enumerate(literal):
        if ch=='[':square+=1
        elif ch==']':square-=1
        elif ch=='{':curly+=1
        elif ch=='}':curly-=1
        elif ch in '.,' and square==curly==0:starts.append(j+1)
    for kind,pattern in [('oteos',r'(?<![a-z])oteos(?=$|[.,])'),('arar',r'(?<![a-z])arar(?=$|[.,])'),('complete_pair',r'(?<![a-z])oteos[.,]arar(?=$|[.,])')]:
        for m in re.finditer(pattern,literal):
            # Independently find top-level boundary starts; no annotation expansion.
            if m.start() not in starts:continue
            idx=starts.index(m.start())
            stop=starts[idx+1]-1 if idx+1<len(starts) else len(literal)
            token_pattern=kind if kind!='complete_pair' else 'oteos'
            if re.fullmatch(token_pattern,literal[m.start():stop]) is None:continue
            if kind=='complete_pair':
                if idx+1>=len(starts):continue
                stop2=starts[idx+2]-1 if idx+2<len(starts) else len(literal)
                if re.fullmatch('arar',literal[starts[idx+1]:stop2]) is None:continue
            candidates.append((idx,{'oteos':0,'complete_pair':1,'arar':0}[kind],kind))
    for idx,order,kind in sorted(candidates):
        reasons=list(r['flags'])
        if r['strict_tokens'] is None or not r['strict_tokens']:reasons.append('no_plain_strict_tokens')
        if r['invalid_locus']:reasons.append('invalid_locus')
        if any(b!='certain' for b in r['boundaries']):reasons.append('uncertain_boundary')
        expected.append(dict(source_id=r['source_id'],locus_id=r['locus_id'],page=r['page'],physical_group=r['folio_group'],locus_type=r['locus_type'],locator=r['locator'],segment_index=idx,kind=kind,qualified=allowed,reasons=sorted(set(reasons)),literal=literal,raw_text=r['raw_text'],source_line_start=r['source_line_start'],source_line_end=r['source_line_end'],boundaries=r['boundaries'],inline_annotations=r['inline_annotations']))
actual=read('results/E366/v1/all_exact_hits.json');assert expected==actual
index={}
for h in expected:index.setdefault((h['locus_id'],h['segment_index'],h['kind']),{})[h['source_id']]=h
pairs=[]
for key,d in sorted(index.items()):
    a=d.get('ZL');b=d.get('IT');equal=bool(a and b and a['literal']==b['literal']);ok=bool(equal and a['qualified'] and b['qualified'] and a['locus_type']==b['locus_type'])
    pairs.append(dict(locus_id=key[0],segment_index=key[1],kind=key[2],physical_group=(a or b)['physical_group'],corroborated=ok,whole_locus_literal_equal=equal,ZL=a,IT=b))
assert pairs==read('results/E366/v1/all_paired_positions.json')
summary=read('results/E366/v1/summary.json')
for s in ('ZL','IT'):
    for k in ('complete_pair','oteos','arar'):
        hs=[h for h in expected if h['source_id']==s and h['kind']==k];qs=[h for h in hs if h['qualified']]
        assert summary['individual'][s][k]==dict(candidate_hits=len(hs),qualified_hits=len(qs),qualified_groups=sorted({h['physical_group'] for h in qs}),qualified_locus_types=dict(sorted(collections.Counter(h['locus_type'] for h in qs).items())))
for k in ('complete_pair','oteos','arar'):
    ps=[p for p in pairs if p['kind']==k];qs=[p for p in ps if p['corroborated']]
    assert summary['shared'][k]==dict(candidate_positions=len(ps),corroborated_positions=len(qs),corroborated_groups=sorted({p['physical_group'] for p in qs}))
assert any(p['locus_id']=='f71r.2' and p['kind']=='complete_pair' and p['corroborated'] for p in pairs)
pred=dict(G1='PASS',G2='PASS' if len(summary['shared']['complete_pair']['corroborated_groups'])>=2 else 'FAIL',G3='PASS' if len(summary['shared']['arar']['corroborated_groups'])>=2 else 'FAIL',G4='PASS' if len(summary['shared']['oteos']['corroborated_groups'])>=2 else 'FAIL')
old=read('results/E366/v1/predictions.json');assert old['G1']=='PENDING_INDEPENDENT' and all(old[k]==v for k,v in pred.items() if k!='G1')
elapsed=time.perf_counter()-start;assert elapsed<=reg['math_seconds_cap']
dump('results/E366/v1/independent_validation.json',dict(status='pass',selected_rows=len(original),candidate_hits=len(expected),paired_positions=len(pairs),final_predictions=pred,seconds=elapsed,shared_IVTFF_parser_disclosed=True,no_production_matcher_import=True,no_independent_paleography_or_semantics=True,all_sources_unchanged=True))
print(dict(status='pass',selected_rows=len(original),candidate_hits=len(expected),final_predictions=pred,seconds=elapsed))
