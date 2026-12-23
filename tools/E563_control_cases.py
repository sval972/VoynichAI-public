import numpy as np
from PIL import Image
from tools.E441_synthetic_frames import cases,texture
def control_cases():
    rows=cases();a=texture(441005);target=np.asarray(Image.fromarray(a).transpose(Image.Transpose.ROTATE_270)).copy();rows.append(('positive_quarter_turn',a,target,np.array([[0,-1,511],[1,0,0]],dtype=float),True));return rows
