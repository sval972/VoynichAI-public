from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,readgz,savegz
from tools.research_checkpoint_helpers import registration_commit
from src.statistics.concordant_image_selection import select,event_id,rank,KNOWN
O=Path('results/E255/v1');reg=load('data/metadata/E255_preregistration.json')
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h
assert not (O/'selection.json').exists();rows=readgz('results/E253/v1/identical_line_token_diagnoses.jsonl.gz');lines=readgz('results/E253/v1/line_concordance.jsonl.gz');pages=reg['pages'];images={r['page']:r for r in load('data/metadata/image_pilot_manifest.json')['images']};split=load('data/metadata/folio_split.json');frame=[r for r in rows if r['left_reference']['input_row']['page'] in pages];chosen=select(frame,pages);byid={event_id(r):r for r in frame};cases=[]
for item in chosen:
    page=item['page'];im=images[page];assert sha(im['local_path'])==im['sha256'] and im['split']=='train';groups=[g for g,v in split.items() if page in v['pages']];assert len(groups)==1 and split[groups[0]]['split']=='train';slots=[]
    for kind,id in (('failure',item['failure_id']),('control',item['control_id'])):
        row=None if id is None else byid[id];line=None if row is None else lines[row['line_index']]
        if row is not None:assert line['status']=='identical' and row['left_reference']['input_row']['folio_group']==groups[0]
        slots.append(dict(kind=kind,event_id=id,row=row,line=line))
    cases.append(dict(page=page,folio_group=groups[0],image_metadata=im,slots=slots))
dump(O/'selection.json',cases);savegz(O/'eligible_frame.jsonl.gz',[dict(event_id=event_id(r),rank=rank(r),known_failure=r['diagnoses']['v2']['category'] in KNOWN,row=r) for r in frame]);p=Path('data/metadata/E255_case_freeze.json');assert not p.exists();dump(p,dict(frozen_utc=datetime.now(timezone.utc).isoformat(),selection=(O/'selection.json').as_posix(),selection_sha256=sha(O/'selection.json'),frame_sha256=sha(O/'eligible_frame.jsonl.gz'),before_pixel_review=True,source_guided_prior_exposure=True,no_downloads=True));registration_commit('E255_cases',[(O/'selection.json').as_posix(),(O/'eligible_frame.jsonl.gz').as_posix(),p.as_posix()],'Freeze concordant failure and same-line image comparison cases');print(dict(status='cases_frozen',pages=pages))
