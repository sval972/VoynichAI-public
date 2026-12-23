"""One posthoc follow-up of the unmatched catalog character label; no view change."""
from pathlib import Path
from datetime import datetime,timezone
import sys,gzip,json
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
old=Path('results/E651/v1/SOURCE/exploratory_catalog_concordance.json');d=load(old);verify_bindings(d['bindings'])
scope=Path('data/metadata/E651_catalog_numeric_followup_scope.json');assert not scope.exists();dump(scope,dict(utc=datetime.now(timezone.utc).isoformat(),before_NUMBER_codepoint_count=True,posthoc=True,one_question='Does adding NUMBER-span codepoints to WORD codepoints reproduce retained CLENGTH? Retain either answer; no alternative subset or normalization.',bindings={old.as_posix():sha(old),'tools/verify_E651_catalog_numeric_followup.py':sha(__file__)}))
chars=0;tokens=0
with gzip.open('results/E651/v1/SOURCE/all_spans.jsonl.gz','rt',encoding='utf8') as f:
    for line in f:
        r=json.loads(line)
        if r['kind']=='NUMBER':chars+=len(r['text']);tokens+=1
value=d['word_codepoints']+chars;p=Path('results/E651/v1/SOURCE/exploratory_numeric_codepoint_followup.json');assert not p.exists();dump(p,dict(status='CHECKED_EXPLORATORY_NUMERIC_FOLLOWUP',number_spans=tokens,number_codepoints=chars,word_plus_number_codepoints=value,declared_character_count=d['declared_characters'],agrees=value==d['declared_characters'],posthoc_not_a_frozen_prediction=True,no_tokenization_or_source_change=True,no_provider_algorithm_identity_or_accuracy_claim=True));print(dict(number_codepoints=chars,agrees=value==d['declared_characters']))
