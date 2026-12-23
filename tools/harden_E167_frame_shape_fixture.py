from pathlib import Path
p=Path('src/imaging/mask_support.py');s=p.read_text(encoding='utf-8-sig').replace("    # Check frame before allocating; individual boxes are checked below.", "    if len(frame_shape)!=2:\n        raise ValueError('two frame dimensions required')\n    # Check frame before allocating; individual boxes are checked below.");p.write_text(s,encoding='utf-8')
p=Path('tests/test_mask_support.py');s=p.read_text(encoding='utf-8-sig').replace("for shape in ((0,1),(20001,1)","for shape in ((1,),(1,1,1),(0,1),(20001,1)");p.write_text(s,encoding='utf-8')
