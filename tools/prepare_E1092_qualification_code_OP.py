from pathlib import Path
import ast
R=Path(__file__).resolve().parents[1]
t=(R/'tools/qualify_E1088_OP.py').read_text().replace('E1088','E1092').replace('whole_hand_page2','whole_hand_page3').replace('page2','page3').replace('wholepage2','wholepage3')
t=t.replace('from tools.E1092_lifecycle import semantic_check','from tools.E1092_semantic_qualification import run as semantic_qualification')
t=t.replace("name in ['two','three']","name in ['three','four']").replace("name=='two'","name=='three'").replace("flow('two'","flow('three'")
t=t.replace("w['physical_PDF_page']==2","w['physical_PDF_page']==3").replace("validate(z,'A',2)","validate(z,'A',3)")
start=t.index('entry=dict(');end=t.index('# The exact production binding verifier',start)
t=t[:start]+'semantic_qualification(positive,check)\n'+t[end:]
ast.parse(t);(R/'tools/qualify_E1092_OP.py').open('x',encoding='utf8').write(t)
print('E1092 new owned qualification prepared; no reader execution or source calls.')
