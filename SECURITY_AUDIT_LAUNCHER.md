# Security Audit — Multi-App Local Launcher Setup

Scope: CCP backend/frontend, SAA-C03 backend/frontend, `ARCHITECTURE_LAUNCHER.md`, `portal/index.html`, `scripts/start-all.ps1`, `scripts/stop-all.ps1`, `certs.config.json`, `.gitignore`.
Out of scope (handled separately): rewriting git history for the previously-leaked `.env`.

---

## MEDIUM

### M1. Shared hardcoded JWT fallback secret enables cross-app token replay if either `.env` is ever missing
`certifications/CCP/backend/auth.py:12` and `certifications/SAA-C03/backend/auth.py:12` both contain:
```python
JWT_SECRET = os.getenv("JWT_SECRET", "clave_secreta_insegura_cambiar_en_produccion")
```
Both apps fall back to the **identical** hardcoded string if `JWT_SECRET` is unset (e.g. `.env` missing, `start-all.ps1` run before copying `.env.example` → `.env`, or a typo in the env var name). Currently both `.env` files have distinct random secrets per the user's prior remediation, so today's actual risk is low. But because the two backends share this identical fallback and neither JWT payload includes an issuer/audience claim scoping it to its own app (no `iss`/`aud` in `create_access_token`, `certifications/CCP/backend/auth.py:31-43`), **if both `.env` secrets were ever accidentally set to the same value (or both left unset), a token minted by one backend would be accepted by the other** — e.g. a CCP user token replayed against the SAA-C03 API (both use HS256 + the same claim shape: user id, `is_admin`, `exp`). There is currently no technical separation preventing this beyond "the two random secrets happen to differ."

**Fix:**
1. Remove the insecure hardcoded fallback entirely — fail fast instead: `JWT_SECRET = os.environ["JWT_SECRET"]` (raises `KeyError` on missing env, which is safer than silently running with a known/shared default).
2. Add an app-scoped claim to every token, e.g. `"aud": "ccp"` / `"aud": "saa-c03"`, and validate it in `decode_token` with `jwt.decode(token, JWT_SECRET, algorithms=[ALGORITHM], audience="ccp")`. This makes cross-app replay fail even if the secrets ever do match.

### M2. `.env.example` files exist on disk but are not yet committed to git
`git status` shows both `certifications/CCP/backend/.env.example` and `certifications/SAA-C03/backend/.env.example` as untracked (`??`), not yet added in any commit. `git check-ignore -v` confirms the `.gitignore` negation rules (`!.env.example`, `!*.env.example`) correctly mean these files are **not ignored** — so the fix from earlier in the session is doing its job going forward. But nothing is tracking them yet, so a teammate cloning the repo right now would not get the templates at all (not a secret-exposure issue, just a "the fix isn't finished" gap).

**Fix:** `git add certifications/CCP/backend/.env.example certifications/SAA-C03/backend/.env.example` and commit. Re-run `git status` afterward to confirm both show as tracked, not `??`.

---

## LOW

