# E1057 — Prospective overflow-probe clarification

Before qualification, freeze or source request: the complete entity cap remains
131072 bytes. To distinguish an exact-cap complete entity from a longer entity,
the transport may read and retain one extra probe byte. Maximum explicitly observed
and retained bytes are131073; any over-cap result stays censored, unparsed and
unassessed. This is no prefix projection, cap increase for XML admission or retry.
The original protocol and registration remain unchanged. A response URL different
from the requested URL also refuses body reads; no redirect route is followed.
