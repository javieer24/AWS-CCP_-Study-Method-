# 003 — Floci for hands-on labs instead of real AWS

## Context
The study method calls for a practical lab per service/domain. Using real
AWS for every lab risks unexpected cost, requires a real account, and is
slower to reset between attempts. Some services also aren't needed in a
"real" account to practice the CLI/API shape of a lab.

## Decision
Use [Floci](https://github.com/floci-io/floci), a local AWS emulator run
via `docker run` (port 4566), as the default for hands-on labs, with the
AWS CLI pointed at it via `--endpoint-url` and dummy credentials. Real AWS
free tier is used only when a lab's service isn't supported by Floci.

## Consequences
Labs are free, fast to reset, and don't require touching a real AWS
account for most exercises. Floci is intentionally kept as its own
standalone `docker run` dependency, separate from this repo's
`docker-compose.yml` — it's infrastructure the labs *use*, not an app
this repo owns or deploys, so it isn't wired into the compose file
alongside the certification backends/frontends.
