"""E198 same historical FIT views/labels, new matched horizontal context."""
from tools.E191_pixel_FIT_helpers import historical_rows,background_rows,key_array,tensor_inputs as old_tensor
from src.imaging.context_pixel_reader import ContextPixelReader
ARMS={'paired_near':'near','mispaired_near':'near','paired_wide':'wide','mispaired_wide':'wide'}
def tensor_inputs(context,view,device='cuda'):return old_tensor('pixel',view,device)
def models():return {a:ContextPixelReader(context,191003).cuda() for a,context in ARMS.items()}
