"""Run the frozen E004b diagnostic, retaining each source and construction separately."""
import argparse,csv,hashlib,json,math,platform,sys,time
from collections import defaultdict
from datetime import datetime,timezone
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from src.statistics.character_entropy import reference_text
from src.statistics.matched_controls import (BASE_SEED,WindowPool,token_lines,occurrence_pools,
    sample_prepared,bijection,expand,decode_expansion,construct,fingerprint,quantile,training_views)

def sha(path):return hashlib.sha256((ROOT/path).read_bytes()).hexdigest()
def load(path):return json.loads((ROOT/path).read_text('utf-8-sig'))
def dump(path,value):path.write_text(json.dumps(value,indent=2)+'\n',encoding='utf-8')
def csv_write(path,rows):
    keys=list(dict.fromkeys(k for row in rows for k in row))
    with path.open('w',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=keys);w.writeheader();w.writerows(rows)

def check_priors():
    paths=[]
    for p in ['results/E002_training_baselines.json','results/E003/v1/results.json','results/E004a/v1/results.json']:
        result=load(p)
        for name,h in result['provenance']['hashes'].items():assert sha(name)==h,name
        paths.append(p)
    validation=load('results/research_session_validation.json')
    for p,h in validation['result_hashes'].items():assert sha(p)==h,p
    return paths

def sources():
    rows=[]
    with (ROOT/'data/processed/loci.jsonl').open(encoding='utf-8') as f:
        for line in f:
            row=json.loads(line)
            if row['split']=='train' and row['source_id'] in ['ZL','IT']:rows.append(row)
    views,eligibility=training_views(rows);available=load('data/metadata/E004b_availability.json')['sources']
    result=[]
    for name,items in sorted(views.items()):
        assert len(items)==available[name]['segments']
        result.append({'id':name,'kind':'voynich_train','segments':[' '.join(t) for _,t in items],
            'locus_ids':[key for key,_ in items],'source_paths':['data/processed/loci.jsonl']})
    for manifest in ['data/metadata/comparison_selected_manifest.json','data/metadata/historical_extension_manifest.json']:
        for item in load(manifest)['files']:
            assert sha(item['local_path'])==item['sha256']
            if not item['repository_path'].startswith('Corpora/Historical_texts/'):continue
            name=item['repository_path'].split('/')[-1]
            result.append({'id':name,'kind':'historical','segments':[reference_text((ROOT/item['local_path']).read_bytes())],
                'source_paths':[item['local_path']],'supplementary':name.startswith('Necrologium')})
    for source in list(result):
        if source['kind']!='historical':continue
        expanded,marker=expand(source['segments'])
        assert decode_expansion(expanded,marker)==source['segments']
        result.append({'id':source['id']+'|expanded','kind':'reversible_expansion','base_source':source['id'],
            'segments':expanded,'marker_codepoint':f'U+{ord(marker):X}','round_trip_pass':True,'source_paths':source['source_paths']})
    template=next(s for s in result if s['id']=='ZL|strict-v1')
    for kind in ['iid','markov','copy_mutate']:
        for seed in [20260927,20260928,20260929]:
            lines=construct(token_lines(template['segments']),kind,seed)
            result.append({'id':f'{kind}|{seed}','kind':'conditional_synthetic','model':kind,'seed':seed,
                'base_source':template['id'],'segments':[' '.join(t) for t in lines],
                'template_locus_ids':template['locus_ids'],'source_paths':template['source_paths']})
    assert len(result)==27
    return result,eligibility

def prepared(segments):
    lines=token_lines(segments)
    return WindowPool(segments),occurrence_pools(lines),[t for line in lines for t in line]

