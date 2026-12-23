from pathlib import Path
def create(name,text):
    p=Path('tools')/name;assert not p.exists();p.write_text(text,encoding='utf8')
s=Path('tools/acquire_E444_reference_tile.py').read_text(encoding='utf8').replace('E444','E454').replace('E454_TRAIN_reference','E454_TRAIN_whole_processed').replace('P1_uv_reference.jpg','whole_uv_candidate.jpg');create('acquire_E454_whole_processed_source.py',s)
s=Path('tools/verify_E444_reference_tile.py').read_text(encoding='utf8').replace('E444','E454').replace('E454_REFERENCE_ACQUISITION','E454_WHOLE_PROCESSED_ACQUISITION');create('verify_E454_whole_processed_source.py',s)
s=Path('tools/freeze_E444_sources.py').read_text(encoding='utf8').replace('E444','E454').replace('E454_TRAIN_reference','E454_TRAIN_whole_processed');create('freeze_E454_sources.py',s)
print('E454 entrypoints derived, prior source evidence preserved')
