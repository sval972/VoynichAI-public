from pathlib import Path
R=Path(__file__).resolve().parents[1]
s=(R/'tools/run_E792.py').read_text().replace('E792','E794')
s=s.replace("read('data/raw/external_methods/E789/00_entity.bin'))","read('data/raw/external_methods/E789/00_entity.bin'),read('data/raw/external_methods/E792/00_entity.bin'))")
s=s.replace("kind='descriptive_metadata'","kind='compound_structure_metadata'").replace('ONE_METADATA_REQUEST_COMPLETED_NO_FOLLOWUP','ONE_STRUCTURE_REQUEST_COMPLETED_NO_FOLLOWUP')
with (R/'tools/run_E794.py').open('x',encoding='utf8') as f:f.write(s)
with (R/'tools/run_E794_network_authorized.py').open('x',encoding='utf8') as f:f.write((R/'tools/run_E792_network_authorized.py').read_text().replace('E792','E794'))
print('E794 source-free runner construction complete')
