"""Independently reconstruct E007 support arithmetic from its saved row inventories."""
import csv,gzip,itertools,json,subprocess,sys
from collections import defaultdict
from datetime import datetime,timezone
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools.run_metadata_audit import check_priors
from tools.run_development_models import load,sha
from src.statistics.spacing import apply_policy
BASE=ROOT/'results/E007/v1'
FIELDS=('H','C','L','I');AXES=('H','L','I')
LEVELS={'H':'12345','C':'12345XZ','L':'AB','I':'ABCHPSTZ'}
def rows(name):
    with gzip.open(BASE/name,'rt',encoding='utf-8') as f:return [json.loads(line) for line in f]
def key(r):return (r.get('source',r.get('source_id')),r['locus_id'],r.get('transcriber'))
def support(rs):
    return {'loci':len(rs),'pages':len(set(r['page'] for r in rs)),
      'folio_groups':len(set(r['folio_group'] for r in rs)),'groups':sorted(set(r['folio_group'] for r in rs)),
      'fold_groups':{str(i):sorted(set(r['folio_group'] for r in rs if r['fold']==i)) for i in range(5)},
      'tokens':sum(r.get('tokens',0) for r in rs),'characters':sum(r.get('characters',0) for r in rs)}
def check_coverage(rs,cv):
    assert set(cv)==set(FIELDS)
    for f in FIELDS:
        assert set(cv[f]['codes'])==set(r['codes'][f] for r in rs)
        for code,v in cv[f]['codes'].items():assert v==support([r for r in rs if r['codes'][f]==code])
        assert set(cv[f]['states'])=={'known','missing','unset','undocumented'}
        for state,v in cv[f]['states'].items():assert v==support([r for r in rs if r['states'][f]==state])

