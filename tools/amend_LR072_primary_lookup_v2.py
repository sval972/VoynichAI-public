from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from tools.research_checkpoint_helpers import registration_commit
verify_bindings(load('data/metadata/LR072_preregistration.json')['bindings']);paths=['tools/amend_LR072_primary_lookup_v2.py','literature/raw/LR072_support_table_search.json','literature/raw/LR072_regin_primary.json'];m=Path('data/metadata/LR072_primary_lookup_amendment_v2.json');assert not m.exists();dump(m,dict(created_utc=datetime.now(timezone.utc).isoformat(),before_added_venue_neutral_search=True,reason='Initial venue-constrained Compact-Table query did not retrieve intended source; Regin primary PDF open returned403. Preserve both rather than infer paper absence or algorithm identity.',bindings={x:sha(x) for x in paths},added_query='"Compact-Table" "Reversible Sparse Bit-Sets"',added_primary_domains=['arxiv.org','link.springer.com'],maximum_total_queries=3,maximum_total_primary_opens=3,maximum_images=0,original_searches_and_failed_open_preserved=True,no_fourth_query_or_open_without_new_registration=True,no_native_outcome_or_solver_design_changed=True));registration_commit('LR072V2',paths+[m.as_posix()],'Preserve initial prior-art delivery limits and bound one venue-neutral primary lookup')
