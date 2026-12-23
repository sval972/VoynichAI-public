"""Run E007's frozen training-only metadata and comparison-support audit."""
import gzip,itertools,json,platform,sys,time,traceback
from collections import defaultdict
from datetime import datetime,timezone
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools.run_development_models import load,sha,dump,csv_write,json_line,get_views
from tools.run_joint_models import check_priors as check_older
from src.statistics.metadata_support import FIELDS,AXES,LEVELS,replay,support,cube,comparisons
from src.statistics.spacing import POLICIES,apply_policy

def check_priors():
    check_older();root=load('results/E006/v1/results.json')
    for p,h in root['provenance']['hashes'].items():assert sha(p)==h,p
    for v in root['views'].values():
        assert sha(v['result_path'])==v['sha256']
        directory=Path(v['result_path']).parent
        for p,h in load(v['result_path'])['artifacts'].items():assert sha(directory/p)==h,p
    for p,h in load('results/E006/report_artifact_manifest.json')['hashes'].items():assert sha(p)==h,p

def write_rows(path,rows):
    with gzip.open(path,'wt',encoding='utf-8',compresslevel=6) as f:
        for row in rows:json_line(f,row)

def coverage(rows):
    return {f:{'states':{s:support([r for r in rows if r['states'][f]==s]) for s in ['known','missing','unset','undocumented']},
      'codes':{c:support([r for r in rows if r['codes'][f]==c]) for c in sorted({r['codes'][f] for r in rows})}} for f in FIELDS}

def mixed(rows):
    result=[]
    for level in ['page','folio_group']:
        idx=defaultdict(list)
        for r in rows:idx[r[level]].append(r)
        for key,rs in sorted(idx.items()):
            for f in FIELDS:
                codes=sorted({r['codes'][f] for r in rs})
                if len(codes)>1:result.append({'level':level,'id':key,'field':f,'codes':codes,'loci':len(rs)})
    return result

def cross_witness(by_source):
    pages={};loci={}
    for source,rows in by_source.items():
        pages[source]=defaultdict(list);loci[source]={}
        for r in rows:
            pages[source][r['page']].append(r)
            assert r['locus_id'] not in loci[source], 'Ambiguous cross-witness locus'
            loci[source][r['locus_id']]=r
    summaries=[];page_rows=[];locus_rows=[]
    for a,b in itertools.combinations(sorted(by_source),2):
        shared_pages=sorted(pages[a].keys()&pages[b].keys());shared_loci=sorted(loci[a].keys()&loci[b].keys())
        for f in FIELDS:
            pp=[];ll=[]
            for page in shared_pages:
                aa=pages[a][page];bb=pages[b][page]
                av=aa[0]['page_variables'].get(f,'<missing>');bv=bb[0]['page_variables'].get(f,'<missing>')
                aset=sorted({r['codes'][f] for r in aa});bset=sorted({r['codes'][f] for r in bb})
                pp.append({'left_source':a,'right_source':b,'field':f,'page':page,'left_declaration':av,'right_declaration':bv,
                  'declaration_equal':av==bv,'left_effective_set':aset,'right_effective_set':bset,'effective_set_equal':aset==bset})
            for locus in shared_loci:
                aa=loci[a][locus];bb=loci[b][locus];assert aa['folio_group']==bb['folio_group']
                ll.append({'left_source':a,'right_source':b,'field':f,'locus_id':locus,'left_code':aa['codes'][f],
                  'right_code':bb['codes'][f],'equal':aa['codes'][f]==bb['codes'][f]})
            summaries.append({'left_source':a,'right_source':b,'field':f,'shared_pages':len(pp),'shared_loci':len(ll),
              'page_declaration_disagreements':sum(not p['declaration_equal'] for p in pp),
              'page_effective_set_disagreements':sum(not p['effective_set_equal'] for p in pp),
              'shared_locus_disagreements':sum(not p['equal'] for p in ll)})
            page_rows+=pp;locus_rows+=ll
    return summaries,page_rows,locus_rows

