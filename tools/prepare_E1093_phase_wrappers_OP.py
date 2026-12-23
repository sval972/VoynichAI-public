from pathlib import Path
import ast
R=Path(__file__).resolve().parents[1]
base="from pathlib import Path\nimport sys\nR=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))\n"
for phase,call in [('freeze','freeze()'),('launch','launch()'),('final','final()')]:
    t=base+'from tools.E1093_lifecycle import '+phase+'\n'+call+'\n';ast.parse(t);(R/f'tools/run_E1093_{phase}_OP.py').open('x',encoding='utf8').write(t)
for flow in ['controller_TEXT','controller_BINARY','bundled_TEXT','bundled_BINARY']:
    t=base+'from tools.E1093_lifecycle import flow_intent\nflow_intent('+repr(flow)+')\n';ast.parse(t);(R/f'tools/prepare_E1093_{flow}_OP.py').open('x',encoding='utf8').write(t)
print('E1093 fixed phase/flow wrappers prepared; no runtime trial/source.')
