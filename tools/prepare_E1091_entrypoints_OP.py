from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1]
for phase in ['freeze','launch','final','prepare','record']:
    text="from pathlib import Path\nimport sys\nR=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))\nfrom tools.E1091_lifecycle import "+phase+"\n"+phase+"()\n";(R/('tools/run_E1091_'+phase+'_OP.py')).open('x',encoding='utf8',newline='\n').write(text)
print('E1091 phase entrypoints prepared; real final controller tag is OP_E1091_final_v1, no source callback.')
