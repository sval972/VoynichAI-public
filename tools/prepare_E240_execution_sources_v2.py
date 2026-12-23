from pathlib import Path
import ast
main=Path('tools/run_E240_three_cycle_neighborhood.py').read_text(encoding='utf-8');audit=Path('tools/verify_E240_three_cycle_neighborhood.py').read_text(encoding='utf-8')
main=main.replace("assert not (O/'units').exists();(O/'units').mkdir();", "amend=load('data/metadata/E240_execution_amendment_v2.json')\nfor p,h in amend['code'].items():assert sha(p)==h\nsnapshot=load(O/'resume_snapshot_v2.json')\nfor p,h in snapshot['hashes'].items():assert sha(p)==h\nassert not (O/'execution_v2.json').exists();")
main=main.replace("dump(O/f'baseline_{index:02d}.json',serialize(baseline));rows=[]", "basepath=O/f'baseline_{index:02d}.json'\n    if basepath.exists():assert load(basepath)==serialize(baseline)\n    else:dump(basepath,serialize(baseline))\n    rows=[]\n    for file in sorted((O/'units').glob(f'{index:02d}_*.json')):\n        block=load(file);assert int(file.stem.split('_')[1])==len(rows);rows.extend(block)\n    retained=len(rows)\n    for i,row in enumerate(rows):assert row['move_index']==i and row['move']==M[i] and row['key']==apply(key,M[i]) and row['partial_key']==partial(key,M[i])")
main=main.replace("    for i,m in enumerate(M):\n        new=", "    for i,m in enumerate(M):\n        if i<retained:continue\n        new=")
main=main.replace("dump(O/'units'/f'{index:02d}_{first:04d}.json',rows[first:i+1]);", "path=O/'units'/f'{index:02d}_{first:04d}.json';assert not path.exists();dump(path,rows[first:i+1]);")
main=main.replace("dump(O/f'selection_{index:02d}.json',dict(chosen_move_index=None if chosen is None else chosen['move_index'],selected=None if selected is None else serialize(selected)))", "selection=dict(chosen_move_index=None if chosen is None else chosen['move_index'],selected=None if selected is None else serialize(selected));path=O/f'selection_{index:02d}.json'\n    if path.exists():assert load(path)==selection\n    else:dump(path,selection)")
main=main.replace("O/'progress.json'","O/'progress_v2.json'").replace("O/'incomplete.json'","O/'incomplete_v2.json'").replace("O/'execution.json'","O/'execution_v2.json'").replace('>1200','>3600')
main=main.replace("dump(O/'execution_v2.json',", "for p,h in snapshot['hashes'].items():assert sha(p)==h\ndump(O/'execution_v2.json',")
audit=audit.replace("assert not (O/'validation.json').exists();", "amend=load('data/metadata/E240_execution_amendment_v2.json')\nfor p,h in amend['code'].items():assert sha(p)==h\nsnapshot=load(O/'resume_snapshot_v2.json')\nfor p,h in snapshot['hashes'].items():assert sha(p)==h\nassert not (O/'validation_v2.json').exists();")
for original in ('audit_progress','audit_incomplete','case_summaries','summary','validation'):audit=audit.replace("O/'"+original+".json'","O/'"+original+"_v2.json'")
audit=audit.replace('>1800','>3600').replace("assert total==7590 and checks==43516;prior=prior_checks();", "assert total==7590 and checks==43516\nfor p,h in snapshot['hashes'].items():assert sha(p)==h\nprior=prior_checks();")
for name,text in [('tools/run_E240_three_cycle_neighborhood_v2.py',main),('tools/verify_E240_three_cycle_neighborhood_v2.py',audit)]:
    ast.parse(text);p=Path(name);assert not p.exists();p.write_text(text,encoding='utf-8')
assert 'if i<retained:continue' in main and 'resume_snapshot_v2' in audit
print(dict(prepared='resource-only resume and full fresh audit v2'))
