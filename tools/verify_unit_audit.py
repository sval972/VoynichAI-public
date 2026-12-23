"""Independent E008 reconstruction using span packing and exact rational contrasts."""
import csv,gzip,json,math,subprocess,sys
from collections import Counter,defaultdict
from datetime import datetime,timezone
from fractions import Fraction
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools.run_development_models import load,sha
from tools.run_unit_audit import check_priors
from src.statistics.spacing import apply_policy
BASE=ROOT/'results/E008/v1'
def close(a,b):assert math.isclose(float(a),float(b),rel_tol=1e-11,abs_tol=1e-12),(a,b)
def readgz(p):
    with gzip.open(BASE/p,'rt',encoding='utf-8') as f:return [json.loads(line) for line in f]
def independent_encode(word,rules):
    events=[]
    for order,r in enumerate(rules):
        spelling=r['spelling']
        for i in range(len(word)-len(spelling)+1):
            if word[i:i+len(spelling)]==spelling:events.append((-len(spelling),order,i,r))
    taken=set();spans=[]
    for _,order,i,r in sorted(events,key=lambda e:e[:3]):
        positions=set(range(i,i+len(r['spelling'])))
        if not positions&taken:
            taken.update(positions);spans.append({'start':i,'end':i+len(r['spelling']),'code':r['code'],'rule_line':r['source_line']})
    assert taken==set(range(len(word)))
    return sorted(spans,key=lambda s:s['start'])
def mean(values):return sum(values,Fraction())/len(values)
def length_contrasts(lengths):
    interior=Fraction(sum(lengths[1:-1]),len(lengths)-2)
    return Fraction(lengths[0])-interior,Fraction(lengths[-1])-interior

