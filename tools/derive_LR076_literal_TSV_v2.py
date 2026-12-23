from pathlib import Path
import sys
from datetime import datetime,timezone
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
verify_bindings(load('data/metadata/LR076_match_method_freeze.json')['bindings']);d=load('results/LR076/v1/framing_diagnostic.json');assert d['raw_field_count_histogram']=={'27':14107} and d['header_fields']==27 and d['NUL_bytes']==0
changes=[('src/corpus/metadata_index_match.py','src/corpus/metadata_index_match_literal_v2.py',[("delimiter='\t',strict=True","delimiter='\t',strict=True")])]
# Exact source strings use backslash-t in the Python source, not a tab byte.
a='src/corpus/metadata_index_match.py';z='src/corpus/metadata_index_match_literal_v2.py';t=Path(a).read_text(encoding='utf8');old="delimiter='\\t',strict=True";new="delimiter='\\t',strict=True,quoting=csv.QUOTE_NONE";assert t.count(old)==1;assert not Path(z).exists();Path(z).write_text('# LR076 v2: literal tabs/newlines; quotes are retained cell data.\n'+t.replace(old,new),encoding='utf8');b={a:sha(a),z:sha(z)}
a='tools/run_LR076_metadata_match.py';z='tools/run_LR076_metadata_match_v2.py';t=Path(a).read_text(encoding='utf8');replacements={'from src.corpus.metadata_index_match import':'from src.corpus.metadata_index_match_literal_v2 import',"'match_method_freeze'":"'match_method_freeze','literal_TSV_amendment_v2'",'results/LR076/v1':'results/LR076/v2','tests.test_metadata_index_match':'tests.test_metadata_index_match_literal_v2','r.testsRun==7':'r.testsRun==8','fixtures=7':'fixtures=8'}
for old,new in replacements.items():assert old in t,(a,old);t=t.replace(old,new)
assert not Path(z).exists();Path(z).write_text(t,encoding='utf8');b[a]=sha(a);b[z]=sha(z)
paths=['tests/test_metadata_index_match_literal_v2.py','results/LR076/v1/framing_diagnostic.json','logs/storage_resume_2026_10_03/LR076_BOUNDED_METADATA_INDEX_MATCH.log','logs/storage_resume_2026_10_03/LR076_BOUNDED_METADATA_INDEX_MATCH_guard.json'];b.update({x:sha(x) for x in paths});p=Path('data/metadata/LR076_literal_TSV_amendment_v2.json');assert not p.exists();dump(p,dict(utc=datetime.now(timezone.utc).isoformat(),before_v2_matching=True,reason='Original strictCSV quoting fails on source quote bytes. Every physical data row has exactly27raw tab fields; choose literal TSV framing and preserve quotes as data. Source/values are not rewritten; v1failure remains. Quoted delimiters/newlines are outside this literal format and refused.',bindings=b,raw_source_unchanged=True))
