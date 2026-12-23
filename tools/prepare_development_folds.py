import hashlib,json,sys
from pathlib import Path
from collections import Counter,defaultdict
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from src.statistics.spacing import POLICIES,apply_policy
split=json.loads((ROOT/'data/metadata/folio_split.json').read_text('utf-8'))
folds={group:int.from_bytes(hashlib.sha256(('E005-development-fold-v1|'+group).encode()).digest()[:8],'big')%5 for group,r in split.items() if r['split']=='train'}
summary=defaultdict(lambda:defaultdict(lambda:{'loci':0,'tokens':0,'characters':0,'groups':set()}))
for line in (ROOT/'data/processed/loci.jsonl').read_text('utf-8').splitlines():
    row=json.loads(line)
    if row['split']!='train' or row['source_id'] not in ['ZL','IT']:continue
    for policy in POLICIES:
        v=apply_policy(row,policy)
        if not v['policy_eligible']:continue
        s=summary[row['source_id']+'|'+policy][folds[row['folio_group']]]
        s['loci']+=1;s['tokens']+=len(v['policy_tokens']);s['characters']+=sum(map(len,v['policy_tokens']));s['groups'].add(row['folio_group'])
for view in summary.values():
    for s in view.values():s['groups']=sorted(s['groups'])
result={'purpose':'Prospective folio-separated development-fold assignment and support; no predictive outcomes.',
 'algorithm':'first 64 SHA256 bits of E005-development-fold-v1|folio_group, modulo 5',
 'base_split_sha256':hashlib.sha256((ROOT/'data/metadata/folio_split.json').read_bytes()).hexdigest(),'folds':folds,'support':summary}
p=ROOT/'data/metadata/E005_development_folds.json';assert not p.exists();p.write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
print(json.dumps({view:{fold:{'groups':len(v['groups']),'loci':v['loci'],'characters':v['characters']} for fold,v in value.items()} for view,value in summary.items()},indent=2))
