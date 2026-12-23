from pathlib import Path
text=Path('tools/verify_E591_historical_leaves.py').read_text(encoding='utf8').replace("['data/metadata/E591_preregistration.json','data/metadata/E591_output_freeze.json']","['data/metadata/E591_preregistration.json','data/metadata/E591_output_freeze.json','data/metadata/E591_decode_recovery_v1_preregistration.json','data/metadata/E591_decode_recovery_v1_output_freeze.json']").replace("out=Path('results/E591/v1')","out=Path('results/E591/decode_recovery_v1')").replace("image.n_frames==1","getattr(image,'n_frames',1)==1 and not getattr(image,'is_animated',False)")
text=text.replace("check_guard('E591_FIXED_HISTORICAL_IMAGE_ACQUISITION');", "check_guard('E591_FIXED_HISTORICAL_IMAGE_ACQUISITION');check_guard('E591_SAVED_JPEG_DECODE_RECOVERY_V1');")
text += "\nassert 'Ran 7 tests' in (out/'fixtures.stderr.txt').read_text(encoding='utf8')\n"
p=Path('tools/verify_E591_decode_recovery_v1.py');assert not p.exists();p.write_text(text,encoding='utf8')
