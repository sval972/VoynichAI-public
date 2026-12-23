from pathlib import Path
import sys,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E844_io import read,write,sha,now
for p,h in read('data/metadata/E864_preregistration.json')['bindings'].items():assert sha(p)==h,p
rows=[]
names=['E863_io.py','E863_release_gate_contract.py','issue_E863_launch_permit.py','run_E863_final.py','prepare_E863_reading.py','record_E863_reading.py','audit_E863.py','run_E863.py','E863_verify.py','E863_reader.py','E863_worker.py','E863_tooling.py','E863_contract.py','E863_reference.py','qualify_E863.py','qualify_E863_release.py']
for name in names:
 source='tools/'+name;dest=source.replace('E863','E864');s=(R/source).read_text(encoding='utf8').replace('E863','E864').replace('CONSERVATIVE_TAG_CANDIDATES','STANDARD_TARGET_TAG_CANDIDATES').replace('OUTSIDE_CONSERVATIVE_TAG_SUBSET','OUTSIDE_STANDARD_TARGET_TAG_UNION').replace('ordered_tag_subset','ordered_target_tags')
 if name=='E863_contract.py':
  begin=s.index('ORDER=');end=s.index('\n',begin);s=s[:begin]+'from tools.E864_target_tags import producer_order\nORDER=producer_order()'+s[end:];s=s.replace("selected['rank']==0","selected['rank']==2").replace('prediction_unique_rank0','prediction_unique_rank2')
 if name=='E863_reference.py':
  begin=s.index('def order():');end=s.index('\ndef canonical_name',begin);s=s[:begin]+'from tools.E864_target_reference import order\n'+s[end:];s=s.replace("selected['rank']==0","selected['rank']==2").replace('prediction_unique_rank0','prediction_unique_rank2')
 if name=='E863_reader.py':s=s.replace('12000','16000').replace('Prospective conservative descriptor selection','Prospective explicit standard target-tag descriptor selection').replace('original LR162negative','original LR162/E863negatives')
 if name=='E863_worker.py':s=s.replace("from tools.E864_contract import inspect","from tools.E864_contract import inspect,ORDER\n if not io.synthetic(out):assert [list(t) for t in ORDER]==io.read(io.BASE+'/target_tags.json')['tags']")
 if name=='qualify_E863.py':
  s=s.replace("assert a['unique_best'] and a['best_rank']==0 and a['prediction_unique_rank0']","assert a['unique_best'] and a['best_rank']==0 and not a['prediction_unique_rank2']")
  s=s.replace("a['best_rank']==13-minor","a['best_rank']==(1 if minor==12 else 14-minor)").replace("a['best_rank']==12","a['best_rank']==29")
  s=s.replace(",'cp312-none-win_amd64'",'')
  at=s.index("a=same('pure_python'")
  s=s[:at]+"a=same('new_cp312_none',fixture([row('cp312-none-win_amd64')]));assert a['best_rank']==2 and a['prediction_unique_rank2']\nfor tags,rank in [('py312-none-win_amd64',13),('py3-none-win_amd64',14),('cp312-none-any',27),('py312-none-any',28),('py30-none-any',41)]:\n a=same('new_standard_'+tags,fixture([row(tags)]));assert a['best_rank']==rank\n"+s[at:]
  at=s.index("a=same('unique_native'")
  s=s[:at]+"from tools.E864_target_tags import producer_order\nfrom tools.E864_target_reference import order\npt=producer_order();rt=order();assert pt==rt and len(pt)==len(set(pt))==42\nio.write(io.BASE+'/target_tags.json',dict(utc=io.now(),before_actual_source=True,source_free=True,tags=[list(t) for t in pt],producer_reference_agree=True,tag_count=42,rank2=list(pt[2])))\ncases.append('exact_42_ordered_target_union_agreement')\n"+s[at:]
 (R/dest).open('xb').write((s.rstrip()+'\n').encode());rows.append(dict(source=source,source_sha256=sha(source),destination=dest,destination_sha256=sha(dest),changes='scope/P1/rejection/list labels; target union imports and rank2 prediction; reader cap16000; new synthetic target cases; worker frozen-list check'))
write('data/metadata/E864_support_build_manifest.json',dict(utc=now(),before_actual_candidates=True,adapters=rows,original_sources_unchanged=True));print(json.dumps(dict(adapters=len(rows))))
