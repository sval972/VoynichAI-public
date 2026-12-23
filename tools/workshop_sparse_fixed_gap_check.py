"""Optimistic diagnostic on the same synthetic books. No use in the registered gate."""
from unittest.mock import patch
from tools import workshop_sparse_controls as frozen

original = frozen.fits
def known_offsets(rows,budget,period=40,universe=frozen.ALL):
    if period!=40:
        return original(rows,budget,period,universe)
    for phase in range(period):
        blocks = {}
        for n,mask in rows:
            blocks.setdefault((phase+n-rows[0][0])//period,[]).append(mask or universe)
        if all(any(sum((mask & (1<<t))==0 for mask in block)<=budget for t in range(20))
               for block in blocks.values()):
            return True
    return False

if __name__=="__main__":
    with patch.object(frozen,"fits",known_offsets), patch.object(frozen,"DEST",frozen.DEST.with_name("workshop_sparse_exact_gaps")):
        frozen.main()
