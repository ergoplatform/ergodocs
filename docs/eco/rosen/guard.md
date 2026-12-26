---
tags:
  - Rosen Bridge
  - Guard
  - Deploy
  - Operations
owner: docs
last_reviewed: 2026-12-26
source_repos:
  - repo: rosen-bridge/operation
    branch: dev
    paths:
      - docs/guard/setup.md
      - guard/docker-compose.yaml
      - docs/guard/env-references.md
      - docs/guard/migrate-database.md
  - repo: rosen-bridge/utils
    branch: dev
    paths:
      - packages/cli
source_of_truth:
  - https://github.com/rosen-bridge/operation/blob/dev/guard/docker-compose.yaml
  - https://github.com/rosen-bridge/guard-service/releases/tag/13.0.0
  - https://github.com/rosen-bridge/operation/tree/dev/docs/guard/setup.md
  - https://github.com/rosen-bridge/operation/tree/dev/docs/guard/env-references.md
  - https://github.com/rosen-bridge/operation/tree/dev/docs/guard/migrate-database.md
  - https://github.com/rosen-bridge/utils/tree/dev/packages/cli
  - https://github.com/rosen-bridge/guard-service/releases/tag/12.0.0
  - https://github.com/rosen-bridge/guard-service/releases/tag/11.0.2
---

# Rosen Guard Operations

Guards verify watcher-triggered events and coordinate bridge signing. Guard operation is higher risk than watcher operation because guards participate in signing flows and hold more sensitive operational material.

