"""Execute frozen E003 spacing sensitivities on training folios, without E002 mutation."""
import argparse
from collections import Counter
from datetime import datetime,timezone
import csv
import hashlib
import json
from pathlib import Path
import platform
import random
import sys
import time

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from src.statistics.spacing import POLICIES,apply_policy,measurement,summarize,paired_difference


def digest(path):return hashlib.sha256((ROOT/path).read_bytes()).hexdigest()
def dump(path,value):path.write_text(json.dumps(value,indent=2)+'\n',encoding='utf-8')
def write_csv(path,records):
    if not records: return
    with path.open('w',newline='',encoding='utf-8') as handle:
        writer=csv.DictWriter(handle,fieldnames=list(records[0]))
        writer.writeheader();writer.writerows(records)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',default='results/E003/v1')
    args=parser.parse_args()
    output=(ROOT/args.output).resolve()
    if not output.is_relative_to(ROOT):raise ValueError('Outputs must stay inside VoynichAI')
    if output.exists() and any(output.iterdir()):raise FileExistsError('Preserve run artifacts; choose a new output directory')
    start=time.perf_counter()
    e002=json.loads((ROOT/'results/E002_training_baselines.json').read_text('utf-8'))
    for path,sha in e002['provenance']['hashes'].items():
        if digest(path)!=sha:raise ValueError(f'E002 input changed: {path}')
    paths=['data/processed/loci.jsonl','data/metadata/folio_split.json','src/corpus/ivtff.py',
           'src/statistics/baselines.py','src/statistics/spacing.py','tools/run_spacing.py',
           'experiments/E003_representation_protocol_v0.2.md','results/E002_training_baselines.json','tests/test_spacing.py']
    result={'provenance':{'created_at':datetime.now(timezone.utc).isoformat(),'python':platform.python_version(),
             'command':f'python tools/run_spacing.py --output {args.output}','split':'train',
             'hashes':{p:digest(p) for p in paths}},'witnesses':{},'cross_witness':{}}
    rows=[]
    with (ROOT/'data/processed/loci.jsonl').open(encoding='utf-8') as handle:
        for line in handle:
            r=json.loads(line)
            if r['split']=='train' and r['source_id'] in {'ZL','IT'}:rows.append(r)
    views={}
    line_records=[];delta_records=[];eligibility=[]
    for source in ['ZL','IT']:
        selected=[r for r in rows if r['source_id']==source]
        views[source]={}
        wr={'policies':{}}
        for policy in POLICIES:
            transformed=[apply_policy(r,policy) for r in selected]
            eligible=[r for r in transformed if r['policy_eligible']]
            views[source][policy]=eligible
            wr['policies'][policy]={'summary':summarize(eligible),
                'coverage':{'train_loci':len(selected),'excluded':len(selected)-len(eligible),
                    'overlapping_exclusions':dict(Counter(x for r in transformed for x in r['policy_exclusions']))},
                'metadata_support':dict(Counter('|'.join(r['effective_variables'].get(k,'unknown') for k in ['L','H','I']) for r in eligible)),
                'paragraph_end_marker_strata':{label:summarize([r for r in eligible if r['paragraph_end']==value]) for label,value in [('present',True),('absent_role_unknown',False)]}}
            for r in transformed:
                eligibility.append({'source_id':source,'policy':policy,'locus_id':r['locus_id'],'page':r['page'],
                    'folio_group':r['folio_group'],'split':'train','eligible':r['policy_eligible'],
                    'uncertain_boundaries':r['uncertain_boundaries'],'exclusions':'|'.join(r['policy_exclusions'])})
            for r in eligible:
                line_records.append({'source_id':source,'policy':policy,'locus_id':r['locus_id'],'page':r['page'],
                    'folio_group':r['folio_group'],'split':'train','uncertain_boundaries':r['uncertain_boundaries'],**measurement(r)})
        strict=wr['policies']['strict-v1']['summary']
        assert strict['loci']==e002['witnesses'][source]['position']['lines']
        for key in ['first_minus_interior','last_minus_interior']:
            assert abs(strict['mean_'+key]-e002['witnesses'][source]['position']['endpoints'][key]['effect_eva_codepoints'])<1e-12
        common=set.intersection(*(set(r['locus_id'] for r in views[source][p]) for p in POLICIES))
        wr['all_three_policy_common']={p:summarize([r for r in views[source][p] if r['locus_id'] in common]) for p in POLICIES}
        assert all(wr['all_three_policy_common'][p]==wr['all_three_policy_common']['strict-v1'] for p in POLICIES)
        wr['all_three_common_policy_invariance_control']=True
        wr['paired_spacing']={}
        for label,only_uncertain in [('split_minus_join_common',False),('split_minus_join_uncertain_only',True)]:
            left=[r for r in views[source][POLICIES[1]] if not only_uncertain or r['uncertain_boundaries']>0]
            right=[r for r in views[source][POLICIES[2]] if not only_uncertain or r['uncertain_boundaries']>0]
            summary,deltas=paired_difference(left,right)
            wr['paired_spacing'][label]=summary
            shared=set(r['locus_id'] for r in left)&set(r['locus_id'] for r in right)
            summary['left_summary']=summarize([r for r in left if r['locus_id'] in shared])
            summary['right_summary']=summarize([r for r in right if r['locus_id'] in shared])
            delta_records.extend({'comparison':source+'|'+label,**d} for d in deltas)
        result['witnesses'][source]=wr
    for policy in POLICIES:
        summary,deltas=paired_difference(views['IT'][policy],views['ZL'][policy])
        shared=set(r['locus_id'] for r in views['IT'][policy])&set(r['locus_id'] for r in views['ZL'][policy])
        result['cross_witness'][policy]={'direction':'IT minus ZL','paired':summary,
            'summaries':{s:summarize([r for r in views[s][policy] if r['locus_id'] in shared]) for s in ['ZL','IT']}}
        delta_records.extend({'comparison':'IT_minus_ZL|'+policy,**d} for d in deltas)
    # A discrepancy-enriched review queue, not a random error-prevalence sample.
    indexed={(r['source_id'],r['locus_id']):r for r in rows}
    queue=[]
    def add_candidates(candidates,reason):
        for rank,c in enumerate(candidates,1):
            key=c['locus_id']
            readings={s:{'raw_text':indexed[s,key]['raw_text'],'page':indexed[s,key]['page'],
                          'source_sha256':indexed[s,key]['source_sha256']} for s in ['ZL','IT'] if (s,key) in indexed}
            queue.append({'reason':reason,'rank':rank,'locus_id':key,'folio_group':c['folio_group'],
                          'first_delta':c.get('first_delta',0),'last_delta':c.get('last_delta',0),'readings':readings})
    def extreme(comparison):
        return sorted([d for d in delta_records if d['comparison']==comparison],key=lambda d:(-max(abs(d['first_delta']),abs(d['last_delta'])),d['locus_id']))[:10]
    add_candidates(extreme('ZL|split_minus_join_uncertain_only'),'largest_ZL_spacing_changes')
    add_candidates(extreme('IT_minus_ZL|strict-v1'),'largest_strict_witness_changes')
    common=set(r['locus_id'] for r in views['IT']['strict-v1'])&set(r['locus_id'] for r in views['ZL']['strict-v1'])
    agreement=[{'locus_id':key,'folio_group':indexed['ZL',key]['folio_group']} for key in sorted(common)
        if indexed['ZL',key]['text_without_comments']==indexed['IT',key]['text_without_comments']]
    rng=random.Random(20260924)
    add_candidates(rng.sample(agreement,min(10,len(agreement))),'random_exact_text_agreement_control')
    output.mkdir(parents=True,exist_ok=True)
    write_csv(output/'line_metrics.csv',line_records)
    write_csv(output/'paired_deltas.csv',delta_records)
    write_csv(output/'eligibility.csv',eligibility)
    dump(output/'image_audit_queue.json',{'selection_seed':20260924,'items':queue,
         'note':'Training-only review queue; enriched selection cannot estimate transcription error prevalence.'})
    result['elapsed_seconds']=time.perf_counter()-start
    result['artifacts']={name:{'sha256':hashlib.sha256((output/name).read_bytes()).hexdigest()} for name in ['line_metrics.csv','paired_deltas.csv','eligibility.csv','image_audit_queue.json']}
    result['interpretation_limits']=['No p-values; folio bootstrap intervals describe resampling stability.',
         'Strict intersection invariance is structural, not evidence that uncertain spaces do not matter.',
         'Policy contrasts are changes in measurement, not causal effects of the historical writing process.',
         'Witnesses are correlated readings; no source language or glyph alphabet is inferred.']
    dump(output/'results.json',result)
    print(json.dumps({'elapsed_seconds':result['elapsed_seconds'],'policies':{s:{p:v['summary'] for p,v in r['policies'].items()} for s,r in result['witnesses'].items()},
         'paired':{s:r['paired_spacing'] for s,r in result['witnesses'].items()},'audit_queue_items':len(queue)},indent=2))

if __name__=='__main__':main()
