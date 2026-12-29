---
tags:
  - Deploy
  - Operations
  - Upgrades
  - Rollback
owner: docs
last_reviewed: 2026-12-28
source_repos:
  - repo: ergoplatform/ergo
    branch: master
    paths:
      - src/main/resources/application.conf
  - repo: rosen-bridge/operation
    branch: dev
    paths:
      - docs/guard/migrate-database.md
source_of_truth:
  - https://github.com/ergoplatform/ergo/tree/master/src/main/resources/application.conf
  - https://github.com/rosen-bridge/operation/tree/dev/docs/guard/migrate-database.md
---

# Upgrades and Rollback

## Before Upgrade

- Read release notes and config changes.
- Back up config, wallet data, and service `.env` files.
- Stop services cleanly before replacing binaries, jars, or Docker images.
- Record current node height, indexed height, app version, and DB image tags.
- For Docker services, pull images before maintenance window where possible.
- When comparing `application.conf` defaults with local overrides, check for renamed network flags such as `allowLocal` in current upstream configs; older notes may still refer to `localOnly`.

## Node Upgrade

1. Stop node cleanly.
2. Back up config and wallet.
3. Replace jar/image/package.
4. Compare `application.conf` defaults with local overrides.
5. Start node and watch `/info`, peer sync, logs, and JVM memory.
6. If `extraIndex = true`, track `/blockchain/indexedHeight`.

## Rollback

- Prefer config rollback first when failure is config-only.
- For binary rollback, stop node cleanly and restore previous binary/image.
- Do not delete data directories unless corruption is confirmed and backups exist.
- If database schema changed, follow service-specific migration/restore instructions rather than downgrading blindly.

## Rosen Guard Database Migration Pattern

The [upstream migration](https://github.com/rosen-bridge/operation/blob/82f0da2d3c4713a9f738704b4a240033fbe6ed5c/docs/guard/migrate-database.md) addresses a specific retired PostgreSQL image. Routine guard upgrades do not require deleting the database.

1. Record the current image, PostgreSQL major version, Compose project, volume names and database role. Schedule downtime and stop writes. With the standard stack, `docker compose stop service` stops the guard while `db` remains available.
2. [Export and verify the database](backups.md#rosen-postgresql-backups). Preserve the original volume and the guard's other persistent state.
3. Restore into a fresh database compatible with the target image. Check for errors and compare the schema, migration records and recent data with the original.
4. Confirm the target database and credentials before starting the guard. Check service health and retain the original backup for rollback. Keep only one active instance of the signing service.

<a id="reference-client-608"></a>

## Reference Client 6.0.9

The [v6.0.9 LevelDB release](https://github.com/ergoplatform/ergo/releases/tag/v6.0.9) includes extra-index recovery fixes. After upgrading, monitor [indexed height](indexed-node.md). Indexed reads may return `503` during recovery. Check `Retry-After` and the logs before deciding to rebuild the index.

At [height 1,948,240](https://github.com/ergoplatform/ergo/blob/v6.0.9/ergo-core/src/main/scala/org/ergoplatform/settings/ValidationRules.scala#L271-L276), the reference client begins rejecting transactions that create outputs it cannot read back from the UTXO set. Check [output validation](validation.md#stateful-checks) when testing a transaction builder against this release.

Before starting a Digest node, check that `ergo.node.utxo.utxoBootstrap` is `false`. Version 6.0.9 rejects UTXO snapshot bootstrap in Digest mode. Keep your original data directory available until the replacement has synced.

The [v6.1.9 prerelease](https://github.com/ergoplatform/ergo/releases/tag/v6.1.9) uses RocksDB. Start it with a separate data directory. Never open a LevelDB data directory with the RocksDB build or vice versa.
