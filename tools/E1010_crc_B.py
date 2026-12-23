def crc32(raw):
 state=4294967295
 for b in raw:
  state^=b
  for _ in range(8):state=(state>>1)^(3988292384 if state&1 else 0)
 return state^4294967295
