# Architecture Decision Records (ADR)

Short, dated records of decisions already made in this project, so the reasoning
behind them isn't lost. Each ADR is a new file `NNN-short-title.md` (sequential
number, kebab-case title), written once and rarely edited afterwards — if a
decision changes, a new ADR supersedes the old one rather than rewriting it.

Format (kept under ~200 words each):

- **Context** — what prior art / constraint led here.
- **Decision** — what was decided.
- **Consequences** — trade-offs, including caveats that should not be forgotten.

This folder is purely documentation. It does not change how the repo runs;
it is additive, like the other optional tooling in `docker-compose.yml`,
`Makefile`, and `.github/workflows/`.
