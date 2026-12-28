# Launcher Architecture — Decision Doc

## a) Architecture: confirmed, with one addition

The proposed design is correct. Keep per-app auth as-is (no SSO/merge). Confirmed:
- Static portal landing page, no backend of its own.
- One launch/stop script pair for all dev servers.
- A single registry file drives both the portal and the scripts.

**Addition:** the registry must be JSON (not YAML) — zero extra dependency for both PowerShell (`ConvertFrom-Json`, built-in) and the browser (`fetch` + `JSON.parse`, no library). YAML would need a parser in both places for no benefit.

**Registry location:** `c:\Users\javie\Escritorio\AWS-CCP_-Study-Method-\certs.config.json`, at repo root — both the portal and the scripts live at root-adjacent locations and read it with a relative path.

Schema:
```json
{
  "certifications": [
    {
      "id": "ccp",
      "name": "Cloud Practitioner (CCP)",
      "status": "active",
      "backendPort": 8000,
      "frontendPort": 5173,
      "folder": "certifications/CCP",
      "standaloneHtml": "certifications/CCP/aws-ccp-study.html"
    },
    {
      "id": "saa-c03",
      "name": "Solutions Architect Associate (SAA-C03)",
      "status": "active",
      "backendPort": 8001,
      "frontendPort": 5174,
      "folder": "certifications/SAA-C03",
      "standaloneHtml": "certifications/SAA-C03/aws-saa-study.html"
    },
    { "id": "developer", "name": "Developer Associate", "status": "pending" },
    { "id": "cloudops", "name": "CloudOps Associate", "status": "pending" },
    { "id": "devops-pro", "name": "DevOps Professional", "status": "pending" },
    { "id": "security-specialty", "name": "Security Specialty", "status": "pending" },
    { "id": "sap-c03", "name": "Solutions Architect Professional", "status": "pending" }
  ]
}
```
Adding a cert later = append one object, flip `status` to `active` when ready. No other file changes.

## b) File layout

```
AWS-CCP_-Study-Method-/
├── certs.config.json           # single source of truth
├── portal/
│   └── index.html              # static landing page, fetches ../certs.config.json
├── scripts/
│   ├── start-all.ps1           # reads certs.config.json, launches active entries
│   └── stop-all.ps1            # kills by port (Get-NetTCPConnection → Stop-Process)
```
`start-all.ps1` starts each active cert's backend/frontend as a background job via `Start-Process powershell -ArgumentList ... -WindowStyle Normal` (visible windows, not hidden jobs — easier to debug/stop manually too). Tag each window title with the cert id + process type for `stop-all.ps1` to find them, and also fall back to port-based kill for robustness.

## c) Portal "is it running" check

No iframes (blocked by CSP/X-Frame-Options on dev servers, and a broken iframe is worse UX than a card). Each card does a client-side `fetch(`http://localhost:${port}`, { signal: AbortSignal.timeout(1500) })` on page load/refresh button. On success → card is clickable, opens `http://localhost:port` in a new tab. On failure/timeout → card shows "Not running" badge + a tooltip/expand with the exact `start-all.ps1` command (or "run `scripts/start-all.ps1`"). Vite dev servers must have CORS enabled by default for this to not throw — verify; if blocked, fall back to `mode: "no-cors"` and treat any settled promise (even opaque) as "running" since we only need reachability, not response content.

## d) Risks to flag

1. **PowerShell execution policy** will likely block `.ps1` by default (`Restricted`/`RemoteSigned`). Document the workaround in a README snippet: run via `powershell -ExecutionPolicy Bypass -File .\scripts\start-all.ps1`, or have the user set `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` once. Do not silently require policy changes — surface the error clearly.
2. **Port conflicts**: if a previous run didn't clean up, `start-all.ps1` should check port-in-use before spawning and skip/warn rather than erroring. `stop-all.ps1` should be idempotent (no error if nothing's running).
3. **Mixed-content/CORS** on the fetch-based health check — test against actual Vite config, not assumed.
4. Keep `.env`/DB files per-cert as-is; the launcher must never merge or move them.
