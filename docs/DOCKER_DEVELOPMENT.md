# Docker development workspace

**Use `C:\Users\anees\Roster` in VS Code and Codex.** The Desktop repository
is a separate copy. Docker mounts the main workspace's `frontend` and
`backend` folders into `/app` in their respective containers.

## Check the active project

Run these read-only commands in PowerShell before changing containers.

```powershell
Set-Location -LiteralPath 'C:\Users\anees\Roster'
git status --short --branch
docker compose ls
docker inspect --format '{{.Name}} {{range .Mounts}}{{println .Source .Destination}}{{end}}' roster-backend-1 roster-frontend-1
```

Source polling and backend reload can activate edits or a branch switch
immediately. A separate local Git branch leaves the current app unchanged
until someone switches the mounted checkout. Preserve any uncommitted work
before switching.

## Keep the database target explicit

The shared Atlas setup uses both `docker-compose.yml` and
`docker-compose.atlas.yml`. The latter requires `ATLAS_MONGO_URL` from the
main workspace's private `backend/.env` and disables development reset and
seed routes. For an intentional Atlas start, follow `docs/ATLAS_DATABASE.md`
in the main workspace. Do not start a second backend against shared data
to test a branch. Startup can create indexes and run account cleanup.

The base Compose file alone selects the local MongoDB service. Local and
Atlas data are independent. Changing the connection does not move or sync
records. Keep the existing `roster_mongo-data` volume, `mongo-backup` and
private environment files intact. Never use `docker compose down -v` as a
code refresh.

## Verify changes

The main workspace's `check-local.ps1` runs the backend tests with isolated
settings and checks frontend styles, leave display, tests and build. It
tests the mounted checkout. Use a disposable container with a separate
source copy and no network to verify an inactive branch.

Restarting a container reuses its image. Rebuild the relevant image when
dependencies change, including the `olefile` package needed for encrypted
Excel detection. Recreating a service requires its original Compose files
and environment settings.