[Guard service 12.0.0](https://github.com/rosen-bridge/guard-service/releases/tag/12.0.0) integrates Handshake, adds commitment initial synchronization and block-cleanup controls, and hardens event synchronization and cross-network response checks. [11.0.2](https://github.com/rosen-bridge/guard-service/releases/tag/11.0.2) fixes nonce reuse in the Ergo multisig package and removes `maxPriorityFeePerGas` verification from EVM transaction-fee validation. These releases establish component support; they do not by themselves prove that a Handshake route is enabled in the public bridge application.

## Upgrading to guard service 13

[Version 13](https://github.com/rosen-bridge/guard-service/releases/tag/13.0.0) moves cold-storage limits into guard configuration. The [Compose file](https://github.com/rosen-bridge/operation/blob/dev/guard/docker-compose.yaml) mounts `config/local.yaml` and no longer mounts `config/thresholds.json`. Check custom Compose overrides before restarting.

Compare the old settings with the [versioned defaults](https://github.com/rosen-bridge/guard-service/blob/13.0.2/services/guard-service/config/default.yaml#L286-L305). Recalculate the limits before migrating. The [low and high thresholds](https://github.com/rosen-bridge/guard-service/blob/13.0.2/services/guard-service/src/coldStorage/utils.ts#L34-L51) are multiples of the token’s minimum bridge fee for the chain.

A balance above the high threshold is [eligible for a transfer](https://github.com/rosen-bridge/guard-service/blob/13.0.2/services/guard-service/src/coldStorage/coldStorage.ts#L78-L190). The guard calculates the excess above the low threshold, subject to chain minimums and other limits. It skips chains without a `coldStorage.maxNativeTransfer` entry. Set that value in the native asset’s smallest unit. Check `activeNonceLengthLimit` for Ethereum and Binance.

## Docker Setup Shape

For a fresh [guard installation](https://github.com/rosen-bridge/operation/blob/82f0da2d3c4713a9f738704b4a240033fbe6ed5c/docs/guard/setup.md), create a private environment file. Keep existing credentials and volumes when upgrading.

```shell
git clone https://github.com/rosen-bridge/operation.git &&
  cd operation/guard &&
  (
    umask 077
    printf '%s\n' '/guard/.env.alloy' '/guard/.env.monitoring' >> ../.git/info/exclude &&
      cp env.template .env &&
      cp env.logger.template .env.alloy &&
      cp env.monitoring.template .env.monitoring
  )
```

The [Compose override](https://github.com/rosen-bridge/operation/blob/82f0da2d3c4713a9f738704b4a240033fbe6ed5c/guard/docker-compose.override.yaml) references `.env.alloy` and `.env.monitoring`. Some Compose versions read them even with the profiles off. These copies stay private and the local Git exclusions keep them out of new commits. Leave `COMPOSE_PROFILES` empty for the basic setup.

Fill in [the environment settings](#required-environment) and create `config/local.yaml` with the settings for your guard. The [guard image](https://github.com/rosen-bridge/guard-service/blob/13.0.2/services/guard-service/Dockerfile) runs as UID 8080. Allow that user to read the configuration and write to both `logs/guard-logs` and `logs/tss-api-logs`. Keep other users out of the credentials and logs.

After configuring any optional profiles, run these commands from `operation/guard` to create the containers. Complete the Rosen key generation ceremony before starting the guard.

```shell
docker compose config -q &&
  docker compose pull &&
  docker compose create
```

For optional monitoring, follow the [profile settings and access checks](watcher.md#monitoring-agents) from the guard directory with two guard-specific changes.

- The [guard override](https://github.com/rosen-bridge/operation/blob/82f0da2d3c4713a9f738704b4a240033fbe6ed5c/guard/docker-compose.override.yaml#L3-L17) loads `.env.alloy` for Loki credentials. The [setup guide](https://github.com/rosen-bridge/operation/blob/82f0da2d3c4713a9f738704b4a240033fbe6ed5c/docs/guard/setup.md#monitoring-agents-configuration) calls it `.env.logger`. Use the filename in your actual override. Set a remote `LOKI_URL` in the project `.env`.
- With the [guard service mount](https://github.com/rosen-bridge/operation/blob/82f0da2d3c4713a9f738704b4a240033fbe6ed5c/guard/docker-compose.yaml#L25-L32), the file logger's `./logs/current.log` is `logs/guard-logs/current.log` on the host. Alloy mounts the parent `logs` directory. Check the [Alloy input](https://github.com/rosen-bridge/operation/blob/82f0da2d3c4713a9f738704b4a240033fbe6ed5c/guard/alloy/config.alloy#L6-L11) and set `__path__` to `/var/log/guard_logs/guard-logs/current.log` for this layout. Verify that the symlink target is readable inside Alloy.

## Required Environment

Replace the placeholders in `.env`. Both `db` and `service` receive this file in the [supplied stack](https://github.com/rosen-bridge/operation/blob/82f0da2d3c4713a9f738704b4a240033fbe6ed5c/guard/docker-compose.yaml). Protect Docker access and avoid sharing expanded Compose output.

```dotenv
POSTGRES_PASSWORD=REPLACE_WITH_RANDOM_ALPHANUMERIC_PASSWORD
POSTGRES_USER=REPLACE_WITH_DATABASE_USER
POSTGRES_DB=REPLACE_WITH_DATABASE_NAME
POSTGRES_PORT=5432
```

The [environment mappings](https://github.com/rosen-bridge/guard-service/blob/13.0.2/services/guard-service/docker/custom-environment-variables.yaml#L1-L34) let you supply settings outside `config/local.yaml`. For example, `API_KEY_HASH`, `MNEMONIC` and `TSS_SECRET` are alternatives to `api.apiKeyHash`, `guard.mnemonic` and `tss.secret` respectively. The [guard setup guide](https://github.com/rosen-bridge/operation/blob/82f0da2d3c4713a9f738704b4a240033fbe6ed5c/docs/guard/setup.md#edit-config-file) covers the required settings. Protect both files.

Available overrides include:

- `API_KEY_HASH`
- `MNEMONIC`
- `TSS_SECRET`
- `KOIOS_AUTH_TOKEN`
- `BLOCKFROST_PROJECT_ID`
- `ETHEREUM_RPC_AUTH_TOKEN`
- `BINANCE_RPC_AUTH_TOKEN`
- `DOGE_RPC_USERNAME`, `DOGE_RPC_PASSWORD`, `DOGE_RPC_API_KEY`
- `BITCOIN_RUNES_RPC_USERNAME`, `BITCOIN_RUNES_RPC_PASSWORD`, `BITCOIN_RUNES_RPC_API_KEY`, `BITCOIN_RUNES_UNISAT_API_KEY`
- `DISCORD_WEBHOOK_URL`
- `HANDSHAKE_RPC_USERNAME`, `HANDSHAKE_RPC_PASSWORD`, `HANDSHAKE_RPC_API_KEY`
- `GUARD_PORT`

Do not add spaces after `=` in `.env`.

## Guard API Safety

Keep these disabled except during explicit manual signing flows:

```yaml
api:
  isManualTxRequestActive: false
  isArbitraryOrderRequestActive: false
```

When manual transaction or arbitrary order requests are needed:

1. Enable the relevant flag.
2. Restart guard.
3. Submit request through guard app.
4. Disable the flag.
5. Restart guard again.

Leaving either flag enabled increases risk from unauthorized access.

## API Key Hash

[Rosen CLI 2.2.0](https://github.com/rosen-bridge/utils/blob/dev/packages/cli/CHANGELOG.md) declares Node.js `^24.24.0` and npm `^11.21.3`. The hash command takes the key as a positional argument, which can appear in shell history, logs or process listings. Use a trusted private machine. The following shows the syntax with a placeholder.

```shell
npx @rosen-bridge/cli@2.2.0 blake2b-hash YOUR_API_KEY
```

Put the complete salted value after `HASH: ` in `.env`. Use single quotes, as in `API_KEY_HASH='$SALT$DIGEST'`, so Compose preserves both dollar signs. Replace the entire example value with your own guard hash.

## Public Event Status

To publish guard event and transaction status changes to the Rosen application, add:

```yaml
publicStatus:
  baseUrl: https://app.rosen.tech
```

This sends each status change to the configured Rosen application for display on its event details page.

## Firo

This snippet shows only the [ElectrumX connection](https://github.com/rosen-bridge/guard-service/blob/13.0.2/services/guard-service/src/configs/guardsFiroConfigs.ts#L8-L26). Merge it into your existing `firo` mapping and replace the host with your server’s hostname.

```yaml
firo:
  chainNetwork: electrumx
  electrumx:
    host: YOUR_ELECTRUMX_HOST
    port: 50002
    useTls: true
    reconnectDelay: 5
```

`reconnectDelay` is optional. Under `firo`, also set [`bankPublicKey`, `tssChainCode` and `derivationPath`](https://github.com/rosen-bridge/guard-service/blob/13.0.2/services/guard-service/src/configs/guardsFiroConfigs.ts#L56-L61) from the Firo key-generation ceremony. The path must be a list of numbers. A dash with no value in YAML inserts a null entry.

## Handshake

Merge the [JSON-RPC connection](https://github.com/rosen-bridge/guard-service/blob/13.0.2/services/guard-service/src/configs/guardsHandshakeConfigs.ts#L9-L25) into your `handshake` settings. Replace the example URL with a private endpoint. If authentication is required, set the applicable `HANDSHAKE_RPC_USERNAME`, `HANDSHAKE_RPC_PASSWORD` or `HANDSHAKE_RPC_API_KEY` in the protected `.env` file.

```yaml
handshake:
  chainNetwork: rpc
  rpc:
    url: https://handshake-rpc.example.org
```

Supply Handshake’s own [`bankPublicKey`, `tssChainCode` and numeric `derivationPath`](https://github.com/rosen-bridge/guard-service/blob/13.0.2/services/guard-service/src/configs/guardsHandshakeConfigs.ts#L58-L63) from its ceremony under `handshake` before starting the guard.

See the upstream [Guard setup](https://github.com/rosen-bridge/operation/blob/dev/docs/guard/setup.md#handshake) and [environment references](https://github.com/rosen-bridge/operation/blob/dev/docs/guard/env-references.md).

## Database Backup / Migration

Before a database migration, stop guard writes and keep `db` running. [Export the database and test the restore](backups.md#rosen-postgresql-backups) before changing images or volumes. Preserve the other guard volumes and key material separately.

Check the selected database's tables from the guard Compose directory:

```shell
docker compose exec -T db sh -ec \
  'exec psql -X -v ON_ERROR_STOP=1 -U "${POSTGRES_USER:?}" -d "${POSTGRES_DB:?}" -c "\dt"'
```

The [migration example](https://github.com/rosen-bridge/operation/blob/82f0da2d3c4713a9f738704b4a240033fbe6ed5c/docs/guard/migrate-database.md) includes `block_entity`, `collateral_entity`, `commitment_entity`, `event_trigger_entity`, `permit_entity`, `transaction_entity` and `migrations`. Verify the records as well as the table names. Follow the [migration checklist](upgrades.md#rosen-guard-database-migration-pattern) before cutover.
