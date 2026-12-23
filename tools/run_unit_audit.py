"""Execute E008's prospective atomic-unit and matched length audit."""
import argparse,gzip,hashlib,itertools,json,math,platform,random,subprocess,sys,time,traceback
from collections import Counter,defaultdict
from datetime import datetime,timezone
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from src.corpus.atomic_units import UnitMap
from src.statistics.spacing import POLICIES,apply_policy
from tools.run_development_models import load,sha,dump,csv_write,json_line
from tools.run_metadata_audit import check_priors as older

RULES={'ZL':'STA-Eva_def.bit','IT':'STA-EvaT_def.bit'}
def check_priors():
    older();r=load('results/E007/v1/results.json')
    for p,h in r['provenance']['hashes'].items():assert sha(p)==h,p
    for p,h in r['artifacts'].items():assert sha('results/E007/v1/'+p)==h,p
    for p,h in load('results/E007/report_artifact_manifest.json')['hashes'].items():assert sha(p)==h,p

def ref_check(words,mapping,rule_path,exe,out):
    out.mkdir();text='\n'.join(words)+'\n';(out/'input.txt').write_text(text,encoding='ascii')
    command=[str(exe),'-2','-w1','-f',str(rule_path)]
    cp=subprocess.run(command,input=text,text=True,capture_output=True,cwd=out,timeout=45)
    (out/'output.txt').write_text(cp.stdout,encoding='ascii');(out/'stderr.txt').write_text(cp.stderr,encoding='utf-8')
    dump(out/'process.json',{'command':command,'returncode':cp.returncode,'tokens':len(words)})
    if cp.returncode!=0:raise RuntimeError('Reference converter failed: '+cp.stderr)
    actual=cp.stdout.splitlines();assert len(actual)==len(words)
    if 'no incomplete substitutions' not in cp.stderr:raise AssertionError('Reference reports incomplete conversion')
    mismatches=[]
    for word,serialized in zip(words,actual):
        units,spans=mapping.encode(word)
        if ''.join(units)!=serialized:mismatches.append({'token':word,'ours':units,'reference':serialized})
        assert mapping.decode(units)==word and mapping.unpack(serialized)==units
        assert spans[0]['start']==0 and spans[-1]['end']==len(word)
        assert all(a['end']==b['start'] for a,b in zip(spans,spans[1:]))
        assert all(word[p['start']:p['end']]==mapping.inverse[p['code']] for p in spans)
    if mismatches:dump(out/'mismatches.json',mismatches);raise AssertionError('Reference mismatch')
    return {'tokens':len(words),'reference_equal':True,'roundtrip_equal':True}

def synthetic(mapping):
    words=set(r.spelling for r in mapping.rules)
    words.update(''.join(t) for n in range(1,7) for t in itertools.product('einr',repeat=n))
    words.update(['iiiiir','eeeeeb','cphh','ckhhh','oh','chshcth','iiiiniiiir'])
    rng=random.Random(202609191);alphabet=sorted(r.spelling for r in mapping.rules if len(r.spelling)==1)
    for _ in range(1000):words.add(''.join(rng.choice(alphabet) for _ in range(rng.randint(1,30))))
    return sorted(words)

