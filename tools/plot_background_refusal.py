from pathlib import Path
import os
os.environ['MPLCONFIGDIR']=str(Path('cache/matplotlib').resolve())
import json
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
O=Path('results/E156/v1');strata=json.loads((O/'strata.json').read_text(encoding='utf-8'));families=['constant','horizontal_ramp','vertical_ramp','Gaussian_noise'];amps=[0,8,24,64];fig,axes=plt.subplots(1,2,figsize=(10,4.5),layout='constrained')
for ax,mode in zip(axes,['greedy','beam32']):
 values=np.array([[next(z['nonempty_outputs'] for z in strata if (z['arm'],z['mode'],z['family'],z['amplitude'])==('paired',mode,f,A)) for A in amps] for f in families]);ax.imshow(values,vmin=0,vmax=4,cmap='OrRd',aspect='auto');ax.set_xticks(range(4),amps);ax.set_yticks(range(4),['Uniform gray','Horizontal shading','Vertical shading','Random noise']);ax.set_xlabel('Amplitude (pixel-intensity scale)');ax.set_title(mode+' — nonempty answers / 4 lengths')
 for y in range(4):
  for x in range(4):ax.text(x,y,str(values[y,x]),ha='center',va='center',color='white' if values[y,x]>=3 else 'black')
fig.suptitle('Frozen reader emits characters on constructed backgrounds with no writing inserted');fig.savefig(O/'background_refusal.png',dpi=170);plt.close(fig)
