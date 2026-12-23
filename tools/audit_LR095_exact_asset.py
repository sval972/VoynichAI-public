from pathlib import Path
from hashlib import sha256
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings

def main():
    for name in ['LR095_preregistration','LR095_code_freeze','LR095_output_freeze','LR095_audit_code_freeze']:
        verify_bindings(load('data/metadata/'+name+'.json')['bindings'])
    p=load('data/metadata/LR095_preregistration.json');out=Path('results/LR095/v1')
    r=load(out/'run_receipt.json');assert r==load('data/raw/external_images/LR095/receipt.json')
    assert r['get_attempts']==1 and r['requested_url']==p['url'] and r['visual_views']==0
    assert r['status']==200 and r['content_type']=='image/jpeg' and not r['image_admitted']
    s=r['stream'];assert not s['complete'] and not s['eof_seen'] and s['termination']=='incomplete_read'
    path=Path(s['path']);assert path.as_posix()==r['raw_path']
    assert path.stat().st_size==r['bytes']==s['retained_bytes']==2162688
    assert sha(path)==r['sha256']==s['sha256'] and s['retained_bytes']<=p['body_cap']
    assert s['exception']['partial_supplied_bytes']==s['exception']['partial_written_bytes']==0
    assert s['exception']['partial_unretained_bytes']==0 and not (out/'full_verified.jpg').exists()
    note=load(out/'runtime_reader_note.json')
    assert 'raise IncompleteRead(b\'\'.join(value)) from exc' in note['selected_function_source']['_read_chunked']
    assert note['actual_additional_lost_byte_count']=='UNKNOWN' and not note['actual_LR095_nested_cause_retained']
    dump(out/'independent_audit.json',dict(all_complete=True,acquisition_success=False,image_admitted=False,
        requests=1,visual_views=0,retained_prefix_bytes=r['bytes'],retained_prefix_sha256=r['sha256'],
        outer_exception_partial_supplied=0,outer_exception_partial_unretained=0,
        actual_nested_cause_not_recorded=True,additional_internally_buffered_byte_loss='UNKNOWN',
        OP004_direct_exception_fixture_results_unchanged=True,no_retry_or_decode=True,
        no_caption_or_species_truth=True))
    print(load(out/'independent_audit.json'))

if __name__=='__main__':main()
