---
tags:
  - Deploy
  - Operations
  - Backups
owner: docs
last_reviewed: 2026-05-27
---

# Backups

## Back Up

- node config overrides
- the encrypted [wallet keystore](conf-wallet.md#secret-directory) (by default `wallet/keystore` under `ergo.directory`), plus a separate offline backup of the mnemonic and any mnemonic passphrase
- Docker `.env` files
- Rosen watcher and guard `local.yaml`
- PostgreSQL dumps for guard, watcher, explorer, and custom indexers
- indexer schema/migration state
- reverse-proxy config and TLS renewal config

## Do Not Treat As Enough

- synced blockchain data alone
- container images alone
- public explorer history
- screenshots of config

## Rosen PostgreSQL backups

The upstream [watcher](https://github.com/rosen-bridge/operation/blob/82f0da2d3c4713a9f738704b4a240033fbe6ed5c/watcher/docker-compose.yaml) and [guard](https://github.com/rosen-bridge/operation/blob/82f0da2d3c4713a9f738704b4a240033fbe6ed5c/guard/docker-compose.yaml) run PostgreSQL as `db`. Work from the correct Compose directory. Check `docker compose ps` and confirm the project, database and role before exporting. For a migration, pause writes and keep the original database available until you verify the replacement.

!!! warning "Preserve the database volume"
    `docker volume remove` deletes a volume. [`docker compose down --volumes`](https://docs.docker.com/reference/cli/docker/compose/down/) removes the project's declared, non-external named volumes and attached anonymous volumes. Neither command creates a backup.

With `db` running, use a POSIX shell on the host. This creates a new private directory under your home directory for each attempt. The shell inside `db` reads the database name and user from the container environment.

```shell
(
  set -eu
  umask 077
  dest=$(mktemp -d "$HOME/rosen-db.XXXXXXXX") || exit 1
  docker compose exec -T db sh -ec \
    'exec pg_dump -Fc -U "${POSTGRES_USER:?}" -d "${POSTGRES_DB:?}"' \
    > "$dest/database.partial" || exit 1
  docker compose exec -T db pg_restore --exit-on-error --file=/dev/null \
    < "$dest/database.partial" || exit 1
  mv "$dest/database.partial" "$dest/database.dump" || exit 1
  printf 'Archive: %s\n' "$dest/database.dump"
)
```

If a step fails, stop. Treat any `.partial` file as unverified. Keep the last verified backup. [`pg_dump -Fc`](https://www.postgresql.org/docs/17/app-pgdump.html) exports one database. Back up roles, configuration, credentials and any other persistent service state separately. Store an encrypted copy off the host.

[`pg_restore --file=/dev/null`](https://www.postgresql.org/docs/17/app-pgrestore.html) reads the archive data and discards the generated SQL without connecting to a database. A catalog listing (`--list`) can succeed even when table data is missing.

**Test the restore before switching over.** Use a trusted archive on an isolated PostgreSQL instance with a new, empty database and the required roles. Restore with `pg_restore --exit-on-error -d` followed by the test database name and archive path. Check tables, row counts and recent records, then verify that the application can read them.

## Restore Drill

Use an isolated, non-production host. Keep network access to live peers and signing or reporting services disabled. Never run a second active guard or watcher with the same keys.

1. Restore the necessary configuration using test credentials where possible.
2. Restore DB dump or volume.
3. If safe to do so, start the service on private ports with external actions disabled.
4. Check API health.
5. Confirm node/index/watcher heights.
6. Confirm wallet address matches expected operator address.