def contrasts(lengths):return lengths[0]-math.fsum(lengths[1:-1])/(len(lengths)-2),lengths[-1]-math.fsum(lengths[1:-1])/(len(lengths)-2)

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--output',default='results/E008/v1');args=ap.parse_args()
    out=(ROOT/args.output).resolve()
    if not out.is_relative_to(ROOT):raise ValueError('Keep outputs inside project')
    if out.exists():raise FileExistsError('Preserve prior/partial runs')
    check_priors();start=time.perf_counter();out.mkdir(parents=True)
    try:
        manifest=load('data/metadata/E008_documentary_sources.json')
        for item in manifest['files']:assert sha(item['path'])==item['sha256']
        paths=['data/processed/loci.jsonl','data/metadata/folio_split.json','data/metadata/E005_development_folds.json',
          'data/metadata/E008_documentary_sources.json','experiments/E008_units_protocol_v1.md','literature/notes/E008_source_audit.md',
          'src/corpus/atomic_units.py','tests/test_atomic_units.py','tools/run_unit_audit.py',
          'logs/setup_scripts/build_E008_reference.cmd','src/statistics/spacing.py','results/E007/report_artifact_manifest.json']
        paths += [i['path'] for i in manifest['files']]
        build=ROOT/'tmp'/('E008_build_'+hashlib.sha256(args.output.encode()).hexdigest()[:12]);build.mkdir(exist_ok=False)
        cp=subprocess.run(['cmd.exe','/d','/c',str(ROOT/'logs/setup_scripts/build_E008_reference.cmd')],cwd=build,capture_output=True,text=True,timeout=60)
        (out/'reference_build.txt').write_text(cp.stdout+cp.stderr,encoding='utf-8');assert cp.returncode==0
        exe=build/'bitrans.exe';assert exe.exists()
        maps={s:UnitMap.read(ROOT/'data/raw/E008_sources'/file) for s,file in RULES.items()}
        mapinfo={s:{'input_alphabet':m.alphabet,'target':'STA1 detailed','all_rules':len(m.all_rules),'scoped_rules':[r.__dict__ for r in m.rules],
          'mapping_file':str(Path('data/raw/E008_sources')/RULES[s]),'source_sha256':sha(Path('data/raw/E008_sources')/RULES[s])} for s,m in maps.items()}
        dump(out/'mapping_inventory.json',mapinfo);checks={}
        for s,m in maps.items():checks[s]={'synthetic':ref_check(synthetic(m),m,ROOT/'data/raw/E008_sources'/RULES[s],exe,out/('synthetic_'+s))}
        raw=[]
        with (ROOT/'data/processed/loci.jsonl').open(encoding='utf-8') as f:
            for line in f:
                r=json.loads(line)
                if r['split']=='train' and r['source_id'] in RULES:raw.append(r)
        selected={};eligibility=[];unique=defaultdict(set)
        for s in RULES:
            for policy in POLICIES:
                name=s+'|'+policy;selected[name]=[]
                for r in raw:
                    if r['source_id']!=s:continue
                    assert r['alphabet']==maps[s].alphabet
                    p=apply_policy(r,policy)
                    eligibility.append({'source':s,'view':name,'locus_id':r['locus_id'],'folio_group':r['folio_group'],'split':'train',
                      'eligible':p['policy_eligible'],'exclusions':p['policy_exclusions']})
                    if p['policy_eligible']:selected[name].append(p);unique[s].update(p['policy_tokens'])
        for s,m in maps.items():checks[s]['corpus_unique']=ref_check(sorted(unique[s]),m,ROOT/'data/raw/E008_sources'/RULES[s],exe,out/('reference_'+s))
        dump(out/'conversion_checks.json',checks)
        with gzip.open(out/'eligibility.jsonl.gz','wt',encoding='utf-8') as f:
            for r in eligibility:json_line(f,r)
        cache={s:{t:maps[s].encode(t) for t in unique[s]} for s in maps}
        locus_rows=[];folio_rows=[];summary={};folds=load('data/metadata/E005_development_folds.json')['folds']
        with gzip.open(out/'converted_loci.jsonl.gz','wt',encoding='utf-8',compresslevel=6) as f:
            for name,rs in selected.items():
                s,policy=name.split('|');inventory=Counter();nt=nc=nu=changed=0;vv=[]
                for r in rs:
                    tokens=r['policy_tokens'];conversions=[cache[s][t] for t in tokens];units=[x[0] for x in conversions]
                    lengths=[len(t) for t in tokens];ulengths=list(map(len,units));eva=contrasts(lengths);sta=contrasts(ulengths)
                    nt+=len(tokens);nc+=sum(lengths);nu+=sum(ulengths);changed+=sum(a!=b for a,b in zip(lengths,ulengths))
                    inventory.update(u for uu in units for u in uu)
                    json_line(f,{'view':name,'source':s,'source_sha256':r['source_sha256'],'alphabet':r['alphabet'],'split':'train',
                      'locus_id':r['locus_id'],'folio_group':r['folio_group'],'fold':folds[r['folio_group']],
                      'source_line_start':r['source_line_start'],'source_line_end':r['source_line_end'],
                      'tokens':tokens,'units':units,'spans':[x[1] for x in conversions],'span_coordinates':'policy-normalized token codepoint offsets'})
                    row={'view':name,'locus_id':r['locus_id'],'folio_group':r['folio_group'],'tokens':len(tokens),'codepoints':sum(lengths),'units':sum(ulengths)}
                    for i,endpoint in enumerate(['first','last']):
                        row['eva_'+endpoint]=eva[i];row['sta_'+endpoint]=sta[i];row['delta_'+endpoint]=sta[i]-eva[i]
                    vv.append(row);locus_rows.append(row)
                frows=[]
                for group in sorted({r['folio_group'] for r in rs}):
                    xx=[r for r in vv if r['folio_group']==group]
                    row={'view':name,'folio_group':group,'fold':folds[group],'loci':len(xx)}
                    for field in ['eva_first','eva_last','sta_first','sta_last','delta_first','delta_last']:row[field]=math.fsum(x[field] for x in xx)/len(xx)
                    frows.append(row);folio_rows.append(row)
                stats={}
                for weighting,xx in [('locus',vv),('folio',frows)]:
                    stats[weighting]={field:math.fsum(x[field] for x in xx)/len(xx) for field in ['eva_first','eva_last','sta_first','sta_last','delta_first','delta_last']}
                summary[name]={'loci':len(rs),'folio_groups':len(frows),'tokens':nt,'codepoints':nc,'units':nu,
                  'unit_codepoint_ratio':nu/nc,'changed_length_tokens':changed,'changed_length_fraction':changed/nt,
                  'observed_units':dict(sorted(inventory.items())),'contrasts':stats}
                prior=load('results/E007/v1/results.json')['views'][name]['support']
                assert (len(rs),len(frows),nt,nc)==tuple(prior[k] for k in ['loci','folio_groups','tokens','characters'])
        csv_write(out/'locus_metrics.csv',locus_rows);csv_write(out/'folio_metrics.csv',folio_rows)
        assert summary['IT|strict-v1']==summary['IT|uncertain-split-v1']==summary['IT|uncertain-join-v1']
        result={'status':'complete','provenance':{'created_at':datetime.now(timezone.utc).isoformat(),'python':platform.python_version(),
          'hashes':{p:sha(p) for p in paths},'reference_executable_path':exe.relative_to(ROOT).as_posix(),'reference_executable_sha256':sha(exe),
          'command':'python tools/run_unit_audit.py --output '+args.output,'main_holdout_used':False,'synthetic_seed':202609191},
          'views':summary,'checks':checks,'elapsed_seconds':time.perf_counter()-start,
          'artifacts':{p.relative_to(out).as_posix():sha(p) for p in out.rglob('*') if p.is_file()}}
        dump(out/'results.json',result)
        print(json.dumps({'seconds':result['elapsed_seconds'],'checks':checks,'contrasts':{n:v['contrasts'] for n,v in summary.items()}},indent=2))
    except Exception:
        dump(out/'failure.json',{'status':'failed_stop_interpretation','traceback':traceback.format_exc()});raise
if __name__=='__main__':main()
