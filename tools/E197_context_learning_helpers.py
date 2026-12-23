"""E197 frozen same-parameter context by geometry; reused source-free rows."""
from tools.E190_pixel_geometry_helpers import dataset,order,checkpoint_arrays
from src.imaging.context_pixel_reader import ContextPixelReader
from src.imaging.local_pixel_reader import pixels,optimizer
import torch
ARMS={'near_wide':('near','wide'),'near_mixed':('near','mixed'),'wide_wide':('wide','wide'),'wide_mixed':('wide','mixed')}
def input_tensor(context,row,device='cuda'):
 return torch.tensor(pixels(row['raster']),dtype=torch.float32,device=device)
def models():return {a:ContextPixelReader(c,190003).to('cuda',dtype=torch.float32) for a,(c,_) in ARMS.items()}
