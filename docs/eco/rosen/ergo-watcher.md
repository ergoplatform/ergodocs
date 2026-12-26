---
owner: docs
last_reviewed: 2026-12-12
source_repos:
  - repo: rosen-bridge/operation
    branch: dev
    paths:
      - docs/watcher/deploy-docker.md
source_of_truth:
  - https://github.com/rosen-bridge/operation/tree/dev/docs/watcher/deploy-docker.md
---

# Ergo Rosen Bridge Watcher Setup

Watchers are integral to Rosen Bridge, serving as cross-chain oracles. They observe and report deposit events on their network to Ergo, contributing to the network's security and expansion.

Keep `network: ergo` for a watcher observing Ergo. The [Handshake RPC settings](watcher.md#handshake-watchers) apply only to a separate watcher observing Handshake.

/// admonition | This section is adapted from the [deploy-docker.md](https://github.com/rosen-bridge/operation/blob/dev/docs/watcher/deploy-docker.md) section on the Rosen Bridge documentation.
    type: info
///

## Clone the Repository and Prepare the Environment

Use the [shared watcher setup](watcher.md#docker-deployment-shape) to prepare `operation/watcher/.env`. Configure the files **before** bringing up containers. The old `rosen_mac_install.sh` installer is retired. If you used it, review node API exposure and the API key, and check where the wallet mnemonic was entered or stored. Do not share terminal output or configuration files.

## Configure Environment Variables and Permissions

Set the PostgreSQL values, `MNEMONIC` and `API_KEY_HASH` in the private `.env` file. Use a new, dedicated watcher wallet. The [watcher hash and node API digest](rosen-preq.md#secure-api-key-hash-blake2b) have different formats. Check that the service can read `config/local.yaml` and write to `logs`.

## Configure Docker for ARM Devices (if applicable)

Check image support for your architecture before deployment. The [current Compose file](https://github.com/rosen-bridge/operation/blob/82f0da2d3c4713a9f738704b4a240033fbe6ed5c/watcher/docker-compose.yaml) uses PostgreSQL 17.0. Avoid switching major versions or changing the data mount to work around an image compatibility issue. For an existing installation, [back up and test a restore](backups.md#rosen-postgresql-backups) first.

## Pull Docker Images and Start the Watcher

### Configure the `local.yaml` File for Ergo

Replace the URL with an indexed node on a private network accessible from the container. Replace the sample height with a recent Ergo block height. The [Ergo watcher example](https://github.com/rosen-bridge/operation/blob/82f0da2d3c4713a9f738704b4a240033fbe6ed5c/docs/watcher/deploy-docker.md#ergo-config-essential-for-all-watchers) uses nine observation confirmations.

```yaml
network: ergo
ergo:
  type: node
  initialHeight: 1234567
  node:
    url: https://ergo-node.example.org
observation:
  confirmation: 9
```

The node URL needs a scheme. `127.0.0.1` inside the watcher container refers to that container. Use the node's private hostname or a service name on a shared Docker network. Keep the node REST API private.

## Start the Watcher and Monitor

From `operation/watcher`, after saving the configuration:

```shell
docker compose config -q &&
  docker compose pull &&
  docker compose up -d &&
  docker compose ps
```

Check service health and scanner progress at `http://127.0.0.1:3030`.

### Optional Monitoring Agents

The [monitoring profiles](watcher.md#monitoring-agents) are optional. Review the host mounts, log destination and credentials before enabling either profile. Keep existing environment files when upgrading.

## Note

Changing `ergo.initialHeight` after the watcher has scanned blocks will not rewind its database. Check the [troubleshooting guide](watcher.md#troubleshooting) before attempting a rescan.
