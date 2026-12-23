from pathlib import Path
from fractions import Fraction as F
from hashlib import sha256
from itertools import product
from tools.run_positional_inventory import readgz
from tools.E269_control_spec import encode
from tools.E285_control_spec import CASES as REFERENCE_CHANNELS
from src.statistics.open_vocabulary_channel_decoder import UnicodeEOSWordSource
CASE_SECONDS=120;WORKER_SECONDS=1800;MEMORY_BYTES=512*2**20;ACTION_CAP=60000;GROWTH_CAP=200000
def study_input():
 lex=readgz('results/E280/v1/fold_lexicons.jsonl.gz')[0];assert lex['fold']==0
 wc={r['word']:r['count'] for r in lex['word_counts']};source=UnicodeEOSWordSource(wc,2,F(1,10))
 old=readgz('results/E269/v1/canonical_source_models.jsonl.gz')[0];assert old['fold']==0 and encode(source.model_counts())==old['source']
 inventory=next(r for r in readgz('results/E291/v1/rule_inventories.jsonl.gz') if (r['fold'],r['variant'],r['inventory'])==(0,'OLD100','TOP1'))
 rules=tuple((r['spelling'],r['unit']) for r in inventory['rules']);units=tuple(lex['marker_units']);unit=min(units,key=lambda u:(len(u),u))
 rows=[r for r in readgz('results/E280/v1/candidate_rows.jsonl.gz') if r['fold']==0]
 row=min(rows,key=lambda r:(sha256(('E301-training-resource-v1\0'+r['surface']).encode('utf-8')).digest(),r['surface']))
 queries=[dict(kind='EMPTY',raw='',reference_words=['']),dict(kind='SHORTEST_MARKER',raw=unit),dict(kind='DOUBLE_SHORTEST_MARKER',raw=unit+unit),dict(kind='FIRST_ACTUAL_TRAIN_RAW_BY_SHA',raw=row['surface'],old_training_count=row['count'])]
 for q in queries[1:]:
  words=row['candidates'] if q['kind']=='FIRST_ACTUAL_TRAIN_RAW_BY_SHA' else [w for w in wc if len(w)<=8*len(q['raw'])]
  q['reference_words']=sorted(words,key=lambda w:(len(w),w))[:10]
 assert all(q['reference_words'] for q in queries)
 cases=[dict(index=i,channel=channel,query=qi,moments=moments) for i,(channel,qi,moments) in enumerate((c,q,m) for c in ('BACKGROUND_ONLY','FROZEN_TOP1_UNIFORM') for m in (False,True) for q in range(2 if m else 4))]
 assert len(cases)==12
 return dict(fold=0,word_counts=wc,source_snapshot=encode(source.model_counts()),units=units,bound=8,rules=rules,background=F(1,1000),queries=queries,cases=cases,actual_raw_selection_sha256=sha256(('E301-training-resource-v1\0'+row['surface']).encode('utf-8')).hexdigest(),known_language_literals_and_markers=True,no_target_native_or_fit_input=True)

REFERENCE_WORDS=tuple(''.join(c) for n in range(5) for c in product('ab',repeat=n))
REFERENCE_OUTPUTS=tuple(''.join(c) for n in range(4) for c in product('abxy',repeat=n))
REFERENCE_CHECKS=10540
