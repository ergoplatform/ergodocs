---
tags:
  - Interaction
  - RPC
  - Node
  - Explorer
  - API
owner: docs
last_reviewed: 2026-12-12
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
  - repo: celaut-project/nodo
    branch: stable
    paths:
      - README.md
      - docs/CANONICAL_ENCODING.md
source_of_truth:
  - https://github.com/ergoplatform/ergo/tree/master/src/main/resources/application.conf
  - https://github.com/ergoplatform/ergo/tree/master/src/main/resources/api/openapi.yaml
  - https://github.com/rosen-bridge/operation/tree/dev/docs/watcher/deploy-docker.md
  - https://github.com/ergoplatform/oracle-core/tree/develop/docs/how_to_bootstrap.md
  - https://github.com/celaut-project/nodo/tree/stable/docs/CANONICAL_ENCODING.md
---

# Deploy Ergo Infrastructure

Deploy pages are for operators running infrastructure: nodes, APIs, wallets, indexers, Rosen watchers, oracle pools, and blockchain-indexing services.

Start with the [Deployment Runbook](deploy-runbook.md) if you are choosing a topology or hardening an existing host.

## Deploy Map

::cards::

[{
 "title": "Run a Node",
 "content": "Install, configure, sync, monitor, and harden the Ergo reference client.",
 "url": "../node/install.md"
 },
 {
 "title": "Node Operations",
 "content": "Operational runbooks for hardening, monitoring, upgrades, backups, reverse proxies, and incidents.",
 "url": "../node/operations/hardening.md"
 },
 {
 "title": "APIs & Indexing",
 "content": "Expose node APIs, use indexed routes, deploy explorer-style stacks, or build a custom indexer.",
 "url": "tutorials/blockchain-indexing.md"
 },
 {
 "title": "Rosen & Oracles",
 "content": "Operate Rosen watchers/guards or bootstrap oracle infrastructure.",
 "url": "../eco/rosen/watcher.md"
 }]

::/cards::

## Next Steps

- New operator: start with the [Deployment Runbook](deploy-runbook.md).
- Need API details: use [Swagger Overview](swagger.md) or [Technical Lookup](technical-lookup.md).
- Debugging an outage: use [Troubleshooting](support-troubleshooting.md).
- Mining pool operator: go to [Mining Pool Operations](pool-ops.md).

## Operator Paths

| Need | Start here | Why |
| --- | --- | --- |
| Run a validating node | [Node install overview](install.md) | Choose manual, Docker, Raspberry Pi, Android, or source build. |
| Choose archival, pruned, digest, or light mode | [Modes of operation](modes.md) | Pick storage and validation trade-offs before syncing. |
| Harden config and API access | [Node configuration](conf.md) | Set data directory, REST API, P2P, wallet, and network config. |
| Serve indexed API queries | [Indexed Node API](indexed-node.md) | Requires `ergo.node.extraIndex = true`. |
| Use Swagger / OpenAPI | [Swagger overview](swagger.md) | Explore REST endpoints and protected wallet routes. |
| Run Rosen watchers | [Rosen watcher deployment](watcher.md) | Docker deployment, `local.yaml`, chain sources, and health checks. |
| Operate oracle pools | [Oracle Core](oracle.md) and [Oracle bootstrap](oracle-bootstrap.md) | Bootstrap pools, distribute tokens/config, run oracle operators. |
| Build a custom indexer | [Blockchain indexing](blockchain-indexing.md) | Compare explorer API, node API, and custom chain-grabber setups. |
| Run Celaut service infrastructure | [Celaut](celaut.md) | Use Nodo for service execution, peer delegation, resource pricing, and Ergo-settled payments; execution and networking remain alpha. |

## Public Services vs Owned Infrastructure

Public nodes and explorers are useful for experiments, but production services should run their own node or indexer where possible.

- Public node APIs can disappear, lag, rate-limit, or expose only a subset of routes.
- Wallet, watcher, oracle, and transaction-submission workflows depend on API availability and correct network view.
- Indexed routes under `/blockchain/...` require a node with `extraIndex = true`; not every public node enables this.
- Services that hold secrets should not send wallet API keys, mnemonics, or private operational data to third-party hosts.

Useful public entry points:

- Ergo Explorer: [explorer.ergoplatform.com](https://explorer.ergoplatform.com/)
- Ergo Explorer alternatives: [ergexplorer.com](https://ergexplorer.com/), [sigmaspace.io](https://sigmaspace.io/), [ergoscan.me](https://ergoscan.me/)
- Public node with indexed `/blockchain/...` routes: [node.ergoscan.me](https://node.ergoscan.me/swagger) (wallet routes closed; [rate limits](https://api.ergoscan.me/docs#limits))
- Peer discovery and connection management: [Peer Management](peer-management.md)

For a [Rosen watcher](watcher.md), choose the observed network first. Handshake watchers need [Handshake RPC](watcher.md#handshake-watchers) as well as the Ergo connection used for reporting.

For [Celaut deployments](celaut.md#canonical-service-identity), compare the requested service ID with the hash of the received canonical specification. Nodo’s [encoding rules](https://github.com/celaut-project/nodo/blob/stable/docs/CANONICAL_ENCODING.md) cover the service and filesystem. Re-encoding a message before verification can change the bytes you are checking.

## Baseline Hardening

- Keep node REST API private by default. Use localhost, SSH tunnels, VPN, firewall rules, or HTTPS reverse proxy.
- Change the example `apiKeyHash`; it is the hash of `hello` in the default config.
- Put node data, wallet files, PostgreSQL data, and watcher volumes on durable storage.
- Track node sync height and indexed height separately.
- Back up wallet files and mnemonics offline. Do not keep seed phrases in shared config files.
- For Rosen watchers, prefer environment variables for `MNEMONIC`, `API_KEY_HASH`, RPC credentials, and API tokens.
