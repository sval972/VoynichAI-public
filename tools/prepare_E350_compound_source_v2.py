from pathlib import Path
old=Path('tools/acquire_E350_central_illustrations.py').read_text(encoding='utf-8')
assert old.count("data/metadata/E350_preregistration.json")==1 and old.count("results/E350/v1")==1
new=old.replace('data/metadata/E350_preregistration.json','data/metadata/E350_preregistration_v2.json').replace('results/E350/v1','results/E350/v2').replace("reg['crop_normalized']","s['crop_normalized']")
target=Path('tools/acquire_E350_compound_illustrations_v2.py');assert not target.exists();target.write_text(new,encoding='utf-8')
print('E350 v2 source adapter prepared without requests or pixels')
