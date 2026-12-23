from pathlib import Path
R=Path(__file__).resolve().parents[1]
s=(R/'tools/E799_io.py').read_text(encoding='utf8').replace('E799','E801');s=s.replace("BASE='results/E801/v1/admission';RAW='data/raw/external_methods/E801'","BASE='results/E801/v1';SOURCE='data/raw/external_methods/E800/00_entity.bin'")
with (R/'tools/E801_io.py').open('x',encoding='utf8') as f:f.write(s)
print('E801 owned-process/file helper prepared from retained E799 implementation; new controls follow')
