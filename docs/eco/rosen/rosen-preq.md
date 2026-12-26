# Rosen Watcher Prerequisites

This page lists the minimum/recommended requirements and pre-setup steps before deploying a Rosen Watcher. It complements the chain-specific guides and troubleshooting.

See also:

- [Watcher setup and FAQ](watcher.md)
- [Bitcoin-specific notes](bitcoin-watcher.md)
- [Troubleshooting](rosen-troubleshooting.md)
- [Security model](security-model.md)

## Hardware and System Requirements

For a single watcher, use these planning estimates and monitor actual utilization:

- CPU: 2 cores
- RAM: 2 GB
- Storage: 20 GB+ for the watcher, with separate capacity for PostgreSQL growth, logs and any local nodes
- Network: Stable broadband; public Internet egress

Recommended (better headroom and multiple networks):

- CPU: 4 cores
- RAM: 4–8 GB
- Storage: 100 GB+ (or separate volumes per service)
- Network: Stable broadband with low packet loss

OS:

- Linux (x86_64) preferred for servers
- Windows 10/11 with WSL2 (Docker Desktop) or native Docker
- macOS (x86_64/ARM). Note: certain ARM environments have compatibility caveats; see [operation issue](https://github.com/rosen-bridge/operation/issues/6)

## Software Prerequisites

- Docker + Docker Compose
  - Docker Desktop (Windows/macOS) or Docker Engine + Compose plugin (Linux)
  - https://docs.docker.com/desktop/
- Git (to clone the operation repository)
- For local use of the Rosen CLI, see the [version requirements](#secure-api-key-hash-blake2b) below.

Verify versions:
```bash
docker --version
docker compose version
git --version
node --version # optional
```

## Ergo Node (if not using an external indexer)

Every watcher needs Ergo configuration. Choose `ergo.type: node` or `ergo.type: explorer`. The [operator guide](https://github.com/rosen-bridge/operation/blob/82f0da2d3c4713a9f738704b4a240033fbe6ed5c/docs/watcher/deploy-docker.md#ergo-config-essential-for-all-watchers) calls for an `ergo.node.url` in both cases. Use an endpoint the container can reach.

When running your own node, enable [extra indexing](conf-node.md#extra-index) for the watcher's WID and asset health checks. Check that the node keeps the full block history. Set the [node REST API address and key](conf.md#rest-api-settings) before startup. A node API key is separate from the watcher API key.

## Chain Node Requirements (by network)

- [Bitcoin](bitcoin-watcher.md) can use a private Bitcoin Core RPC connection or an Esplora backend.
- Cardano needs an endpoint for the selected scanner. Check its support for raw transaction data.
- Ethereum and Binance use RPC. Verify access from the watcher container and configure any required authentication.
- [Ergo](ergo-watcher.md) uses the shared Ergo settings above.

See the [source and confirmation matrix](watcher.md#source-and-confirmation-matrix) for other networks.

## Secure API Key Hash (BLAKE2b)

Use **different keys and formats** for the watcher and the Ergo node.

| Service | Where to put the value | Expected value |
| --- | --- | --- |
| Rosen watcher | `API_KEY_HASH` in `.env` or `api.apiKeyHash` in `config/local.yaml` | The complete salted value from the [Rosen helper](https://github.com/rosen-bridge/utils/blob/72033efa2a8c616ecade8bd582a001ad1f77a3a7/packages/cli/bin/index.ts#L211-L267) |
| Ergo node | `scorex.restApi.apiKeyHash` in the node configuration | [64 hexadecimal characters](conf.md#rest-api-settings) representing the BLAKE2b-256 digest of the node's own key |

[Rosen CLI 2.2.0](https://github.com/rosen-bridge/utils/blob/72033efa2a8c616ecade8bd582a001ad1f77a3a7/packages/cli/package.json) specifies Node.js `^24.24.0` and npm `^11.21.3`. The `blake2b-hash` command takes the key as a positional argument. Run it only on a trusted private machine. Literal arguments can appear in shell history, process listings and logs. The following shows the syntax with a placeholder.

```shell
npx @rosen-bridge/cli@2.2.0 blake2b-hash YOUR_WATCHER_API_KEY
```

Copy just the value after `HASH: `, including both dollar signs, into the [watcher environment file](https://github.com/rosen-bridge/operation/blob/82f0da2d3c4713a9f738704b4a240033fbe6ed5c/docs/watcher/env-references.md). Use single quotes, as in `API_KEY_HASH='$SALT$DIGEST'`, replacing the entire example value. Do not use the literal placeholder or paste this salted value into the Ergo node. Keep the original watcher key private for authenticated actions.

## Networking

Keep the dashboard on `127.0.0.1:3030`. To access a remote watcher, run this on your workstation and open `http://127.0.0.1:3030`:

```bash
ssh -N -L 127.0.0.1:3030:127.0.0.1:3030 user@watcher-server
```

## Environment Files and Minimal Config

Start from [the shared Docker setup](watcher.md#docker-deployment-shape). The [Compose file](https://github.com/rosen-bridge/operation/blob/82f0da2d3c4713a9f738704b4a240033fbe6ed5c/watcher/docker-compose.yaml) loads PostgreSQL settings and service credentials from `.env`. Set the dashboard port with `WATCHER_PORT`. The observed network and scanner endpoints belong in `config/local.yaml`.

For Bitcoin RPC authentication the [environment mappings](https://github.com/rosen-bridge/watcher/blob/6.4.1/docker/custom-environment-variables.yaml) are `BITCOIN_RPC_USERNAME` and `BITCOIN_RPC_PASSWORD`. The URL belongs at `bitcoin.rpc.url`. Keep the Ergo and observed-chain heights separate.

## Quick Start

1. Prepare a dedicated wallet and private environment file using the [watcher instructions](watcher.md#docker-deployment-shape).
2. Configure [Ergo](ergo-watcher.md) or [Bitcoin](bitcoin-watcher.md), or use the [network-specific settings](https://github.com/rosen-bridge/operation/blob/82f0da2d3c4713a9f738704b4a240033fbe6ed5c/docs/watcher/deploy-docker.md) for your chain.
3. Validate the Compose configuration, start the stack and verify health before requesting permits.

Then consult:

- Windows: video and guide linked in [watcher setup and FAQ](watcher.md)
- macOS/Linux: tutorials and known issues in [watcher setup and FAQ](watcher.md)

## Security Best Practices

- Use unique API keys and keep hashes private.
- Restrict inbound access to watcher ports; prefer private networks/VPN/SSH tunnels.
- Keep Docker, OS, and node software patched.
- Do not reuse RPC credentials.
- Monitor logs for errors (see [watcher.md](watcher.md) for common docker commands).
- Consider process supervision and external monitoring (e.g., UptimeRobot, Healthchecks.io).

## Maintenance

For upgrades and restarts, see [working with Docker](watcher.md#working-with-docker). Changing the initial height does not rewind a populated database. Before planning a fresh scan, [export and test a backup](backups.md#rosen-postgresql-backups). Keep the original database available for rollback.

Refer back to chain-specific pages and the [rosen-troubleshooting.md](rosen-troubleshooting.md) guide for operational incidents.
