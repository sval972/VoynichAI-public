from pathlib import Path
R=Path(__file__).resolve().parents[1]
for name,fn in [('freeze','freeze'),('launch','launch'),('preflight','actual'),('prepare_reading','prepare'),('record_reading','record')]:
 (R/'tools'/('OP011_metadata_'+name+'_OP.py')).open('x',encoding='utf8',newline='\n').write("from pathlib import Path\nimport sys\nR=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))\nfrom tools.OP011_metadata_lifecycle import "+fn+'\n'+fn+'()\n')
print('OP011 metadata-only phase wrappers prepared.')
