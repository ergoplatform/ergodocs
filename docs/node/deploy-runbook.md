---
tags:
  - Deploy
  - Operations
  - Node
  - Indexing
  - Watchers
owner: docs
last_reviewed: 2026-12-28
source_repos:
  - repo: ergoplatform/ergo
    branch: master
    paths:
      - src/main/resources/application.conf
      - src/main/resources/api/openapi.yaml
  - repo: rosen-bridge/operation
    branch: dev
    paths:
      - docs/watcher/deploy-docker.md
  - repo: ergoplatform/oracle-core
    branch: develop
    paths:
      - docs/how_to_bootstrap.md
  - repo: ergoplatform/explorer-backend
    branch: master
    paths:
      - modules/chain-grabber/src/main/resources/application.conf
source_of_truth:
  - https://github.com/ergoplatform/ergo/tree/master/src/main/resources/application.conf
  - https://github.com/ergoplatform/ergo/tree/master/src/main/resources/api/openapi.yaml
  - https://github.com/rosen-bridge/operation/tree/dev/docs/watcher/deploy-docker.md
  - https://github.com/rosen-bridge/operation/blob/dev/docs/watcher/deploy-docker.md#handshake-config-just-for-handshake-watchers
  - https://github.com/ergoplatform/oracle-core/tree/develop/docs/how_to_bootstrap.md
  - https://github.com/ergoplatform/explorer-backend/tree/master/modules/chain-grabber/src/main/resources/application.conf
---

# Deployment Runbook

Use this page to choose the right operational setup before following a specific install guide.

## Pick a Profile

| Goal | Profile | Key settings | Follow-up |
| --- | --- | --- | --- |
| Validate the chain with minimum operator work | Pruned full node | `stateType = "utxo"`, UTXO bootstrap or pruning flow | [Pruned full node](pruned-full-node.md) |
| Keep full block history | Archival node | `blocksToKeep = -1` | [Archival node](archival-node.md) |
| Serve dApp/indexer queries from node API | Indexed node | `ergo.node.extraIndex = true` | [Indexed Node API](indexed-node.md) |
| Run Rosen watchers | Watcher host plus Ergo data source | indexed Ergo node recommended for health checks | [Rosen watcher](watcher.md) |
| Run Rosen guards | Guard host plus keygen output | guard API, DB, signing toggles, secrets | [Rosen guard](guard.md) |
| Bootstrap oracle pools | Oracle operator node | funded wallet, API access, `oracle-core` config | [Oracle bootstrap](oracle-bootstrap.md) |
| Build a custom explorer/indexer | Explorer backend stack | node API, PostgreSQL, Redis, chain-grabber | [Blockchain indexing](blockchain-indexing.md) |
| Host a mining pool | Pool stack plus node | stratum/miningcore, payout ops, pool DB | [Mining pool operations](pool-ops.md) |

## Ports and Exposure

| Service | Default | Expose publicly? | Notes |
| --- | --- | --- | --- |
| Node P2P | `9030` on mainnet, `9023` on testnet | Yes, for reachable public nodes | Set `declaredAddress` or UPnP if peers must dial in. |
| Node REST API | `9053` on mainnet, `9052` on testnet | No direct public exposure | Keep behind localhost, VPN, SSH tunnel, or HTTPS reverse proxy. |
| Rosen watcher UI/API | `3030` | Prefer private access | Use SSH forwarding for headless servers. |
| PostgreSQL / Redis | deployment-specific | No | Keep bound to private network/container network. |

