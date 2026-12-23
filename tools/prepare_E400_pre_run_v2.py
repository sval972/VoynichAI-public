from pathlib import Path
a=Path('tools/E400_acquisition.py').read_text(encoding='utf8')
old="h in ['huggingface.co','files.pythonhosted.org']"
new="(h=='pypi.org' and u.path=='/pypi/pyarrow/20.0.0/json' and not u.query) or h in ['huggingface.co','files.pythonhosted.org']"
assert a.count(old)==1;out=Path('tools/E400_acquisition_v2.py');assert not out.exists();out.write_text(a.replace(old,new),encoding='utf8')
b=Path('tools/run_E400_catmus_acquisition.py').read_text(encoding='utf8')
old="verify_bindings(reg['bindings']);start=time.perf_counter()"
new="verify_bindings(reg['bindings']);verify_bindings(load('data/metadata/E400_metadata_host_fix_v2.json')['bindings']);start=time.perf_counter()"
assert b.count(old)==1;b=b.replace(old,new).replace('from tools.E400_acquisition import','from tools.E400_acquisition_v2 import')
out=Path('tools/run_E400_catmus_acquisition_v2.py');assert not out.exists();out.write_text(b,encoding='utf8')
