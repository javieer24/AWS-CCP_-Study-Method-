# Makefile — OPTIONAL convenience wrapper around existing tooling.
#
# scripts/start-all.ps1 / stop-all.ps1 remain the primary, supported way to run
# this repo. These targets just call them (or add new opt-in paths); they do not
# replace or modify them.
#
# `make` is NOT installed by default on Windows. Options to get it:
#   - Git Bash / WSL: usually has `make` already, or `apt install make` on WSL.
#   - choco install make   (Chocolatey)
#   - winget install GnuWin32.Make
# If you don't want to install it, just run the underlying commands directly —
# each target below is a one-liner, shown in its recipe.

.PHONY: start stop validate compose-up compose-down

start:
	powershell -ExecutionPolicy Bypass -File scripts/start-all.ps1

stop:
	powershell -ExecutionPolicy Bypass -File scripts/stop-all.ps1

# Read-only validation: Python syntax check on both backends + frontend builds.
# Build output (dist/) is removed afterwards so nothing new gets committed.
validate:
	python -m py_compile certifications/CCP/backend/*.py
	python -m py_compile certifications/SAA-C03/backend/*.py
	cd certifications/CCP/frontend && npm run build
	cd certifications/SAA-C03/frontend && npm run build
	rm -rf certifications/CCP/frontend/dist certifications/SAA-C03/frontend/dist

# Opt-in containerized startup (see docker-compose.yml). Alternative to `make start`.
compose-up:
	docker compose up --build

compose-down:
	docker compose down
