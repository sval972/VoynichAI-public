# E696 — Floating decision policy fixed before implementation/results

The original qualification protocol is preserved. Before any search code or
qualification outcome, specify numeric tie handling: raw log differences with
absolute value<=1e-10 count as zero in acceptance and floating-incumbent updates.
Consume one uniform acceptance coin on every proposal, including favorable or
no-op moves; this prevents floating sign noise from changing subsequent RNG draws.
Record raw errors/drift; direct/delta agreement tolerance is1e-9. No adaptation
after observed failures. This is an approximate exploration policy, never an
exact optimality/tie certificate. Retained candidates are ranked exactly and
all exact ties among them preserved. No source/model/temperature/budget change.
