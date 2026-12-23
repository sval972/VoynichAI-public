"""Export auditable training-locus measurements without rerunning inference."""
import csv
import hashlib
import json
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from src.statistics.baselines import line_contrasts

rows=[json.loads(line) for line in (ROOT/'data/processed/loci.jsonl').read_text('utf-8').splitlines()]
selected=[r for r in rows if r['split']=='train' and r['source_id'] in {'ZL','IT'} and r['line_analysis_eligible']]
fields=['source_id','locus_id','page','folio_group','split','token_count','first_length','interior_mean_length','last_length','first_minus_interior','last_minus_interior','paragraph_start_marker','paragraph_end_marker','currier','hand','illustration']
target=ROOT/'results/E002_training_line_metrics.csv'
with target.open('w',newline='',encoding='utf-8') as handle:
    writer=csv.DictWriter(handle,fieldnames=fields)
    writer.writeheader()
    for r in selected:
        lengths=[len(t) for t in r['strict_tokens']]
        a,b=line_contrasts(lengths)
        writer.writerow(dict(zip(fields,[r['source_id'],r['locus_id'],r['page'],r['folio_group'],r['split'],len(lengths),lengths[0],sum(lengths[1:-1])/(len(lengths)-2),lengths[-1],a,b,r['paragraph_start'],r['paragraph_end'],r['effective_variables'].get('L','unknown'),r['effective_variables'].get('H','unknown'),r['effective_variables'].get('I','unknown')])))
manifest={'source_result':'results/E002_training_baselines.json','source_result_sha256':hashlib.sha256((ROOT/'results/E002_training_baselines.json').read_bytes()).hexdigest(),'line_metrics_file':str(target.relative_to(ROOT)).replace('\\','/'),'line_metrics_sha256':hashlib.sha256(target.read_bytes()).hexdigest(),'rows':len(selected),'controls':'results/E002_controls.json','unit_test_log':'logs/pipeline_tests.log','note':'Exported after inference for audit; no new tests or hypothesis changes. Boolean paragraph fields indicate marker presence only.'}
(ROOT/'results/E002_artifact_manifest.json').write_text(json.dumps(manifest,indent=2)+'\n',encoding='utf-8')
print(f'Exported {len(selected)} training-only locus measurements.')
