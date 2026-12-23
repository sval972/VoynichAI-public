from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
verify_bindings(load('data/metadata/E539_preregistration_v2.json')['bindings']);check_guard('E539_RAW_IFD_METADATA_QUALIFICATION_V2')
target=Path('data/metadata/E539_output_binding_v2.json');assert not target.exists();dump(target,dict(frozen_utc=datetime.now(timezone.utc).isoformat(),before_independent_audit=True,bindings={s.as_posix():sha(s) for s in Path('results/E539/v2').rglob('*') if s.is_file()}))
correction=Path('literature/raw/E539/installed_source_receipt_correction.json');assert not correction.exists();dump(correction,dict(original_receipt='literature/raw/E539/installed_source_receipt.json',original_receipt_sha256=sha('literature/raw/E539/installed_source_receipt.json'),corrected_field='source_executed_as_module',accurate_value=True,explanation='The registration script imported the already installed Pillow TIFF dependency, which executes its module initialization. The copied source file was not run as a separate script; the original False field was inaccurate and is preserved with this correction.',native_or_source_pixels_accessed=False))
