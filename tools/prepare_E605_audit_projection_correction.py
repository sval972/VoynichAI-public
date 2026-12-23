"""Pre-audit correction: supporting-word projection is not global minimization.

Preserve original frozen auditor. No native answers/keys read here.
"""
from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers import registration_commit
original=Path('tools/verify_E605_native_dictionary_crosscheck.py');target=Path('tools/verify_E605_native_dictionary_crosscheck_v2.py');assert not target.exists()
source=original.read_text(encoding='utf8');old="for group in certain:needed.update(words[group[0][1]])";new="for group in certain:\n        for option,word_index in group:needed.update(words[word_index])";assert source.count(old)==1
# A valid projected key: word0->b chosen for group{a,b}; word1->a for{a,c}.
# First-by-option witness is word1 for BOTH groups, although the returned key
# validly binds both units. The contract never required a minimum-size key.
words=[(0,),(1,)];key={0:'b',1:'a'};groups=[['a','b'],['a','c']];certain=[[[j,i] for j,raw in enumerate(g) for i,w in enumerate(words) if ''.join(key[u] for u in w)==raw] for g in groups];first={u for g in certain for u in words[g[0][1]]};all_support={u for g in certain for option,i in g for u in words[i]};assert first=={1} and all_support==set(key)=={0,1};target.write_text(source.replace(old,new),encoding='utf8')
note=Path('research/notes/E605_PRE_AUDIT_PROJECTION_CORRECTION.md');assert not note.exists();note.write_text('''# E605 pre-audit projection check correction

The original frozen auditor incorrectly required the key to equal the units in the first option-ordered witness of each group. E604 promises removal of assignments outside its selected supporting words, not a globally minimum key or the same option-ordered witness selection. A source-free counterexample has word0=b and word1=a, with groups{a,b} and{a,c}. The producer may select word0 thenword1; the first option-ordered witness is word1 for both. Both bindings are valid and support certain words.

V2 verifies the union of units in ALL fully bound supporting words plus queries equals the retained key. This independently checks absence of incidental unsupported bindings without imposing minimum-key semantics. All literal injection, group, query, count, provenance and paired-answer checks remain. Original auditor/protocol/source/producer/caps/results unchanged. The correction is frozen before any independent native audit; its preparation reads no native decision or key. The source-free counterexample is executed in the correction script. No failed native audit is asserted.
''',encoding='utf8');p=Path('data/metadata/E605_audit_projection_amendment_v2.json');assert not p.exists();paths=[target.as_posix(),note.as_posix(),Path(__file__).as_posix().replace(str(Path.cwd())+'\\','').replace('\\','/')];paths[-1]='tools/prepare_E605_audit_projection_correction.py';dump(p,dict(frozen_utc=datetime.now(timezone.utc).isoformat(),before_any_E605_independent_native_audit=True,producer_and_native_results_not_changed=True,native_answers_not_read_by_amendment=True,original_auditor_sha256=sha(original),source_free_counterexample_passed=True,bindings={s:sha(s) for s in paths}));registration_commit('E605_AUDIT_V2',paths+[p.as_posix()],'Correct pre-audit support projection check without requiring a minimum key');print(dict(status='PRE_AUDIT_CORRECTION_FROZEN',counterexample='PASS'))
