# E794 resource interpretation before source

The 12MiB disk and 256MiB RAM limits also apply to derived indices. An adversarial
long ancestor key repeated in thousands of JSON pointers could expand a small
entity enormously. Keep traversal paths as shared segment sequences until a
page/node record is indexed; stop derived index construction if compact ASCII
JSON serialization of its records exceeds 512KiB. Treat this as operational
P2 NOT_READY, not an invalid provider format. The original entity remains intact.
Do not queue more than100000 values at once. Any schema/resource rejection emits
the same conservative NOT_READY result without claiming a complete partial index.
This extra resource stop is frozen before requests and does not enlarge scope.
Root depth is zero; visited values include containers and scalar values, not keys.
Exact typed pageptr duplicates distinguish integer0, string0 and string00.
