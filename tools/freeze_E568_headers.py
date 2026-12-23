from pathlib import Path
from datetime import datetime,timezone
from email.message import Message
import sys,re,unittest
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
from src.corpus.range_chunk_integrity import validate_response,planned_ranges
from src.imaging.bounded_classic_tiff_directory import inspect_prefix
from src.imaging.bounded_tiff_text_fields import selected_text
from src.imaging.single_strip_u16 import layout
p=load('data/metadata/E568_preregistration.json');verify_bindings(p['bindings']);check_guard('E568_TWO_FIXED_PREFIX_REQUESTS');suite=unittest.defaultTestLoader.loadTestsFromNames(['tests.test_bounded_classic_tiff_directory','tests.test_single_strip_u16','tests.test_bounded_tiff_text_fields']);test=unittest.TextTestRunner(verbosity=2).run(suite);assert test.wasSuccessful() and test.testsRun==34;rows=[]
for q,r in zip(p['requests'],load('results/E568/prefix_request_summary.json')['requests']):
    item=dict(identity=q['identity'],expected_filename=q['expected_filename'],doc_id=q['doc_id'],admission='REFUSED_OR_UNKNOWN')
    try:
        assert r['status']=='SAVED_BOUNDED_PREFIX_NOT_YET_ADMITTED' and sha(r['raw_path'])==r['sha256'];headers=r['response_headers'];match=re.fullmatch(r'bytes 0-65535/([0-9]+)',headers.get('Content-Range',''));assert match;total=int(match[1]);assert 65536<total<=p['max_total_bytes'];validate_response(r['HTTP_status'],headers,0,65535,total);assert r['bytes']==65536;message=Message();message['Content-Disposition']=headers.get('Content-Disposition','');assert message.get_filename()==q['expected_filename'];assert headers.get('Last-Modified');prefix=Path(r['raw_path']).read_bytes();meta=layout(prefix,total);assert [meta['width'],meta['height']]==p['expected_dimensions'];parsed=inspect_prefix(prefix);texts=selected_text(prefix);plan=planned_ranges(total,8388608);assert len(plan)<=16;item.update(admission='QUALIFIED_DECLARED_IDENTITY_AND_LAYOUT_ONLY',raw_prefix_path=r['raw_path'],prefix_SHA256=r['sha256'],total_bytes=total,last_modified=headers['Last-Modified'],source_URL=r['final_URL'],layout=meta,first_directory=parsed,technical_text=texts,range_plan=[dict(index=i,start=a,end=b) for i,(a,b) in enumerate(plan)],actual_page_and_band_physics_unverified=True)
    except Exception as error:item.update(error=dict(type=type(error).__name__,message=str(error)))
    rows.append(item)
out=Path('results/E568/header_readiness.json');freeze=Path('data/metadata/E568_header_output_freeze.json');assert not out.exists() and not freeze.exists();P1=all(r['admission']=='QUALIFIED_DECLARED_IDENTITY_AND_LAYOUT_ONLY' for r in rows);dump(out,dict(P1=P1,rows=rows,fixtures=34,no_new_pixels=True,no_replacement_if_failure=True));paths=[s.as_posix() for s in Path('literature/raw/E568/prefix_v1').rglob('*') if s.is_file()]+['results/E568/prefix_request_summary.json',out.as_posix()];dump(freeze,dict(frozen_utc=datetime.now(timezone.utc).isoformat(),before_independent_header_audit_or_full_transfer=True,bindings={s:sha(s) for s in paths}));print(dict(P1=P1,rows=[(r['identity'],r['admission'],r.get('total_bytes')) for r in rows]))
