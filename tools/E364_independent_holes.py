"""Direct original-border exclusion, no padding or production topology import."""
from tools.E357_independent_run_components import row_run_components
def direct_holes(mask,width,height,foreground_connectivity):
    bg=bytes(v==0 for v in mask)
    found=row_run_components(bg,width,height,12-foreground_connectivity)
    return [c for c in found if not any(p%width in (0,width-1) or p//width in (0,height-1) for p in c['pixels'])]
