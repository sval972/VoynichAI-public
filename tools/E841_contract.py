"""New fixed schedule; unchanged qualified pixel and observation contracts reused."""
from tools.E839_contract_v3 import pixels,aggregate,observation
from tools.E841_identity import identity
PAGES=[25,26,27,28,29,30];DPI=144
def schedule(pages,dpi):
 if type(pages) is not list or pages!=PAGES or any(type(i) is not int for i in pages) or type(dpi) is not int or dpi!=144:raise ValueError('six fixed section9 pages at144dpi')
 return True