The reference client’s [v6.0.9 mainnet settings](https://github.com/ergoplatform/ergo/blob/v6.0.9/src/main/resources/mainnet.conf) override the base REST port. Set [REST API access](conf.md#rest-api-settings) explicitly in your local configuration. Bind to localhost and use a secure tunnel or an HTTPS reverse proxy for remote access. The `api_key` header carries the original key.

When a client or proxy validates requests, use the [node API schema](swagger.md) for the deployed version. For example, v6.0.9 limits the `source` and `script` fields to 32,768 characters and `/utils/seed/{length}` to 0–1,024 bytes. These field limits differ from the total JSON request size.

## Node Configuration Checklist

- Set `ergo.directory` to a stable data volume before first sync.
- Keep `ergo.node.verifyTransactions = true` for normal mainnet operation.
- Use `ergo.node.extraIndex = true` only when you need `/blockchain/...` indexed routes or services that depend on them.
- Keep `scorex.network.maxConnections` sized for the host; default config uses `30`.
- If accepting inbound peers, configure `scorex.network.declaredAddress` or UPnP and open the P2P port.
- Current upstream `application.conf` uses `allowLocal` for site-local, link-local, and loopback P2P access. Older notes may still mention `localOnly`.
- Protect the node wallet keystore and keep an offline backup of the mnemonic and any mnemonic passphrase. Use the [wallet setup procedure](wallet-setup.md). The node’s `testMnemonic` option is for tests only.
- Set `scorex.restApi.apiKeyHash` to the Blake2b256 hash of a unique API key. Bind REST to loopback unless you have set up a private network with access controls.

## Indexed API Checklist

Enable `extraIndex` before relying on these routes:

- `/blockchain/indexedHeight`
- `/blockchain/transaction/byId/{txId}`
- `/blockchain/transaction/byAddress`
- `/blockchain/box/byTokenId/{tokenId}`
- `/blockchain/box/unspent/byAddress`
- `/blockchain/box/byTemplateHash/{hash}`
- `/blockchain/token/byId/{tokenId}`
- `/blockchain/balance`

Watch `indexedHeight` separately from node sync height. A node can be chain-synced while the extra index is still catching up.

## Rosen Watcher Checklist

Start with the [watcher setup](watcher.md#docker-deployment-shape). Configure both `.env` and `config/local.yaml` before starting any containers.

Minimum configuration pieces:

- Use `.env` for the PostgreSQL settings, `MNEMONIC`, `API_KEY_HASH` and any required RPC credentials.
- Use `config/local.yaml` for `network`, the Ergo endpoints, scanner heights and the observed chain’s settings.
- For `api.apiKeyHash` or `API_KEY_HASH`, use the [watcher hash format](rosen-preq.md#secure-api-key-hash-blake2b). Use a separate key and hexadecimal digest for the node.
- `ergo.type`: `node` or `explorer`; if using a node, enable `extraIndex` for reliable watcher health fields.
- `ergo.initialHeight` sets the starting Ergo height. Other scanners can use a separate field, such as `bitcoin.initial.height`. Changing it after startup does not rewind an existing watcher database; preserve the original volumes and [test a backup](backups.md#rosen-postgresql-backups) before planning any rebuild.
- `observation.confirmation`: tune per watched chain. Source docs recommend `9` for Ergo, `1` for Bitcoin, `20` for Ethereum, `25` for Cardano, and `300` for Binance.

For a Handshake watcher, add a `handshake` section to `local.yaml`. Upstream currently supports RPC endpoints only: set `type: rpc`, `rpc.url`, an optional `rpc.timeout`, and `initial.height` near the latest Handshake block. `HANDSHAKE_RPC_USERNAME` and `HANDSHAKE_RPC_PASSWORD` can supply authentication instead of putting credentials in the config. Source docs recommend `observation.confirmation: 2` for Handshake. After startup, changing the Handshake initial height does not rewind an existing watcher; remove volumes and update both the Ergo and Handshake initial heights if a rescan is needed. See the [upstream Handshake configuration](https://github.com/rosen-bridge/operation/blob/dev/docs/watcher/deploy-docker.md#handshake-config-just-for-handshake-watchers).

Keep the dedicated watcher mnemonic and hash out of shared snippets. The standard Compose file passes `.env` to both the service and the database.

For optional [watcher monitoring](watcher.md#monitoring-agents), check the mounts and configure the destination before enabling the profiles. Guards use a [different Alloy file and log path](guard.md#docker-setup-shape).

## Rosen Guard Checklist

- Complete key generation ceremony before running guard service.
- For [guard service 13](guard.md), review the cold-storage limits in `config/local.yaml` and remove obsolete threshold-file mounts from custom Compose overrides.
- Keep `isManualTxRequestActive` and `isArbitraryOrderRequestActive` set to `false` except during explicit manual flows.
- Put `API_KEY_HASH`, `MNEMONIC`, `TSS_SECRET`, RPC credentials, and webhook URLs in `.env` where supported.
- Back up guard PostgreSQL before Docker image or schema migrations.
- Monitor guard DB, service health, and signing-request queues.

## Oracle Pool Checklist

Oracle pool bootstrap has two phases:

1. Generate and edit config:

```console
oracle-core generate-oracle-config
oracle-core bootstrap --generate-config-template bootstrap.yaml
```

2. Bootstrap and distribute operator material:

```console
oracle-core bootstrap bootstrap.yaml
oracle-core run
```

Plan pool size before minting tokens. For example, a 9-oracle pool with `min_data_points: 5` and `min_votes: 5` keeps consensus above half while leaving room for new operators. Operators need oracle, reward, and ballot tokens plus the generated pool config.

## Explorer / Chain-Grabber Checklist

Explorer backend `chain-grabber` expects:

- node API source under `network.master-nodes`
- PostgreSQL connection under `db.url`, `db.user`, `db.pass`
- Redis cache under `redis-cache.url`
- poll intervals such as `chain-poll-interval = 15s` and `epoch-poll-interval = 60s`
- optional indexes for box registers, script constants, block extensions, ADProofs, and block stats

Run this as an indexer workload, not as a replacement for the node's own validation.

## Index Recovery Readiness

In v6.0.9, affected indexed reads can return `503` with `Retry-After` during checkpoint/rollback recovery. Keep the error distinct from an empty balance/history and monitor `/blockchain/indexedHeight` beside full-block progress. An upgrade can require an index rebuild; deleting node data restarts work rather than resolving temporary readiness. See [Indexed Node API](indexed-node.md).
