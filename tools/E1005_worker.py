"""E1005 full-ledger scientific entry point; initial template retained in prebuild."""
from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E1005_tree_worker import main
if __name__=='__main__':main()
