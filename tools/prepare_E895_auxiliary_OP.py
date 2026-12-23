from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E894_io as io
r=io.read('data/metadata/E895_preregistration.json');old=io.read(r['original_configuration_path']);a=io.read('results/E893/v1/independent_audit.json');provenance={p:h for p,h in a['bindings'].items()if p.startswith(r['original_run_root']+'/')};paths=['data/metadata/E888_preregistration.json',old['inventory_source'],old['supplemental_inventory_source']];bindings={p:io.sha(p)for p in paths}
for p,h in provenance.items():assert io.sha(p)==h,p
io.write('data/metadata/E895_auxiliary_inputs.json',dict(utc=io.now(),original_run_provenance_bindings=provenance,inventory_metadata_bindings=bindings,ordered_software_read_roots=old['ordered_canonical_sites'],identity_planning_only_no_retained_scores_or_BPE_semantic_parse=True));print('E895 exact old process and software-metadata inputs declared; no scores interpreted')
