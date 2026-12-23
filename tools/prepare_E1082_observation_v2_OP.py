from pathlib import Path
R=Path(__file__).resolve().parents[1]
t=(R/'tools/qualify_E1082_observation_OP.py').read_text().replace("root=io.BASE+'/qualification/observation'","root=io.BASE+'/qualification/observation/v2'").replace("'data/metadata/E1082_observation_qualification.json'","'data/metadata/E1082_observation_qualification_v2.json'")
needle="    role=original['role'];target=dict(original,original_image_bytes=len(image)"
replacement="    buf=bytesio.BytesIO();Image.new('RGB',tuple(original['dimensions']),(20,100,180)).save(buf,format='JPEG');image=buf.getvalue();h=hashlib.sha256(image).hexdigest()\n    with Image.open(bytesio.BytesIO(image))as fixture:check(list(fixture.size)==original['dimensions'])\n    role=original['role'];target=dict(original,original_image_bytes=len(image)"
assert needle in t;t=t.replace(needle,replacement)
with(R/'tools/qualify_E1082_observation_v2_OP.py').open('x',encoding='utf8',newline='\n')as f:f.write(t)
with(R/'experiments/E1082_OWNED_COMBINED_GEOMETRY_EDITION.md').open('x',encoding='utf8',newline='\n')as f:f.write('''# E1082 — Fresh full-size owned combined-flow fixture edition

The first owned observation/combined receipt qualification passed its declared
software schema/link checks using a tiny JPEG with role metadata. It does not
certify a physical image or that fixture's dimensions against source metadata.
Preserve that edition. Before actual source use, repeat in a fresh nested v2
with separate generated JPEGs at each role's declared geometry, independently
reread by Pillow. Observation and consumer code, rules, source and budgets stay
unchanged. This adds an honest complete-sized positive path; no source pixels
or capture is accessed and no old result is regraded.
''')
print('E1082 fresh owned combined-flow geometry edition prepared; no source calls or pixels.')
