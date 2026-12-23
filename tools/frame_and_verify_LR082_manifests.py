from pathlib import Path
from datetime import datetime,timezone
import sys,collections
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
verify_bindings(load('data/metadata/LR082_request_freeze.json')['bindings']);check_guard('LR082_AUTHOR_TEXT_MANIFEST_FETCH');receipt=load('results/LR082/v1/source_fetches.json');assert len(receipt['requests'])==3;records=[];total=0;rawpaths=[]
for rr in receipt['requests']:
    assert rr['status']=='COMPLETE_BODY' and rr['reason'] is None and len(rr['hops'])==2 and rr['request']['role']=='TRUTH_ONLY_DEVELOPMENT'
    for i,h in enumerate(rr['hops']):
        p=Path(h['body']);raw=p.read_bytes();rawpaths.append(p.as_posix());assert len(raw)==h['bytes'] and sha(p)==h['sha256'] and not h['capped'] and h['error'] is None;total+=len(raw)
        assert h['status']==(302 if i==0 else 200)
        if i==0:assert not raw and h['headers']['Location']==rr['hops'][1]['url']
    h=rr['hops'][-1];raw=Path(h['body']).read_bytes();text=raw.decode('utf8');assert text.encode('utf8')==raw
    # Byte framing only; no identifier parser, normalization or source comparison.
    lines=raw.split(b'\n');terminated=raw.endswith(b'\n')
    if terminated:assert lines.pop()==b''
    assert b'\n'.join(lines)+(b'\n' if terminated else b'')==raw
    counts=dict(sorted(collections.Counter(x.count(b'\t') for x in lines).items()))
    records.append(dict(source_label=rr['request']['artifact_id'],source_role='TRUTH_ONLY_DEVELOPMENT',raw_path=h['body'],source_url=h['url'],bytes=len(raw),sha256=h['sha256'],utf8_valid=True,bom=raw.startswith(b'\xef\xbb\xbf'),cr_bytes=raw.count(b'\r'),nul_bytes=raw.count(b'\0'),lf_bytes=raw.count(b'\n'),physical_lines=len(lines),final_lf=terminated,tabs_per_line_counts=counts,not_clean_target_or_identifier_alignment=True))
assert total==receipt['total_bytes'] and total<=3145728;assert [r['physical_lines'] for r in records]==[1269,175,370]
for row in records:
    raw=Path(row['raw_path']).read_bytes();assert sum(1 for b in raw if b==10)==row['lf_bytes'] and sum(1 for b in raw if b==13)==row['cr_bytes']
out=Path('results/LR082/v1/FRAMING');out.mkdir(exist_ok=False);dump(out/'source_byte_frames.json',dict(all_complete=True,records=records,total_bytes=total,raw_paths=rawpaths,independent_byte_count_crosscheck=True,no_source_content_repair_or_identifier_mapping=True));f=Path('data/metadata/LR082_acquired_output_freeze.json');assert not f.exists();paths=rawpaths+['results/LR082/v1/source_fetches.json',(out/'source_byte_frames.json').as_posix()];dump(f,dict(utc=datetime.now(timezone.utc).isoformat(),bindings={x:sha(x) for x in paths},before_any_identifier_or_answer_comparison=True,source_version_mutable_no_commit_identity=True));print(records)
