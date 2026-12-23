"""Same sealed historical practice views, fixed zero/count objectives."""
from tools.E191_pixel_FIT_helpers import historical_rows,background_rows,key_array,tensor_inputs as old_tensor
from src.imaging.context_pixel_reader import ContextPixelReader
ARMS={'paired_zero':'zero','mispaired_zero':'zero','paired_length':'length','mispaired_length':'length'}
WEIGHTS={'zero':0.,'length':.25}
def tensor_inputs(kind,view,device='cuda'):return old_tensor('pixel',view,device)
def models():return {a:ContextPixelReader('wide',191003).cuda() for a in ARMS}
