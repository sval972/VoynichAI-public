"""Preserve installed source relevant to the observed wrapped-read limitation."""
from pathlib import Path
from datetime import datetime,timezone
import inspect,http.client,hashlib,platform,sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import dump
source=Path(inspect.getsourcefile(http.client.HTTPResponse))
functions={name:inspect.getsource(getattr(http.client.HTTPResponse,name)) for name in ('_read_chunked','_safe_read','_read1_chunked','read1')}
dest=Path('results/LR095/v1/runtime_reader_note.json');assert not dest.exists()
dump(dest,dict(utc=datetime.now(timezone.utc).isoformat(),python=platform.python_version(),
    installed_source_path=str(source),installed_source_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),
    selected_function_source=functions,
    source_observation='_read_chunked rethrows its accumulated value as outer partial while retaining inner IncompleteRead as cause',
    inference='An inner cause may hold additional entity bytes not represented by outer partial',
    actual_LR095_nested_cause_retained=False,actual_additional_lost_byte_count='UNKNOWN',
    no_new_request=True,no_image_decode_or_view=True))
