# E1003 — Preserve an oversized returned header representation

22 October 2026 UTC. Prospective correction before freeze or any source request.
The registered1MiB header limit is an admission limit. It does not authorize
discarding bytes that the bounded HTTPclient has already returned. On an
oversized header representation, preserve its complete client bytes and pairs,
record HEADER_REPRESENTATION_OVER_CAP, do not read an entity, and leave source
analysis unassessed. No prefix is selected, no cap is raised and no retry follows.
The original pre-source transport code and PASSqualification remain retained;
v2adds an explicit overheader preservation fixture. No actual input was used.
