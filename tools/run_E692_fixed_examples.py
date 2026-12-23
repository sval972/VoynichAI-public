"""Materialize already specified source-free fixtures; not new confirmation."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from src.statistics.joint_stream_key import infer_stream_keys
from tools.E692_exhaustive_stream_oracle import check_result
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
verify_bindings(load('data/metadata/E692_examples_code_freeze.json')['bindings'])
def lit(s):return dict(kind='LITERAL',text=s)
def basic(words,gaps):return dict(units=list('abbab'),domains={u:[lit('A'),lit('B')] for u in 'ab'},words=words,eligible=['A','B'],literal_values_distinct=True,gap_positions=gaps)
qs=[('SHIFTED_CIPHER_GAP',basic(['AB','ABB'],[1]),1000000),('TRUE_GAP_COMPARATOR',basic(['AB','ABB'],[3]),1000000),('OMITTED_WORD',basic(['AB'],[1]),1000000),('WRONG_DICTIONARY_FALSE_UNIQUE',basic(['BA','BAA'],[1]),1000000),('TWO_KEYS_ONE_STRING',dict(units=list('ab'),domains={u:[dict(kind='NULL'),lit('AB')] for u in 'ab'},words=['AB'],eligible=['A','B'],literal_values_distinct=True,gap_positions=[]),1000000),('AMBIGUOUS_SEGMENTATION',dict(units=list('aaa'),domains={'a':[lit('A')]},words=['A','AA'],eligible=['A'],literal_values_distinct=False,gap_positions=[]),1000000),('INSIDE_CHUNK_BOUNDARIES',dict(units=['u'],domains={'u':[lit('AB')]},words=['A','B'],eligible=['A','B'],literal_values_distinct=False,gap_positions=[]),1000000),('CENSOR_BEFORE_KEY',dict(units=['u'],domains={'u':[lit('A'),lit('B')]},words=['A','B'],eligible=['A','B'],literal_values_distinct=False,gap_positions=[]),1),('CENSOR_AFTER_ONE_FOUND_KEY',dict(units=['u'],domains={'u':[lit('A'),lit('B')]},words=['A','B'],eligible=['A','B'],literal_values_distinct=False,gap_positions=[]),2),('ONE_GLOBAL_KEY_REQUIRED',dict(units=list('aa'),domains={'a':[lit('A'),lit('B')]},words=['AB'],eligible=['A','B'],literal_values_distinct=False,gap_positions=[]),1000000),('NULL_AND_COPY',dict(units=list('acb'),domains={'a':[lit('A')],'c':[dict(kind='NULL')],'b':[dict(kind='COPY')]},words=['AA'],eligible=['A','B'],literal_values_distinct=False,gap_positions=[]),1000000)]
rows=[]
for name,q,cap in qs:
    result=infer_stream_keys(q['units'],q['domains'],q['words'],q['eligible'],q['literal_values_distinct'],cap,q['gap_positions']);oracle=check_result(q,result);rows.append(dict(name=name,question=q,node_cap=cap,result=result,exhaustive_compatible_maps=len(oracle['results']),role='Already specified artificial fixture illustration, not independent new discovery'))
out=Path('results/E692/v1/EXAMPLES');out.mkdir(exist_ok=False);dump(out/'all_fixed_examples.json',rows);print([dict(name=r['name'],status=r['result']['status'],maps=r['result']['compatible_observed_maps'],strings=r['result']['distinct_projected_strings']) for r in rows])