def summary(rows):
    groups=defaultdict(list)
    for r in rows:groups[r['panel'],r['budget']].append(r)
    output=[]
    for (panel,budget),samples in groups.items():
        values={}
        for key in samples[0]:
            if key in ['source','replicate','panel','budget']:continue
            nums=[s[key] for s in samples]
            values[key]={'mean':math.fsum(nums)/len(nums),'resampling_2.5_97.5':[quantile(nums,.025),quantile(nums,.975)]}
        output.append({'panel':panel,'budget':budget,'replicates':len(samples),'metrics':values})
    return output

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--output',default='results/E004b/v1');args=ap.parse_args()
    output=(ROOT/args.output).resolve()
    if not output.is_relative_to(ROOT):raise ValueError('Outputs must stay inside VoynichAI')
    if output.exists() and any(output.iterdir()):raise FileExistsError('Preserve completed and partial runs; choose new directory')
    started=time.perf_counter();prior_paths=check_priors()
    all_sources,eligibility=sources();output.mkdir(parents=True,exist_ok=True)
    paths=prior_paths+['data/processed/loci.jsonl','data/metadata/folio_split.json',
      'data/metadata/E004b_availability.json','data/metadata/comparison_selected_manifest.json',
      'data/metadata/historical_extension_manifest.json','experiments/E004b_matched_controls_protocol_v1.md',
      'literature/notes/E004b_control_audit.md','src/corpus/ivtff.py','src/statistics/spacing.py',
      'src/statistics/character_entropy.py','src/statistics/matched_controls.py','tools/run_matched_controls.py',
      'tests/test_matched_controls.py']
    paths+=sorted(set(p for s in all_sources for p in s['source_paths']))
    provenance={'created_at':datetime.now(timezone.utc).isoformat(),'python':platform.python_version(),
        'base_seed':BASE_SEED,'replicates':128,'command':f'python tools/run_matched_controls.py --output {args.output}',
        'hashes':{p:sha(p) for p in dict.fromkeys(paths)}}
    dump(output/'provenance.json',provenance);csv_write(output/'eligibility.csv',eligibility)
    results={};all_rows=[];invariants={}
    for n,source in enumerate(all_sources,1):
        segments=source['segments'];namespace=fingerprint(segments)
        wp,pools,tokens=prepared(segments)
        relabeled=prepared(bijection(segments)) if source['kind']=='historical' else None
        records=[];max_delta=0
        for replicate in range(128):
            samples=sample_prepared(wp,pools,tokens,namespace,replicate)
            if relabeled:
                control=sample_prepared(*relabeled,namespace,replicate)
                for a,b in zip(samples,control):
                    assert a.keys()==b.keys()
                    for key,value in a.items():
                        if isinstance(value,(int,float)):
                            difference=abs(value-b[key]);max_delta=max(max_delta,difference)
                            assert difference<1e-12,(source['id'],key)
                        else:assert value==b[key]
            records.extend({'source':source['id'],'replicate':replicate,**r} for r in samples)
        if relabeled:invariants[source['id']]={'bijection_pass':True,'max_absolute_difference':max_delta}
        metadata={k:v for k,v in source.items() if k not in ['segments','locus_ids','template_locus_ids']}
        metadata.update({'segments_sha256':namespace,'segments':len(segments),'segments_with_32_window':len(wp.segments),
            'eligible_window_positions':wp.size,'tokens':len(tokens),'within_token_occurrences':[len(p) for p in pools]})
        if 'locus_ids' in source:metadata['locus_ids']=source['locus_ids']
        results[source['id']]={'metadata':metadata,'summaries':summary(records)};all_rows.extend(records)
        dump(output/'progress.json',{'completed_sources':n,'total_sources':len(all_sources),'elapsed_seconds':time.perf_counter()-started})
        print(f"Completed {n}/27: {source['id']}",flush=True)
        if time.perf_counter()-started>300 and n<len(all_sources):
            csv_write(output/'samples_partial.csv',all_rows);dump(output/'summaries_partial.json',results)
            raise RuntimeError('Prospective CPU limit reached; partial results preserved')
    comparisons=[]
    for h,hist in results.items():
        if hist['metadata']['kind']!='historical':continue
        for v,vm in results.items():
            if vm['metadata']['kind']!='voynich_train':continue
            for hs,vs in zip(hist['summaries'],vm['summaries']):
                assert (hs['panel'],hs['budget'])==(vs['panel'],vs['budget'])
                if hs['panel']=='tokens':continue
                comparisons.append({'historical':h,'voynich':v,'panel':hs['panel'],'budget':hs['budget'],
                    **{m:hs['metrics'][m]['mean']-vs['metrics'][m]['mean'] for m in ['h2_difference','h2_paired_context']}})
    ranges={}
    for kind in ['iid','markov','copy_mutate']:
        chosen=[r for r in results.values() if r['metadata'].get('model')==kind]
        ranges[kind]=[{'panel':s['panel'],'budget':s['budget'],'mean_ranges_across_three_realizations':
            {m:[min(r['summaries'][i]['metrics'][m]['mean'] for r in chosen),max(r['summaries'][i]['metrics'][m]['mean'] for r in chosen)] for m in s['metrics']}}
            for i,s in enumerate(chosen[0]['summaries'])]
    csv_write(output/'samples.csv',all_rows);csv_write(output/'historical_minus_voynich.csv',comparisons)
    result={'provenance':provenance,'sources':results,'bijection_controls':invariants,'synthetic_mean_ranges':ranges,
       'elapsed_seconds':time.perf_counter()-started,'status':'complete',
       'limits':['Conditional resampling ranges are not population confidence intervals.',
          'Equal occurrence counts do not imply equal independent information or equal glyph units.',
          'Historical representations and native witnesses are correlated; synthetic models fit train.',
          'No held-out validation, historical mechanism identification, p-values or translation.'],
       'artifacts':{p:sha((output/p).relative_to(ROOT)) for p in ['samples.csv','eligibility.csv','historical_minus_voynich.csv','provenance.json']}}
    dump(output/'results.json',result)
    print(json.dumps({'status':'complete','seconds':result['elapsed_seconds'],'source_views':len(results),'replicate_rows':len(all_rows)}))

if __name__=='__main__':main()
