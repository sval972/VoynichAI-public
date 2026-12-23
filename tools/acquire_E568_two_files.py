from pathlib import Path
from datetime import datetime,timezone
import sys,runpy,time,unittest
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
p=load('data/metadata/E568_acquisition_binding.json');verify_bindings(p['bindings']);suite=unittest.defaultTestLoader.discover('tests',pattern='test_range_chunk_integrity.py');r=unittest.TextTestRunner(verbosity=2).run(suite);assert r.wasSuccessful() and r.testsRun==10;raw=Path('data/raw/E568_two_raw_labels');raw.mkdir(parents=True,exist_ok=False);rows=[];started=time.monotonic();failure=None
try:
    for spec in p['sources']:
        if time.monotonic()-started>=p['max_phase_seconds'] or Path(spec['stop_marker']).exists():raise TimeoutError('Global phase/stop bound')
        runpy.run_path('tools/E568_download_one_bound_file.py',init_globals={'SOURCE_SPEC':spec},run_name='__main__');manifest=load(spec['result_directory']+'/source_manifest.json');rows.append(dict(identity=spec['identity'],manifest=spec['result_directory']+'/source_manifest.json',status=manifest['status'],bytes=manifest.get('bytes'),raw_path=manifest.get('raw_path')))
        if manifest['status']!='COMPLETE_CONDITIONAL_RANGE_ASSEMBLY_PREFIX_AGREES':raise RuntimeError('Acquisition incomplete; no new source replacement')
except Exception as error:failure=dict(type=type(error).__name__,message=str(error));raise
finally:dump(Path('results/E568/acquisition_summary.json'),dict(UTC=datetime.now(timezone.utc).isoformat(),status='BOTH_COMPLETE' if len(rows)==2 and failure is None else 'INCOMPLETE_PRESERVED',rows=rows,failure=failure,seconds=time.monotonic()-started,no_pixels_decoded=True))
