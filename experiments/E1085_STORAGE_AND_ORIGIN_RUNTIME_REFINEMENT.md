# E1085 pre-source implementation clarification

Before freeze or actual reference resolution/GET: the preflight-pinned IO helper
retains a legacy unused raw-directory selector. E1085_stage.storage adds the
actual registered external_documentation/E1085 directory to every lifecycle
storage check. The pinned IO helper and its completed real-context preflights
remain byte-identical. The combined 128 MiB cap and 32 MiB reserve are unchanged.

The ordinary origin algorithm additionally binds urllib.parse, re, json and copy
module files alongside the unchanged selected network runtime. The decoder stage
retains the full prior selected PDF footprint. This separate origin capsule does
not introduce PDF-launcher checks into the network context. No source operation
has occurred; no protocol outcome, cap or source path is changed.
