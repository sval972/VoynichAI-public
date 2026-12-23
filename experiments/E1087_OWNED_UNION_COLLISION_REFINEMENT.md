_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E1087 owned union-output collision

Owned v2 finished both context control runs and union hash verification, then
its exclusive writer refused the original v1 runtime_union path. The original
union, v1/v2 code, owned results and failed v2 guard/log remain unchanged. Fresh
v3 uses fresh qualification and union metadata paths; it reruns both actual
context controls, union verification and whole current code syntax. Freeze now
requires completed v3. No gate/capsule/reader prediction changed, no source or
