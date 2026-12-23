"""One independent existing TRAIN metadata pass and conservative fitting frame."""
import gzip,json
from pathlib import Path
from collections import defaultdict,Counter
from datetime import datetime,timezone
from tools.E1142_io import load,sha,save
R=Path(__file__).resolve().parents[1]
SOURCE='results/E007/v1/metadata_loci.jsonl.gz';PIN='59a4bd439826247b87cf7ce09c2f1c038ae7f7be7bd1c11cb7888f307b4e7c02'

def read_frame(view_rows):
    p7=load('results/E007/v1/results.json');p30=load('results/E030/v1/results.json');assert sha(SOURCE)==PIN==p7['artifacts']['metadata_loci.jsonl.gz'];shared={}
    for path in ('data/processed/loci.jsonl','data/metadata/folio_split.json'):
        a=p7['provenance']['hashes'][path];assert a==p30['provenance']['hashes'][path];shared[path]=a
    raw={c:p7['provenance']['hashes'][f'data/raw/transcriptions/{file}'] for c,file in (('IT','IT2a-n.txt'),('ZL','ZL3b-n.txt'))};save('results/E1142/audit_work/auditor_metadata_started.json',dict(utc=datetime.now(timezone.utc).isoformat(),source=SOURCE,sha256=PIN,one_pass_consumed_on_open=True));seen=Counter();projected=[]
    try:
        with gzip.open(R/SOURCE,'rt',encoding='utf-8') as handle:
            for encoded in handle:
                row=json.loads(encoded);expected=set('source source_sha256 locus_id transcriber page folio_group fold split locus_type source_line page_header_line page_header page_variables effective_variables origins codes states'.split());assert set(row)==expected and row['split']=='train';source=row['source'];assert source in ('CD','FG','GC','IT','ZL');seen[source]+=1
                if source not in raw:continue
                assert row['source_sha256']==raw[source] and row['fold'] in range(5);code=row['codes']['L'];state=row['states']['L']
                if state=='known':assert code in ('A','B') and row['effective_variables'].get('L')==code
                x={name:row[name] for name in ('source','source_sha256','locus_id','transcriber','page','folio_group','fold','split','source_line')};x.update(raw_L=row['page_variables'].get('L'),effective_L=row['effective_variables'].get('L'),code_L=code,state_L=state,origin_L=row['origins']['L']);projected.append(x)
    except BaseException as e:
        save('results/E1142/audit_work/original_metadata_partial.json.gz',dict(records=projected,seen_source_counts=dict(seen),error=dict(type=type(e).__name__,message=str(e)),original_partial=True),True);raise
    assert sum(seen.values())==p7['metadata_loci'];indexed=defaultdict(list);grouped=defaultdict(list)
    for x in projected:indexed[x['source'],x['locus_id']].append(x);grouped[x['source'],x['folio_group']].append(x)
    assert all(len(xs)==1 for xs in indexed.values());teachers=defaultdict(dict);classification={}
    for (source,group),rs in sorted(grouped.items()):
        values={r['code_L'] for r in rs};valid=all(r['state_L']=='known' and r['code_L'] in ('A','B') for r in rs);label=next(iter(values)) if valid and len(values)==1 else None;teachers[source][group]=label;classification[f'{source}:{group}']=dict(source=source,group=group,teacher=label,records=len(rs),L_codes=sorted(values,key=lambda x:(type(x).__name__,str(x))),L_states=dict(Counter(r['state_L'] for r in rs)),reason='ALL_KNOWN_SAME' if label else 'UNKNOWN_OR_MIXED')
    readiness={};joins=[]
    for view,rows in view_rows.items():
        source='ZL' if view=='ZL_EVA' else 'IT';groupfold={r['group']:r['fold'] for r in rows}
        for row in rows:
            meta=indexed[source,row['locus']][0];assert meta['page']==row['page'] and meta['folio_group']==row['group'] and meta['fold']==row['fold'];joins.append(dict(view=view,source_index=row['source_index'],locus=row['locus'],page=row['page'],group=row['group'],fold=row['fold'],metadata_source_line=meta['source_line'],source_sha256=meta['source_sha256']))
        folds=[]
        for evaluation in range(5):
            classes={}
            for label in ('A','B'):
                groups=sorted(g for g in groupfold if groupfold[g]!=evaluation and teachers[source].get(g)==label);fs=sorted(set(groupfold[g] for g in groups));classes[label]=dict(groups=groups,folds=fs,passes=len(groups)>=5 and len(fs)>=3)
            folds.append(dict(evaluation_fold=evaluation,classes=classes,passes=all(c['passes'] for c in classes.values())))
        readiness[view]=dict(exact_eligible_joins=len(rows),fit_folds=folds,passes=all(f['passes'] for f in folds))
    frame=dict(teachers=dict(teachers),classification=classification,joins=joins,readiness=readiness,passes=all(x['passes'] for x in readiness.values()));receipt=dict(metadata_sha256=PIN,shared_original_versions=shared,selected_raw_source_sha256=raw,expected_records=p7['metadata_loci'],raw_or_processed_body_opened=False,seen_source_counts=dict(sorted(seen.items())),auditor_file_passes_used=1,other_sources_L_not_projected=True,all_metadata_binary_fields_decompressed=True)
    return projected,frame,receipt