### L1. SAA-C03 `.env.example` placeholder values are identical to the code's insecure hardcoded fallback
`certifications/SAA-C03/backend/.env.example` contains `JWT_SECRET=clave_secreta_insegura_cambiar_en_produccion` and `ADMIN_PASSWORD=admin123` — these are not real secrets (they're the same literal strings already hardcoded as defaults in `auth.py`/`main.py`), so there's no exposure here. But as an example file it's weaker than CCP's own `.env.example` (`cambia_esto_por_una_clave_aleatoria_larga`), which at least reads as "replace me" rather than looking like a usable default. Low severity because it's genuinely a placeholder, but it's easy to misread as "this already is a strong secret."

**Fix:** Align SAA-C03's `.env.example` wording with CCP's (`cambia_esto_por_...`) so it can't be mistaken for a real value, and so copy-pasting it without editing doesn't silently leave the default insecure secret in place.

### L2. `scripts/.running-pids.json` is not gitignored
`start-all.ps1` writes PIDs/ports/window-titles to `scripts/.running-pids.json`. Contents are not sensitive (no secrets, just local PIDs and ports), but it's local run-state that shouldn't be committed (it would be stale/meaningless on another machine, and could accumulate as repo noise).

**Fix:** Add `scripts/.running-pids.json` to `.gitignore`.

---

## Checked and OK (no action needed)

- **CORS (`main.py` in both backends):** Each backend's `allow_origins` list is explicit and app-scoped — CCP allows only `http://localhost:5173`/`4173`/`FRONTEND_URL` (default 5173), SAA-C03 allows only `5174`/`4174`/`FRONTEND_URL` (default 5174). No wildcards (`*`) anywhere, and `allow_credentials=True` is paired with an explicit origin list (not a wildcard, which browsers would reject anyway for credentialed requests). Running both apps simultaneously does not let CCP's frontend make a credentialed cross-origin call to SAA-C03's backend or vice versa — the browser's CORS preflight would block it, since neither backend lists the other's frontend origin. The only residual overlap is the shared-fallback-secret scenario covered in M1, which is an app-layer (JWT) concern, not a CORS one.
- **Launch script process/port hygiene (`start-all.ps1`/`stop-all.ps1`):** Before spawning, `start-all.ps1` checks `Get-NetTCPConnection` and skips a port already in use rather than erroring or double-binding — no port-conflict risk. It records every spawned PID to `scripts\.running-pids.json`, and `stop-all.ps1` kills precisely by PID first, then falls back to port-based `Get-NetTCPConnection` + kill for any process it missed (e.g. after a reboot or manual-close where the PID file is stale) — this directly addresses "leftover processes after stop-all.ps1." No secrets are passed as command-line arguments to the spawned `uvicorn`/`npm` processes (they read `.env` via `python-dotenv`/Vite's own env loading inside the process), so nothing sensitive would appear in `Get-Process`/Task Manager command-line columns. Each window's title is tagged (`<id>-backend`/`<id>-frontend`) for operator visibility, not a secret leak vector.
- **Portal "is it running" check (`portal/index.html`):** Uses `fetch(..., { mode: 'no-cors', signal: AbortSignal.timeout(1500) })` purely to detect whether the port answers at all. `no-cors` mode returns only an opaque response — the page cannot read status code, headers, or body, only whether the promise settled or rejected. So the only information disclosed is up/down, exactly as intended; there's no token, cookie, or data leakage possible from this probe, and no CSRF concern since it's a simple GET with no credentials mode set (defaults to `same-origin`, and even if it were `include`, `no-cors` still exposes nothing to the page). `certs.config.json` values are escaped via `escapeHtml()` before insertion into the DOM, so a tampered/malicious config file could not inject script (defense-in-depth, low relevance here since the file is local and trusted).
- **`.gitignore` coverage for `.env.example`:** Verified directly with `git check-ignore -v` — both `certifications/CCP/backend/.env.example` and `certifications/SAA-C03/backend/.env.example` match the negation rule `!*.env.example` (not ignored), while the real `certifications/CCP/backend/.env` and `certifications/SAA-C03/backend/.env` match `*.env` (ignored) and are correctly excluded from tracking. The `.gitignore` fix from earlier in the session does cover both certification folders, not just the one it was originally written for. (The only gap is M2 — not yet committed — not an ignore-rule problem.)
- **Email notifications (Gmail SMTP):** `email_service.py` reads `GMAIL_USER`/`GMAIL_APP_PASSWORD` from env only, defaults to empty string (fails safe — no hardcoded real credential), and the code comment in `.env.example` correctly instructs using a Gmail *App Password* rather than the account password.

---

## Summary

- Medium: 2 (M1 shared JWT fallback / no audience claim enables theoretical cross-app token replay; M2 `.env.example` files not yet committed)
- Low: 2 (L1 weak-looking SAA-C03 placeholder wording; L2 `.running-pids.json` not gitignored)
- Most important: **M1** — add an `aud`/`iss` claim scoping tokens to their issuing app, and remove the hardcoded JWT fallback so a misconfigured `.env` fails loudly instead of silently enabling cross-app replay.
