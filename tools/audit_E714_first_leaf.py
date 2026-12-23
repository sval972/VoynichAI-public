"""Mechanical audit of failed acquisition; no visual interpretation or retry."""
from pathlib import Path
import sys,hashlib
from PIL import Image
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings

def main():
    for name in ['E714_preregistration','E714_code_freeze','E714_images_freeze','E714_audit_code_freeze']:
        verify_bindings(load('data/metadata/'+name+'.json')['bindings'])
    p=load('data/metadata/E714_preregistration.json');r=load('results/E714/v1/acquisition_and_views.json')
    assert r['fixtures']==8 and len(r['receipts'])==2 and not r['success']
    assert r['views_opened']==0 and r['derivatives']==[]
    for i,record in enumerate(r['receipts']):
        assert record['requested_url']==p['urls'][i] and record['expected_dimensions']==p['expected_dimensions'][i]
        path=Path(record['path']);assert sha(path)==record['sha256'] and path.stat().st_size==record['bytes']
    overview=r['receipts'][0];assert overview['status']==200 and overview['failure'] is None
    with Image.open(overview['path']) as im:
        im.load();assert list(im.size)==[706,1024] and im.mode=='RGB' and im.format=='JPEG'
        assert hashlib.sha256(im.tobytes()).hexdigest()==overview['decoded_pixel_sha256']
    failure=r['receipts'][1];assert failure['status']==200
    assert 'IncompleteRead' in failure['failure'] and '1654784 bytes read' in failure['failure']
    assert failure['bytes']==0 and failure['sha256']==hashlib.sha256(b'').hexdigest()
    dump(Path('results/E714/v1/independent_audit.json'),dict(
        all_complete=True,acquisition_success=False,caption_control_ready=False,
        successful_overview_bytes=overview['bytes'],successful_overview_sha256=overview['sha256'],
        failed_full_transfer_http_status=200,exception_reported_partial_bytes=1654784,
        failed_full_partial_bytes_retained=0,partial_bytes_lost_by_exception_handling=True,
        acquisition_preservation_protocol_not_fully_met=True,
        decoded_overview_dimensions_verified=True,source_canvas_selection_verified=True,
        requests=2,visual_views=0,derivatives=0,no_retry=True,no_caption_or_species_claim=True,
        mechanical_verification_only=True))
    print(load('results/E714/v1/independent_audit.json'))

if __name__=='__main__':main()
