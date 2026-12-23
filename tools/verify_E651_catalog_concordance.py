"""Post-freeze exploratory numeric concordance; no new word/view selection."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
check_guard('E651_INDEPENDENT_MEDICAL_INDEX_AUDIT');assert load('results/E651/v1/SOURCE/independent_source_index_audit.json')['all_complete']
sp='results/E651/v1/SOURCE/summary.json';cp='results/E651/v1/SOURCE/codepoint_inventories.json';mp='results/LR078/v2/literal_metadata_blocks.json'
f=load('data/metadata/E651_source_output_freeze.json')['bindings'];old=load('results/LR078/report_artifact_manifest.json')['hashes'];verify_bindings({sp:f[sp],cp:f[cp],mp:old[mp]})
s=load(sp);points=load(cp);blocks=load(mp)['records']
def number(key):
    records=[r for r in blocks if r['key_literal']==key];assert len(records)==1;value=records[0]['raw_text'].partition(':')[2].strip();assert value.isascii() and value.isdigit();return int(value)
declared_tokens=number('00#VERS#LENGTH###');declared_characters=number('00#VERS#CLENGTH##');words_plus_numbers=s['counts'].get('WORD',0)+s['counts'].get('NUMBER',0);word_characters=sum(points['word_codepoints'].values())
p=Path('results/E651/v1/SOURCE/exploratory_catalog_concordance.json');assert not p.exists();dump(p,dict(status='CHECKED_NUMERIC_CONCORDANCE',posthoc_after_count_inspection=True,motivating_observation='Printed WORD363618 plus NUMBER1178 equals retained catalog LENGTH364796. No prior prediction, significance or algorithm identity claim.',declared_tokens=declared_tokens,declared_characters=declared_characters,word_plus_number_spans=words_plus_numbers,word_codepoints=word_characters,token_numbers_agree=words_plus_numbers==declared_tokens,character_numbers_agree=word_characters==declared_characters,source_field_meanings_not_proven_by_numeric_equality=True,no_accuracy_semantic_or_native_inference=True,bindings={x:sha(x) for x in [sp,cp,mp]}));print(dict(token_numbers_agree=words_plus_numbers==declared_tokens,character_numbers_agree=word_characters==declared_characters,word_codepoints=word_characters))
