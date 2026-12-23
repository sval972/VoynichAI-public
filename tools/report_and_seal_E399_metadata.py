from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard,seal
reg=load('data/metadata/E399_preregistration.json');verify_bindings(reg['bindings'])
for tag in ['E399_metadata_fetch_v1','E399_metadata_verify_v1']:check_guard(tag)
a=load('results/E399/v1/metadata_validation.json');assert a['status']=='pass' and a['parsed']['values']['bytes']==35503947 and a['parsed']['values']['revision']=='e11965909ba89dea89476f665fc4d8541b0bf7a1' and a['parsed']['readiness']=='READY_AS_STATED'
assert load('results/E399/v1/fixture_test_receipt.json')['test_count']==7
report='reports/E399_CATMUS_ACQUISITION_METADATA_REPORT.md';t=Path(report).read_text(encoding='utf8');assert all('**'+k+'.**' in t for k in ['Question','Approach','Findings','Limitations','Next step']);summary=t.split('**New package summary.** ')[1].split('\n\n')[0];assert len(summary.split())<=120
dump(Path('results/E399/retention_validation.json'),dict(status='pass',metadata_versions_and_failed_web_click_preserved=True,budget_actual=dict(web_clicks=1,web_opens=2,ordinary_metadata_GETs=2,dataset_downloads=0,views=0,label_reads=0),all_budgets_closed=True,package_summary_words=len(summary.split()),quote_words=0,file_content_hash_unknown=True,selective_column_documentation_unknown=True))
bindings=dict(reg['bindings']);bindings['data/metadata/E399_preregistration.json']=sha('data/metadata/E399_preregistration.json');raw=[p.as_posix() for p in Path('literature/raw/E399').glob('*') if p.is_file()]+['literature/raw/E399_web_call1.json']
note='E399 selected CATMuS metadata: exact repository revision and 35,503,947-byte advertised TRAIN file/public route verified, seven refusal fixtures pass. M1/M4 PASS, M2 READY_AS_STATED, M3 UNKNOWN due to truncated documentation; binary hash unknown. Two metadata GETs, no dataset/labels/images; storage guards clean. Next acquisition-only byte/footer phase and synthetic selective-read fixture before split/labels.'
print(dict(status='sealed',paths=seal('E399',report,note,raw+['tests/test_E399_metadata_parser.py'],'Selected public dataset metadata, no binary acquisition, labels or recognition',bindings)))
