from pathlib import Path
import sys,json,importlib.metadata as m
names=['pip','setuptools','wheel','torch','torchvision','numpy','Pillow','scipy','protobuf','coremltools','sympy','tqdm','packaging','attrs','cattrs','pyaml','PyYAML','jsonschema','lxml','requests','click','regex','jinja2','python-bidi','scikit-learn','scikit-image','shapely','pyarrow','htrmopo','lightning','torchmetrics','threadpoolctl','platformdirs','rich','iso639-lang']
out={}
for name in names:
    try:
        d=m.distribution(name);out[name]=dict(version=d.version,metadata_root=str(d.locate_file('')),requires=d.requires)
    except m.PackageNotFoundError:out[name]=None
p=Path(sys.argv[1]);assert not p.exists();p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(dict(python=sys.version,executable=sys.executable,base_executable=sys._base_executable,packages=out),indent=2),encoding='utf8')
print(dict(python=sys.version.split()[0],packages={k:v['version'] if v else None for k,v in out.items()}))