def main():
    import argparse
    ap=argparse.ArgumentParser();ap.add_argument('--output',default='results/E007/v1');args=ap.parse_args()
    out=(ROOT/args.output).resolve()
    if not out.is_relative_to(ROOT):raise ValueError('Keep artifacts in project')
    if out.exists():raise FileExistsError('Preserve all prior/partial runs')
    start=time.perf_counter();check_priors();manifest=load('data/metadata/download_manifest.json')
    folds=load('data/metadata/E005_development_folds.json')['folds'];by_raw=defaultdict(list)
    with (ROOT/'data/processed/loci.jsonl').open(encoding='utf-8') as f:
        for line in f:
            r=json.loads(line)
            if r['split']=='train':by_raw[r['source_id']].append(r)
    paths=['data/processed/loci.jsonl','data/metadata/download_manifest.json','data/metadata/folio_split.json',
      'data/metadata/E005_development_folds.json','experiments/E007_metadata_protocol_v1.md',
      'src/statistics/metadata_support.py','tests/test_metadata_support.py','tools/run_metadata_audit.py',
      'src/statistics/spacing.py','src/corpus/ivtff.py','results/E006/v1/results.json','results/E006/report_artifact_manifest.json']
    for s in [*by_raw,'IVTFF']:
        item=manifest[s];assert sha(item['local_path'])==item['sha256'];paths.append(item['local_path'])
    out.mkdir(parents=True);audited={};changes=[]
    try:
        for source,rows in sorted(by_raw.items()):
            raw=(ROOT/manifest[source]['local_path']).read_text(encoding='utf-8-sig').splitlines()
            records,cc=replay(rows,raw,folds);audited[source]=records;changes+=cc
    except Exception:
        dump(out/'failure.json',{'status':'raw_replay_failed','traceback':traceback.format_exc(),'source':source})
        raise
    records=[r for rs in audited.values() for r in rs]
    write_rows(out/'metadata_loci.jsonl.gz',records);dump(out/'annotation_changes.json',changes)
    source_summary={s:{'support':support(rs),'coverage':coverage(rs),'mixed':mixed(rs)} for s,rs in audited.items()}
    dump(out/'source_coverage.json',source_summary)
    agreement,page_rows,locus_rows=cross_witness(audited)
    csv_write(out/'witness_agreement.csv',agreement);write_rows(out/'page_agreement.jsonl.gz',page_rows);write_rows(out/'locus_agreement.jsonl.gz',locus_rows)
    views={};flat=[];eligibility=[];expected=get_views()
    for s in ['ZL','IT']:
        idx={(r['locus_id'],r['transcriber']):r for r in audited[s]}
        for policy in POLICIES:
            name=s+'|'+policy;rs=[]
            for raw in by_raw[s]:
                r=idx[raw['locus_id'],raw.get('transcriber')];p=apply_policy(raw,policy)
                rr={**r,'view':name,'eligible':p['policy_eligible'],'exclusions':p['policy_exclusions'],
                  'tokens':len(p['policy_tokens']) if p['policy_eligible'] else 0,
                  'characters':sum(map(len,p['policy_tokens'])) if p['policy_eligible'] else 0}
                eligibility.append(rr)
                if rr['eligible']:rs.append(rr)
            cells=cube(rs);pairs=comparisons(cells);ss=support(rs)
            assert {r['locus_id'] for r in rs}=={r['locus_id'] for r in expected[name]}
            assert ss['tokens']==sum(len(r['tokens']) for r in expected[name])
            assert ss['characters']==sum(sum(map(len,r['tokens'])) for r in expected[name])
            views[name]={'support':ss,'coverage':coverage(rs),'cells':cells,'comparisons':pairs}
            dump(out/(name.replace('|','_')+'.json'),views[name])
            for p in pairs:flat.append({'view':name,'comparison_id':p['comparison_id'],'passes_gate':p['passes_gate'],
              'left_groups':p['left_support']['folio_groups'],'right_groups':p['right_support']['folio_groups'],
              'left_folds':p['left_support']['represented_folds'],'right_folds':p['right_support']['represented_folds'],
              'shared_groups_removed':len(p['shared_groups_removed'])})
    write_rows(out/'eligibility_loci.jsonl.gz',eligibility);csv_write(out/'comparison_support.csv',flat)
    result={'status':'complete','provenance':{'created_at':datetime.now(timezone.utc).isoformat(),'python':platform.python_version(),
      'command':'python tools/run_metadata_audit.py --output '+args.output,'main_holdout_used':False,'hashes':{p:sha(p) for p in paths}},
      'metadata_loci':len(records),'source_counts':{s:source_summary[s]['support'] for s in audited},'annotation_changes':len(changes),
      'agreement':agreement,'views':{name:{'support':v['support'],'cells':len(v['cells']),'nonempty_cells':sum(c['loci']>0 for c in v['cells']),
        'passing_comparisons':[p for p in v['comparisons'] if p['passes_gate']]} for name,v in views.items()},
      'elapsed_seconds':time.perf_counter()-start,'artifacts':{p.name:sha(p.relative_to(ROOT)) for p in out.iterdir() if p.is_file()}}
    dump(out/'results.json',result)
    print(json.dumps({'metadata_loci':len(records),'seconds':result['elapsed_seconds'],'passes':{n:len(v['passing_comparisons']) for n,v in result['views'].items()},'disagreements':sum(a['shared_locus_disagreements'] for a in agreement)},indent=2))
if __name__=='__main__':main()
