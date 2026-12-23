from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import dump
dump(Path('results/E162/v1/interrupted_summary.json'),dict(status='incomplete_IO_failure',last_saved_round=420,attempted_checkpoint_round=440,verified_prefix_new_updates_per_arm=14080,unsaved_rounds=20,planned_endpoint=600,planned_final_outputs=1248,actual_final_outputs=0,full_budget_completed=False,primary_prediction_cannot_pass=True,reading_and_refusal_endpoint_not_estimated=True,no_final_evaluation=True,failed_archive_preserved=True,CAL_FINAL_author_test_native_exposed=False))
