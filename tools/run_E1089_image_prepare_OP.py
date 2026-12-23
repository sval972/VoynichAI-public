from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from tools.E1089_lifecycle import prepare_images
prepare_images()
