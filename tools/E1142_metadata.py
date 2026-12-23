"""Single-pass existing TRAIN metadata projection; no raw corpus or target labels."""
import sys,gzip,json
from pathlib import Path
from collections import Counter,defaultdict
from datetime import datetime,timezone
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E1137_io import load,sha,save
PATH='results/E007/v1/metadata_loci.jsonl.gz';EXPECTED_SHA='59a4bd439826247b87cf7ce09c2f1c038ae7f7be7bd1c11cb7888f307b4e7c02'
KEYS=set('source source_sha256 locus_id transcriber page folio_group fold split locus_type source_line page_header_line page_header page_variables effective_variables origins codes states'.split())

def validate_versions(a,b,current_hash):
    assert a['artifacts']['metadata_loci.jsonl.gz']==EXPECTED_SHA==current_hash
    shared={p:a['provenance']['hashes'][p] for p in ('data/processed/loci.jsonl','data/metadata/folio_split.json')};assert all(b['provenance']['hashes'][p]==h for p,h in shared.items());hashes=a['provenance']['hashes'];sources={s:hashes[p] for s,p in [('ZL','data/raw/transcriptions/ZL3b-n.txt'),('IT','data/raw/transcriptions/IT2a-n.txt')]}
    return dict(metadata_sha256=EXPECTED_SHA,shared_original_versions=shared,selected_raw_source_sha256=sources,expected_records=a['metadata_loci'],raw_or_processed_body_opened=False)

def provenance():return validate_versions(load('results/E007/v1/results.json'),load('results/E030/v1/results.json'),sha(PATH))

def project(row,source_hashes):
    assert set(row)==KEYS and row['split']=='train' and row['source'] in ('CD','FG','GC','IT','ZL')
    if row['source'] not in ('IT','ZL'):return None
    assert row['source_sha256']==source_hashes[row['source']] and row['fold'] in range(5)
    if row['states']['L']=='known':assert row['codes']['L'] in ('A','B') and row['effective_variables'].get('L')==row['codes']['L']
    return dict(**{k:row[k] for k in ('source','source_sha256','locus_id','transcriber','page','folio_group','fold','split','source_line')},raw_L=row['page_variables'].get('L'),effective_L=row['effective_variables'].get('L'),code_L=row['codes']['L'],state_L=row['states']['L'],origin_L=row['origins']['L'])

def read_producer():
    info=provenance();marker='results/E1142/v1/producer_metadata_started.json';save(marker,dict(utc=datetime.now(timezone.utc).isoformat(),source=PATH,sha256=EXPECTED_SHA,one_pass_consumed_on_open=True));records=[];seen=Counter()
    try:
        with gzip.open(R/PATH,'rt',encoding='utf-8') as f:
            for line in f:
                row=json.loads(line);seen[row['source']]+=1;x=project(row,info['selected_raw_source_sha256'])
                if x is not None:records.append(x)
    except BaseException as e:
        save('results/E1142/v1/original_metadata_partial.json.gz',dict(records=records,seen_source_counts=dict(seen),error=dict(type=type(e).__name__,message=str(e)),original_partial=True),True);raise
    assert sum(seen.values())==info['expected_records'];return records,dict(**info,seen_source_counts=dict(sorted(seen.items())),producer_file_passes_used=1,other_sources_L_not_projected=True,all_metadata_binary_fields_decompressed=True)

def classify_and_join(projected,view_rows):
    bykey={};bygroup=defaultdict(list)
    for row in projected:
        key=row['source'],row['locus_id'];assert key not in bykey,'Ambiguous literal metadata source/locus';bykey[key]=row;bygroup[row['source'],row['folio_group']].append(row)
    teachers={};classification={}
    for (source,group),rs in sorted(bygroup.items()):
        known=all(r['state_L']=='known' and r['code_L'] in ('A','B') for r in rs);codes=sorted({r['code_L'] for r in rs},key=lambda x:(type(x).__name__,str(x)));label=codes[0] if known and len(codes)==1 else None;teachers.setdefault(source,{})[group]=label;classification[f'{source}:{group}']=dict(source=source,group=group,teacher=label,records=len(rs),L_codes=codes,L_states=dict(Counter(r['state_L'] for r in rs)),reason='ALL_KNOWN_SAME' if label else 'UNKNOWN_OR_MIXED')
    readiness={};joins=[]
    for view,rows in view_rows.items():
        source={'ZL_EVA':'ZL','IT_EVA':'IT'}[view];groups={r['group']:r['fold'] for r in rows}
        for r in rows:
            x=bykey[source,r['locus']];assert (x['page'],x['folio_group'],x['fold'])==(r['page'],r['group'],r['fold']);joins.append(dict(view=view,source_index=r['source_index'],locus=r['locus'],page=r['page'],group=r['group'],fold=r['fold'],metadata_source_line=x['source_line'],source_sha256=x['source_sha256']))
        folds=[]
        for f in range(5):
            classes={}
            for c in ('A','B'):
                gs=sorted(g for g,k in groups.items() if k!=f and teachers[source].get(g)==c);fs=sorted({groups[g] for g in gs});classes[c]=dict(groups=gs,folds=fs,passes=len(gs)>=5 and len(fs)>=3)
            folds.append(dict(evaluation_fold=f,classes=classes,passes=all(v['passes'] for v in classes.values())))
        readiness[view]=dict(exact_eligible_joins=len(rows),fit_folds=folds,passes=all(z['passes'] for z in folds))
    return dict(teachers=teachers,classification=classification,joins=joins,readiness=readiness,passes=all(x['passes'] for x in readiness.values()))
