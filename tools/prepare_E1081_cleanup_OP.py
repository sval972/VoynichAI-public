from pathlib import Path
R=Path(__file__).resolve().parents[1]
t=(R/'tools/qualify_E1069_response_cleanup.py').read_text().replace('E1069','E1081').replace("s=io.read(io.SPEC);unraisable=[]", "s=dict(io.read(io.SPEC),url=io.read(io.SPEC)['targets'][0]['url']);unraisable=[]")
with(R/'tools/qualify_E1081_response_cleanup.py').open('x',encoding='utf8',newline='\n')as f:f.write(t)
print('E1081 exact source-free response-finally qualification prepared; no requests.')
