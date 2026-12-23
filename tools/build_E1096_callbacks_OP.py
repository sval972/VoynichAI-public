from pathlib import Path
import ast
R=Path(__file__).resolve().parents[1]
for stem in ['transport','projection_A','projection_B']:
    t=(R/('tools/E1095_'+stem+'.py')).read_text().replace('E1095','E1096');ast.parse(t);(R/('tools/E1096_'+stem+'.py')).open('x',encoding='utf8').write(t)
print('E1096 fresh source-free transport/byte-view collector methods prepared; no E1095 pipeline call or source access.')