def main():
    check_priors();result=load(BASE/'results.json')
    for p,h in result['provenance']['hashes'].items():assert sha(p)==h,p
    for p,h in result['artifacts'].items():assert sha(BASE/p)==h,p
    folds=load('data/metadata/E005_development_folds.json')['folds'];split=load('data/metadata/folio_split.json')
    assert all(split[g]['split']=='train' for g in folds)
    raw={}
    with (ROOT/'data/processed/loci.jsonl').open(encoding='utf-8') as f:
        for line in f:
            r=json.loads(line)
            if r['split']=='train':raw[key(r)]=r
    meta=rows('metadata_loci.jsonl.gz');idx={key(r):r for r in meta};assert len(idx)==len(meta)==result['metadata_loci'] and set(idx)==set(raw)
    by_source=defaultdict(list)
    for r in meta:
        original=raw[key(r)];assert r['split']=='train' and r['fold']==folds[r['folio_group']]
        assert r['source_sha256']==original['source_sha256']
        assert r['page_variables']==original['page_variables'] and r['effective_variables']==original['effective_variables']
        for f in FIELDS:
            eff=r['effective_variables'];pv=r['page_variables']
            if f in eff:code=eff[f] if eff[f] in LEVELS[f] else '<undocumented:'+eff[f]+'>';state='known' if eff[f] in LEVELS[f] else 'undocumented'
            else:state='unset' if f in pv or r['origins'][f]!='absent' else 'missing';code='<'+state+'>'
            assert (code,state)==(r['codes'][f],r['states'][f])
        by_source[r['source']].append(r)
    source_data=load(BASE/'source_coverage.json')
    for s,rs in by_source.items():
        assert source_data[s]['support']==support(rs)==result['source_counts'][s];check_coverage(rs,source_data[s]['coverage'])
        expected=[]
        for level in ['page','folio_group']:
            for value in sorted(set(r[level] for r in rs)):
                rr=[r for r in rs if r[level]==value]
                for f in FIELDS:
                    codes=sorted(set(r['codes'][f] for r in rr))
                    if len(codes)>1:expected.append({'level':level,'id':value,'field':f,'codes':codes,'loci':len(rr)})
        assert expected==source_data[s]['mixed']
    # Actual sources have no training text tags: independently check the original parser's raw text.
    changes=load(BASE/'annotation_changes.json');assert len(changes)==result['annotation_changes']
    if not changes:assert not any('<@' in r['raw_text'] for r in raw.values())
    eligible=rows('eligibility_loci.jsonl.gz');by_view=defaultdict(list);seen=set()
    for r in eligible:
        uid=(r['view'],key(r));assert uid not in seen;seen.add(uid)
        source,policy=r['view'].split('|');assert source==r['source']
        for k,v in idx[key(r)].items():assert r[k]==v
        p=apply_policy(raw[key(r)],policy);assert r['eligible']==p['policy_eligible'] and r['exclusions']==p['policy_exclusions']
        assert r['tokens']==(len(p['policy_tokens']) if r['eligible'] else 0)
        assert r['characters']==(sum(map(len,p['policy_tokens'])) if r['eligible'] else 0)
        if r['eligible']:by_view[r['view']].append(r)
    assert len(eligible)==3*sum(len(by_source[s]) for s in ['ZL','IT'])
    detail={};csv_expected=[];comparisons_checked=0
    for name,rs in by_view.items():
        data=load(BASE/(name.replace('|','_')+'.json'));detail[name]=data
        assert data['support']==support(rs)==result['views'][name]['support'];check_coverage(rs,data['coverage'])
        expected_keys=set(itertools.product(*(sorted(set(LEVELS[f])|set(r['codes'][f] for r in rs)) for f in AXES)))
        actual_keys=[tuple(c[f] for f in AXES) for c in data['cells']];assert len(actual_keys)==len(set(actual_keys)) and set(actual_keys)==expected_keys
        for c in data['cells']:
            selected=[r for r in rs if all(r['codes'][f]==c[f] for f in AXES)]
            assert {k:v for k,v in c.items() if k not in AXES}==support(selected)
        assert result['views'][name]['cells']==len(data['cells'])
        assert result['views'][name]['nonempty_cells']==sum(c['loci']>0 for c in data['cells'])
        expected_ids=set()
        for varied in AXES:
            fixed=[f for f in AXES if f!=varied]
            for values in itertools.product(*(LEVELS[f] for f in fixed)):
                for a,b in itertools.combinations(LEVELS[varied],2):expected_ids.add(varied+':'+a+'-'+b+'|'+','.join(f+'='+v for f,v in zip(fixed,values)))
        assert len(data['comparisons'])==480 and set(c['comparison_id'] for c in data['comparisons'])==expected_ids
        for c in data['comparisons']:
            arms=[]
            for label in [c['left'],c['right']]:
                arms.append([r for r in rs if r['codes'][c['varied']]==label and all(r['codes'][f]==v for f,v in c['fixed'].items())])
            overlap=set(r['folio_group'] for r in arms[0])&set(r['folio_group'] for r in arms[1]);assert c['shared_groups_removed']==sorted(overlap)
            passed=True
            for rr,side in zip(arms,['left_support','right_support']):
                rr=[r for r in rr if r['folio_group'] not in overlap];gs=sorted(set(r['folio_group'] for r in rr))
                fc={str(i):len(set(r['folio_group'] for r in rr if r['fold']==i)) for i in range(5)};nf=sum(n>0 for n in fc.values())
                assert c[side]=={'groups':gs,'folio_groups':len(gs),'fold_group_counts':fc,'represented_folds':nf}
                passed=passed and len(gs)>=5 and nf>=3
            assert c['passes_gate']==passed;comparisons_checked+=1
            csv_expected.append({'view':name,'comparison_id':c['comparison_id'],'passes_gate':str(passed),'left_groups':str(c['left_support']['folio_groups']),
              'right_groups':str(c['right_support']['folio_groups']),'left_folds':str(c['left_support']['represented_folds']),
              'right_folds':str(c['right_support']['represented_folds']),'shared_groups_removed':str(len(overlap))})
        assert result['views'][name]['passing_comparisons']==[c for c in data['comparisons'] if c['passes_gate']]
        # Check registered E005/E006 model evaluation coverage totals, without reading token losses.
        prior=load('results/E006/v1/results.json')['views'][name]['prediction']['M2P']
        for k in ['folio_groups','tokens','characters']:assert data['support'][k]==prior[k]
    with (BASE/'comparison_support.csv').open() as f:actual=list(csv.DictReader(f))
    sortkey=lambda r:(r['view'],r['comparison_id'])
    assert sorted(actual,key=sortkey)==sorted(csv_expected,key=sortkey)
    assert detail['IT|strict-v1']==detail['IT|uncertain-split-v1']==detail['IT|uncertain-join-v1']
    # Reconstruct all pairwise denominators and every saved agreement row.
    page_saved=rows('page_agreement.jsonl.gz');locus_saved=rows('locus_agreement.jsonl.gz');pi={};li={}
    for r in page_saved:pi[r['left_source'],r['right_source'],r['field'],r['page']]=r
    for r in locus_saved:li[r['left_source'],r['right_source'],r['field'],r['locus_id']]=r
    assert len(pi)==len(page_saved) and len(li)==len(locus_saved)
    expected_summary=[];pn=ln=0
    for a,b in itertools.combinations(sorted(by_source),2):
        aa={r['locus_id']:r for r in by_source[a]};bb={r['locus_id']:r for r in by_source[b]}
        ap=defaultdict(list);bp=defaultdict(list)
        for r in aa.values():ap[r['page']].append(r)
        for r in bb.values():bp[r['page']].append(r)
        for f in FIELDS:
            nd=ns=nl=0
            for p in ap.keys()&bp.keys():
                av=ap[p][0]['page_variables'].get(f,'<missing>');bv=bp[p][0]['page_variables'].get(f,'<missing>')
                aset=sorted(set(r['codes'][f] for r in ap[p]));bset=sorted(set(r['codes'][f] for r in bp[p]))
                assert pi[a,b,f,p]=={'left_source':a,'right_source':b,'field':f,'page':p,'left_declaration':av,'right_declaration':bv,
                  'declaration_equal':av==bv,'left_effective_set':aset,'right_effective_set':bset,'effective_set_equal':aset==bset}
                pn+=1;nd+=av!=bv;ns+=aset!=bset
            for l in aa.keys()&bb.keys():
                av=aa[l]['codes'][f];bv=bb[l]['codes'][f]
                assert li[a,b,f,l]=={'left_source':a,'right_source':b,'field':f,'locus_id':l,'left_code':av,'right_code':bv,'equal':av==bv}
                ln+=1;nl+=av!=bv
            expected_summary.append({'left_source':a,'right_source':b,'field':f,'shared_pages':len(ap.keys()&bp.keys()),'shared_loci':len(aa.keys()&bb.keys()),
              'page_declaration_disagreements':nd,'page_effective_set_disagreements':ns,'shared_locus_disagreements':nl})
    assert pn==len(pi) and ln==len(li) and expected_summary==result['agreement']
    with (BASE/'witness_agreement.csv').open() as f:assert list(csv.DictReader(f))==[{k:str(v) for k,v in r.items()} for r in expected_summary]
    tests=subprocess.run([sys.executable,'-m','unittest','discover','-s','tests','-v'],cwd=ROOT,capture_output=True,text=True)
    assert tests.returncode==0,tests.stdout+tests.stderr
    output={'status':'pass','verified_at':datetime.now(timezone.utc).isoformat(),'metadata_records':len(meta),'eligibility_records':len(eligible),
      'comparisons_reconstructed':comparisons_checked,'page_field_pairs_reconstructed':pn,'locus_field_pairs_reconstructed':ln,
      'checks':['Earlier provenance and report manifests intact','Raw metadata replay matches preserved parser dictionaries',
        'All source coverage, mixed groups, eligibility, unknown states, cells and fold support reconstructed',
        'Every comparison independently reconstructed from saved loci after shared-folio removal',
        'All pairwise agreement records and denominators reconstructed','E006 coverage totals match; IT views identical','Scientific tests pass; main holdouts excluded'],
      'result_sha256':sha(BASE/'results.json'),'verification_script_sha256':sha('tools/verify_metadata_audit.py')}
    if (BASE/'validation.json').exists():
        prior=load(BASE/'validation.json')
        for k in ['result_sha256','verification_script_sha256']:assert prior[k]==output[k]
        assert sha(BASE/'unit_tests.txt')==prior['test_output_sha256'];output['repeat_audit_read_only']=True
    else:
        (BASE/'unit_tests.txt').write_text(tests.stdout+tests.stderr,encoding='utf-8');output['test_output_sha256']=sha(BASE/'unit_tests.txt')
        (BASE/'validation.json').write_text(json.dumps(output,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(output,indent=2))
if __name__=='__main__':main()
