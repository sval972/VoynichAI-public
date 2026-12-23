from pathlib import Path
h=Path('data/raw/E192_seedling_archive/udhr_unicode_pre2016.tar').read_bytes()[:512]
print(dict(name_hex=h[:100].split(b'\0',1)[0].hex(),prefix_hex=h[345:500].split(b'\0',1)[0].hex(),kind_hex=h[156:157].hex(),size_field_hex=h[124:136].hex(),magic_hex=h[257:265].hex()))