def main():
    check_priors();r=load(BASE/'results.json');assert r['status']=='complete'
    for p,h in r['provenance']['hashes'].items():assert sha(p)==h,p
    for p,h in r['artifacts'].items():assert sha(BASE/p)==h,p
    exe=ROOT/r['provenance']['reference_executable_path'];assert sha(exe)==r['provenance']['reference_executable_sha256']
    raw={}
    with (ROOT/'data/processed/loci.jsonl').open(encoding='utf-8') as f:
        for line in f:
            row=json.loads(line)
            if row['split']=='train' and row['source_id'] in ['ZL','IT']:raw[row['source_id'],row['locus_id']]=row
    maps=load(BASE/'mapping_inventory.json');folds=load('data/metadata/E005_development_folds.json')['folds']
    cache={};reference_count=0
    for source,info in maps.items():
        original=(ROOT/info['mapping_file']).read_text('utf-8').splitlines()
        selected=[]
        for num,line in enumerate(original[4:],5):
            if line.strip():
                code,word=line.split()
                if word.isascii() and word.isalpha() and word.islower():selected.append({'code':code,'spelling':word,'source_line':num})
        assert selected==info['scoped_rules'];cache[source]={}
        for prefix,checkkey in [('synthetic','synthetic'),('reference','corpus_unique')]:
            d=BASE/(prefix+'_'+source);words=(d/'input.txt').read_text().splitlines();actual=(d/'output.txt').read_text().splitlines()
            assert len(words)==len(actual)==r['checks'][source][checkkey]['tokens'] and len(set(words))==len(words)
            assert load(d/'process.json')['returncode']==0 and 'no incomplete substitutions' in (d/'stderr.txt').read_text()
            for word,output in zip(words,actual):
                spans=independent_encode(word,selected);units=[s['code'] for s in spans]
                assert ''.join(units)==output
                inverse={rr['code']:rr['spelling'] for rr in selected};assert ''.join(inverse[u] for u in units)==word
                cache[source][word]=(units,spans);reference_count+=1
            if prefix=='synthetic':
                import itertools
                for n in range(1,7):assert all(''.join(t) in set(words) for t in itertools.product('einr',repeat=n))
    eligibility=readgz('eligibility.jsonl.gz');eligible=set();seen=set()
    for row in eligibility:
        source,policy=row['view'].split('|');uid=(row['view'],row['locus_id']);assert uid not in seen;seen.add(uid)
        original=raw[source,row['locus_id']];p=apply_policy(original,policy)
        assert row['split']=='train' and row['eligible']==p['policy_eligible'] and row['exclusions']==p['policy_exclusions']
        assert row['folio_group']==original['folio_group']
        if row['eligible']:eligible.add(uid)
    assert len(eligibility)==3*len(raw)
    converted=readgz('converted_loci.jsonl.gz');assert {(x['view'],x['locus_id']) for x in converted}==eligible and len(converted)==len(eligible)
    expected_loci={};byview=defaultdict(list);token_occurrences=0
    for row in converted:
        source,policy=row['view'].split('|');original=raw[source,row['locus_id']]
        assert row['tokens']==apply_policy(original,policy)['policy_tokens']
        assert row['split']=='train' and row['alphabet']==maps[source]['input_alphabet'] and row['source_sha256']==original['source_sha256']
        assert row['folio_group']==original['folio_group'] and row['fold']==folds[row['folio_group']]
        assert (row['source_line_start'],row['source_line_end'])==(original['source_line_start'],original['source_line_end'])
        assert len(row['units'])==len(row['spans'])==len(row['tokens'])
        for word,units,spans in zip(row['tokens'],row['units'],row['spans']):
            assert (units,spans)==cache[source][word];token_occurrences+=1
        lengths=list(map(len,row['tokens']));unit_lengths=list(map(len,row['units']))
        eva=length_contrasts(lengths);sta=length_contrasts(unit_lengths)
        metrics={'view':row['view'],'locus_id':row['locus_id'],'folio_group':row['folio_group'],'tokens':len(lengths),'codepoints':sum(lengths),'units':sum(unit_lengths)}
        for j,e in enumerate(['first','last']):metrics['eva_'+e]=eva[j];metrics['sta_'+e]=sta[j];metrics['delta_'+e]=sta[j]-eva[j]
        expected_loci[row['view'],row['locus_id']]=metrics;byview[row['view']].append(row)
    with (BASE/'locus_metrics.csv').open() as f:lrows=list(csv.DictReader(f))
    assert len(lrows)==len(expected_loci)
    for row in lrows:
        expected=expected_loci[row['view'],row['locus_id']]
        for k,v in expected.items():
            if isinstance(v,(int,Fraction)):close(row[k],v)
            else:assert row[k]==v
    expected_folios={}
    for name,rows in byview.items():
        ss=r['views'][name];inv=Counter(u for x in rows for us in x['units'] for u in us)
        assert ss['observed_units']==dict(inv)
        assert ss['loci']==len(rows) and ss['folio_groups']==len({x['folio_group'] for x in rows})
        assert ss['tokens']==sum(len(x['tokens']) for x in rows)
        assert ss['codepoints']==sum(sum(map(len,x['tokens'])) for x in rows)
        assert ss['units']==sum(sum(map(len,x['units'])) for x in rows)
        changed=sum(len(a)!=len(b) for x in rows for a,b in zip(x['tokens'],x['units']));assert changed==ss['changed_length_tokens']
        close(ss['changed_length_fraction'],Fraction(changed,ss['tokens']));close(ss['unit_codepoint_ratio'],Fraction(ss['units'],ss['codepoints']))
        mr=[expected_loci[x['view'],x['locus_id']] for x in rows];groups=sorted({x['folio_group'] for x in rows});frows=[]
        for group in groups:
            xx=[x for x in mr if x['folio_group']==group]
            fr={'view':name,'folio_group':group,'fold':folds[group],'loci':len(xx)}
            for field in ['eva_first','eva_last','sta_first','sta_last','delta_first','delta_last']:fr[field]=mean([x[field] for x in xx])
            expected_folios[name,group]=fr;frows.append(fr)
        for weight,xx in [('locus',mr),('folio',frows)]:
            for field,value in ss['contrasts'][weight].items():close(value,mean([x[field] for x in xx]))
        source,policy=name.split('|');old=load('results/E003/v1/results.json')['witnesses'][source]['policies'][policy]['summary']
        close(ss['contrasts']['locus']['eva_first'],old['mean_first_minus_interior'])
        close(ss['contrasts']['locus']['eva_last'],old['mean_last_minus_interior'])
        old=load('results/E007/v1/results.json')['views'][name]['support']
        for key in ['loci','folio_groups','tokens']:assert ss[key]==old[key]
        assert ss['codepoints']==old['characters']
    with (BASE/'folio_metrics.csv').open() as f:frows=list(csv.DictReader(f))
    assert len(frows)==len(expected_folios)
    for row in frows:
        for k,v in expected_folios[row['view'],row['folio_group']].items():
            if isinstance(v,(int,Fraction)):close(row[k],v)
            else:assert row[k]==v
    assert r['views']['IT|strict-v1']==r['views']['IT|uncertain-split-v1']==r['views']['IT|uncertain-join-v1']
    tests=subprocess.run([sys.executable,'-m','unittest','discover','-s','tests','-v'],cwd=ROOT,capture_output=True,text=True);assert tests.returncode==0,tests.stdout+tests.stderr
    output={'status':'pass','verified_at':datetime.now(timezone.utc).isoformat(),'reference_strings_reconstructed':reference_count,'token_occurrences_reconstructed':token_occurrences,
      'loci_reconstructed':len(converted),'folio_rows_reconstructed':len(expected_folios),'result_sha256':sha(BASE/'results.json'),
      'verification_script_sha256':sha('tools/verify_unit_audit.py'),'checks':['E001–E007 provenance/report artifacts preserved',
        'Independent interval packing agrees with every saved reference-converter string','All policy tokens, atomic units and exact source spans reconstructed',
        'All metrics independently reconstructed with rational arithmetic; E003 codepoint means and E007 coverage match',
        'IT policies identical; main holdout rows excluded; all scientific tests pass']}
    if (BASE/'validation.json').exists():
        old=load(BASE/'validation.json')
        for k in ['result_sha256','verification_script_sha256']:assert old[k]==output[k]
        assert sha(BASE/'unit_tests.txt')==old['test_output_sha256'];output['repeat_audit_read_only']=True
    else:
        (BASE/'unit_tests.txt').write_text(tests.stdout+tests.stderr,encoding='utf-8');output['test_output_sha256']=sha(BASE/'unit_tests.txt')
        (BASE/'validation.json').write_text(json.dumps(output,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(output,indent=2))
if __name__=='__main__':main()
