"""Owned runtime files only; never open a PDF or invoke the stopped worker."""
from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1086_io as io
from tools.E1074_partial_preservation import check
from tools.OP012_io import no_partial_backfill
io.write(io.BASE+'/diagnosis/bundled_runtime.json',dict(utc=io.now(),interpreter=sys.executable,old_partials_preserved=check(),other_partial_absences_preserved=no_partial_backfill(),selected_runtime=io.runtime(),document_API_calls=0))
print('E1086 owned runtime-only diagnostic completed; no document or stopped-worker invocation.')
