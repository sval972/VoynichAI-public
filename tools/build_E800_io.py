from pathlib import Path
R=Path(__file__).resolve().parents[1]
source=(R/'tools/E799_io.py').read_text(encoding='utf8').replace('E799','E800');source=source.replace("RENDERER=str(Path(PDFINFO).with_name('pdftoppm.exe'))\n",'')
with (R/'tools/E800_io.py').open('x',encoding='utf8') as f:f.write(source)
print('E800 exclusive-path/PID/raw-stdio helper derived from unchanged E799 helper; separately qualified before source')
