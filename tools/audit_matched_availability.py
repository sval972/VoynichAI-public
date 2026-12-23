"""Structural availability only, before E004b numeric outcomes."""
import hashlib,json,sys,unicodedata
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from src.statistics.spacing import apply_policy,POLICIES
from src.statistics.character_entropy import reference_text
sources={}
for line in (ROOT/'data/processed/loci.jsonl').read_text('utf-8').splitlines():
    row=json.loads(line)
    if row['split']!='train' or row['source_id'] not in ['ZL','IT']:continue
    for policy in POLICIES:
        v=apply_policy(row,policy)
        if v['policy_eligible']:sources.setdefault(row['source_id']+'|'+policy,[]).append(v['policy_tokens'])
output={}
for key,lines in sources.items():
    output[key]={'segments':len(lines),'characters':sum(len(' '.join(t)) for t in lines),
       'char32_windows':sum(max(0,len(' '.join(t))-31) for t in lines),
       'tokens':sum(len(t) for t in lines),'within_token_ngram_counts':[sum(max(0,len(t)-n+1) for line in lines for t in line) for n in [1,2,3]]}
for manifest in ['data/metadata/comparison_selected_manifest.json','data/metadata/historical_extension_manifest.json']:
    for r in json.loads((ROOT/manifest).read_text('utf-8'))['files']:
        if not r['repository_path'].startswith('Corpora/Historical_texts/'):continue
        text=reference_text((ROOT/r['local_path']).read_bytes());tokens=[t for t in text.split(' ') if t]
        output[r['repository_path'].split('/')[-1]]={'segments':1,'characters':len(text),'char32_windows':len(text)-31,'tokens':len(tokens),
          'within_token_ngram_counts':[sum(max(0,len(t)-n+1) for t in tokens) for n in [1,2,3]],
          'private_use_codepoints':sum(unicodedata.category(c)=='Co' for c in text),'combining_codepoints':sum(unicodedata.combining(c)>0 for c in text),
          'angle_bracket_characters':text.count('<')+text.count('>'),'source_sha256':r['sha256']}
result={'purpose':'Sample-availability and representation audit only; no entropy or vocabulary outcome computed.','sources':output}
p=ROOT/'data/metadata/E004b_availability.json'
assert not p.exists()
p.write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8');print(json.dumps(result,indent=2))
