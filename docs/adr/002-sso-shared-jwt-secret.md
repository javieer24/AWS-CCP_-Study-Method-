# 002 — Cross-app SSO via a shared JWT secret

## Context
CCP and SAA-C03 are separate FastAPI apps with separate databases, but the
user wants a single login experience across both from the portal, rather
than authenticating twice.

## Decision
Both backends issue and verify JWTs signed with the same `JWT_SECRET`
(each has its own value in `backend/.env`, not committed; `render.yaml`
generates a value in production). A token minted by one app's `/auth`
endpoints is accepted by the other's protected routes, giving SSO without
a shared identity service or shared user table.

## Consequences
Simple to implement, zero extra infrastructure, good enough for a
single-user study tool. The explicit caveat: this is **not** a safe pattern
for a multi-tenant or multi-user system — a shared secret with two
independent user tables means a user approved in one app's DB can present
a valid-looking token to the other app's routes. Acceptable here only
because this tool has one real user (the repo owner) and is not intended
to scale past that without revisiting this decision first.
