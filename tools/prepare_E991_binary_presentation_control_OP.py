from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E991_io as io
folder=io.BASE+'/qualification/presentation';old=folder+'/tool_return.json';r=io.read(old);i=io.read(folder+'/intent.json');raw=io.local(i['path']).read_bytes()
assert r['exit_code']==0 and r['output'].encode('ascii')!=raw and r['output'].replace('\r\n','\n').encode('ascii')==raw
prior=io.sha(old);archive=folder+'/tool_return_text_mode_v1.json';io.local(old).rename(io.local(archive));assert io.sha(archive)==prior
io.write(folder+'/binary_mode_control_note.json',dict(utc=io.now(),original_owned_text_mode_return=archive,original_return_SHA256=prior,original_text_mode_byte_equality=False,observed_CRLF_translation=True,next_owned_control='same owned fixture, stdout.buffer.write exact bytes, separately retained original exec return',source_or_E981_display=False,no_normalized_output_used_as_original=True))
print('E991 owned text-mode display mismatch preserved; separate binary-output control prepared before source freeze.')
