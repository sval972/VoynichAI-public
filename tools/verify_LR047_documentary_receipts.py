from pathlib import Path
import sys,re
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
reg=load('data/metadata/LR047_preregistration.json');verify_bindings(reg['bindings']);R=Path('results/LR047/v1');receipt=load(R/'review_receipt.json');assert receipt['counts']=={k:sum(z[k] for z in receipt['requests']) for k in ['queries','opens','finds']}==dict(queries=3,opens=4,finds=2)
for k in receipt['counts']:assert receipt['counts'][k]<=reg['maximum_'+k]
for z in receipt['requests']:assert sha(z['raw'])==z['raw_sha256'] and isinstance(load(z['raw']),str)
source=load('literature/raw/LR047_web_call2.json');assert 'L276@P7: Extraction and Post-Processing' in source and 'L280@P7:' in source and 'L282@P7:' in source and 'Internal Error' in source
assert receipt['source_synthesis_sha256']==sha(receipt['source_synthesis_path']);count=len(re.findall(r'\S+',Path(receipt['source_synthesis_path']).read_text('utf8').split('\n\n')[1]));assert count==receipt['primary_synthesis_whitespace_words'] and count<120 and receipt['verbatim_quotes']==0 and receipt['exact_row_processing_version_binding']==receipt['black_exterior_function_and_causation']=='UNKNOWN';assert receipt['predictions']==dict(D1='PARTIAL_DOCUMENTARY',D2='DOCUMENTED_GENERAL_PROXY_FILL',D3='UNKNOWN',D4='PASS') and receipt['local_downloads']==receipt['ordinary_requests']==receipt['graphic_views']==receipt['native_or_protected_research_values']==0 and receipt['pdf_binary_hash_not_acquired']
dump(R/'independent_validation.json',dict(status='pass',counts=receipt['counts'],four_returned_webtext_hashes_checked=True,source_section_mask_fill_claim_locations_preserved=True,exact_selected_row_version_binding_unknown=True,source_synthesis_words=count,source_quotes=0,additional_report_primary_claim_budget_remaining_words=200-count,raw_body_semantic_historical_truth_not_automatically_verified=True,predictions=receipt['predictions'],protected_native_no_new_images_or_data=True));print(load(R/'independent_validation.json'))
