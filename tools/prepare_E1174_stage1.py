"""Activate only original-source projection/fit scope after owned checks."""
from pathlib import Path
import sys,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1174_io as e

def main():
    assert not (R/e.OUT1).exists(),'Original source/fit scope already started'
    observed=e.load('data/metadata/E1174_stage1_scientific_checks.json');assert observed['tests']==12 and observed['all_passed'] and observed['after_prospective_support_amendment']
    paths=['experiments/E1174_UNCONDITIONED_RANDOM_ROWS_PROTOCOL.md','experiments/20261031_CYCLE18_RAW_ROW_CANDIDATE.md','tools/E1174_io.py','tools/prepare_E1174_stage1.py','tools/source_fit_E1174.py','tools/unconditioned_rows_oracle.py','tools/E1171.py','src/statistics/unconditioned_rows.py','src/statistics/nonempty_train_rows.py','src/statistics/random_row_density.py','src/statistics/random_row_evaluation.py','src/statistics/productive_q_words.py','tests/test_unconditioned_rows.py','tests/test_random_row_pipeline.py','data/metadata/E1174_stage1_scientific_checks.json','data/metadata/E1174_prospective_support_amendment.json','data/metadata/E1174_prefreeze_test_import_correction.json','data/metadata/CYCLE18_E719_source_history.json','data/metadata/CYCLE18_unconditioned_ZL_frame_history.json','data/metadata/CYCLE18_unconditioned_IT_frame_history.json','data/metadata/folio_split.json','data/metadata/E005_development_folds.json']
    bindings={p:e.sha(p) for p in paths};assert not set(bindings)&set(e.SOURCES)
    e.write(e.REG1,dict(study='E1174',stage='SOURCE_FIT_ONLY',status='FROZEN_BEFORE_ORIGINAL_SOURCE_HASH_READ',sources=e.SOURCES,passes_per_file=dict(producer=1,auditor=1),bindings=bindings,query_effects_or_native_cohorts_not_authorized_yet=True,cost_gate_and_stage2_freeze_required=True,authority='Existing continuous routine eligible TRAIN research authorization; not protected standing-VAL authority',old_scopes_unchanged=True))
    print('E1174 source/fit scope READY; 6 original passes UNUSED; no cost/native launch grant',flush=True)
if __name__=='__main__':main()
