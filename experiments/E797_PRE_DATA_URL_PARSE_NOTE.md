# E797 pre-data URL parse interpretation

Use Python's standard urlsplit only as an operational parser, not full RFC/DNS/
access validation. Preserve the original URL unchanged, flag literal ASCII space
separately, and test controls/backslashes on the original string before parsing
(urlsplit can discard some controls). Parse scheme/hostname/path/port/userinfo
without following anything. A permissive parse does not grant request readiness;
P3 is metadata lead only. Invalid bracket/port parse errors stay NOT_READY.
Non-HTTPS and off-root flags remain separate from P3 and never trigger a fetch.
Escaped lone-surrogate strings remain in raw JSON and ASCII output, no replacement.
