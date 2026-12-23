from pathlib import Path
from datetime import datetime,timezone
import sys,ast
sys.path.insert(0,str(Path.cwd()))
import cv2,numpy,PIL
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers import registration_commit
from tools.E563_control_cases import control_cases
original=Path('tools/verify_E441_source_free_registration.py').read_text(encoding='utf8');text=original.replace('E441','E563').replace('E563_completed_outputs_binding_v1.json','E563_output_freeze.json').replace('E563_OpenCV_runtime_v1.json','E563_runtime.json').replace("runtime['version']","runtime['cv2_version']").replace("s['cases']==5","s['cases']==6").replace("assert 'Ran 8 tests' in (o/'fixtures.stderr.txt').read_text(encoding='utf8')","assert s['P1']=='PASS_12_FIXTURES'").replace('E563_SYNTHETIC_REGISTRATION_guard.json','E563_UNSIGNED_OPTICAL_SYNTHETIC_CONTROLS_guard.json')
start=text.index("    r=o/name;row=load(r/'metrics.json');");end=text.index("    with np.load(r/'fitted_candidate.npz'",start)
replacement='''    r=o/name;row=load(r/'metrics.json')
    with Image.open(row['source_path']) as im:
        assert im.n_frames==1;rawpixels=np.asarray(im,dtype=np.uint16).copy()
    with Image.open(row['target_path']) as im:assert im.mode=='RGB';target=np.asarray(im.convert('L')).copy()
    from tools.E563_control_cases import control_cases
    planted={x[0]:x for x in control_cases()}[name][1].astype(np.uint16)*211+1234;assert np.array_equal(rawpixels,planted) and rawpixels.shape==target.shape==(512,512) and sha(row['source_path'])==row['source_sha256'] and sha(row['target_path'])==row['target_sha256']
    values=sorted(int(x) for line in rawpixels for x in line);low_rank=(len(values)-1)//100;high_rank=((len(values)-1)*99+99)//100;low=values[low_rank];high=values[high_rank]
    if row['status']=='REFUSED_FIXED_CONTRAST_FLAT':
        assert name=='negative_blank' and high==low and not row['positive'] and row['registered_prediction_met'];out.append(dict(case=name,status=row['status'],prediction_met=True));continue
    expected=[[min(high-low,max(0,int(v)-low))*255//(high-low) for v in line] for line in rawpixels]
    with Image.open(row['working_source_path']) as im:assert im.mode=='L';source=np.asarray(im).copy()
    assert np.array_equal(source,expected) and row['tone']['low_value']==low and row['tone']['high_value']==high and row['tone']['low_rank']==low_rank and row['tone']['high_rank']==high_rank and sha(row['working_source_path'])==row['working_source_sha256']
    frozen=load(r/'fit_before_checks.json');assert frozen['check_metrics_not_yet_evaluated'] and frozen['fit_uses_even_grid_cells_only'];assert sha(frozen['candidate_path'])==frozen['sha256']==row['candidate_sha256'];replay=prepare_pair(source,target)
'''
text=text[:start]+replacement+text[end:];ast.parse(text);audit=Path('tools/verify_E563_controls.py');assert not audit.exists();audit.write_text(text,encoding='utf8')
runtime=Path('data/metadata/E563_runtime.json');assert not runtime.exists();extensions=[p for p in Path(cv2.__file__).parent.glob('*.pyd')];assert extensions;dump(runtime,dict(UTC=datetime.now(timezone.utc).isoformat(),cv2_version=cv2.__version__,numpy_version=numpy.__version__,Pillow_version=PIL.__version__,native_extensions=[dict(path=p.as_posix(),bytes=p.stat().st_size,sha256=sha(p)) for p in extensions]))
note=Path('logs/E563_pre_registration_fixture_correction.md');assert not note.exists();note.write_text('The twelve initial source-free tests produced three errors because Pillow omitted the default SamplesPerPixel tag. Original fixture source and stderr are retained. The synthetic writer now explicitly sets tag277=1. Production reader remains unchanged and strict; all twelve fixtures pass. No native optical pixel was opened.\n',encoding='utf8')
paths=['experiments/E563_UNSIGNED_OPTICAL_GEOMETRY_QUALIFICATION_PROTOCOL.md','src/imaging/single_strip_u16.py','tests/test_single_strip_u16.py','src/imaging/bounded_classic_tiff_directory.py','src/imaging/affine_frame_registration.py','tools/E442_image_frames.py','tools/E441_synthetic_frames.py','tools/E563_control_cases.py','tools/run_E563_controls.py','tools/verify_E563_controls.py','tools/verify_E441_source_free_registration.py','tools/freeze_E563_outputs.py','tools/prepare_E563_registration.py',runtime.as_posix(),note.as_posix(),'logs/E563_pre_registration_fixture_v1.py','logs/E563_pre_registration_fixture_v1.stderr.txt','literature/raw/E563_TIFF6_spec_web_representation.json','results/E562/retention_validation.json'];target=Path('data/metadata/E563_preregistration.json');assert not target.exists();dump(target,dict(frozen_utc=datetime.now(timezone.utc).isoformat(),before_source_free_control_generation_and_any_native_pixel=True,bindings={s:sha(s) for s in paths},cases=[x[0] for x in control_cases()],source_free_only=True,maximum_seconds=120,maximum_manual_views=0,positive_true_max_displacement_limit=2,independent_scalar_tolerance=1e-10));registration_commit('E563',paths+[target.as_posix()],'Freeze unsigned16 optical geometry controls and unchanged affine matcher before native pixels')
