from pathlib import Path
p=Path('tests/test_local_pixel_reader.py');p.write_text(p.read_text(encoding='utf-8-sig').replace('np.row_stack','np.vstack'),encoding='utf-8')
