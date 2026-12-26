---
owner: docs
last_reviewed: 2026-12-23
source_repos:
  - repo: rosen-bridge/operation
    branch: dev
    paths:
      - docs/watcher/deploy-docker.md
  - repo: rosen-bridge/utils
    branch: dev
    paths:
      - packages/cli
source_of_truth:
  - https://github.com/rosen-bridge/operation/tree/dev/docs/watcher/deploy-docker.md
  - https://github.com/rosen-bridge/utils/tree/dev/packages/cli
---

# Bitcoin Rosen Bridge Watcher Setup

To participate as a watcher in the Rosen Bridge, you need to deploy a watcher app that observes one of the supported networks. Each supported network has its own set of watchers responsible for reporting users' actions on that specific network.

## Docker Setup

Keep `network: bitcoin` for a watcher observing Bitcoin. The [Handshake RPC settings](watcher.md#handshake-watchers) apply only to a separate watcher observing Handshake.

/// admonition | This section is adapted from the [deploy-docker.md](https://github.com/rosen-bridge/operation/blob/dev/docs/watcher/deploy-docker.md) section on the Rosen Bridge documentation.
    type: info
///

Prepare the [shared Docker environment](watcher.md#docker-deployment-shape) in `operation/watcher`. Complete the following configuration before starting the stack.

### Environment Variable Configurations

Use `.env` for the database settings, `MNEMONIC` and `API_KEY_HASH`. The [watcher image](https://github.com/rosen-bridge/watcher/blob/6.4.1/docker/custom-environment-variables.yaml) also reads `BITCOIN_RPC_USERNAME` and `BITCOIN_RPC_PASSWORD` for Bitcoin Core authentication. Protect the file and avoid putting credentials in URLs.

The optional [`rewardCollection.threshold`](https://github.com/rosen-bridge/watcher/blob/6.4.1/src/config/config.ts#L290-L295) controls when the watcher collects eRSN rewards. RSN has three decimal places, so the [operator guide](https://github.com/rosen-bridge/operation/blob/82f0da2d3c4713a9f738704b4a240033fbe6ed5c/docs/watcher/deploy-docker.md#reward-collection) uses `200000` for 200 RSN.

//// details | Working with Docker
    {type: info, open: false}

Use `docker compose ps` to check service status. Inspect logs privately. For updates and restarts see [working with Docker](watcher.md#working-with-docker).

/// details | Dumping databases
    {type: warning, open: false}

Follow [Rosen PostgreSQL backups](backups.md#rosen-postgresql-backups) while `db` is running. Removing the database volume destroys its contents without exporting them.
///

For ARM systems, check support for the selected images before starting. The [supplied Compose file](https://github.com/rosen-bridge/operation/blob/82f0da2d3c4713a9f738704b4a240033fbe6ed5c/watcher/docker-compose.yaml) uses PostgreSQL 17.0. Switching major versions or changing an existing data mount requires a migration plan.
////

### Pull Docker Images and Run Service

After completing [the example configuration](#example-configuration-for-bitcoin-watcher) with your own endpoints and heights, run the following from `operation/watcher`:

```shell
docker compose config -q &&
  docker compose pull &&
  docker compose up -d &&
  docker compose ps
```

## Local Config

Edit `config/local.yaml`. Merge settings under the same YAML key. For example, place `storeRawData` and `confirmation` under one `observation` mapping.

### Specify the Target Network

Set the target network you're watching. Current watcher releases also support `firo`; this page configures `bitcoin`:

```yaml
network: bitcoin
```

### Optional Monitoring Agents

The [monitoring profiles](watcher.md#monitoring-agents) are optional. Review the host mounts, log destination and credentials before enabling either profile. Keep existing environment files when upgrading.

## Observation Raw Data

Watchers store observation raw data by default so advanced users can inspect source-chain request data in the watcher UI. This does not change watcher behavior. To disable raw-data storage, add:

```yaml
observation:
  storeRawData: false
```

### API Configuration

Use the [watcher API key format](rosen-preq.md#secure-api-key-hash-blake2b). The watcher API key, Bitcoin Core RPC password and Ergo node API key are separate credentials.

### Bitcoin Configuration

Choose [`rpc` or `esplora`](https://github.com/rosen-bridge/operation/blob/82f0da2d3c4713a9f738704b4a240033fbe6ed5c/docs/watcher/deploy-docker.md#bitcoin-config-just-for-bitcoin-watchers) and set `bitcoin.initial.height` to a recent Bitcoin height. The [watcher reads these fields under `bitcoin`](https://github.com/rosen-bridge/watcher/blob/6.4.1/src/config/config.ts#L453-L475). Set `observation.confirmation` to `1` for the Bitcoin example.

//// details | Setting Up a Bitcoin Node (RPC)
    {type: info, open: false}

!!! warning "Keep Bitcoin Core RPC private"
    [Bitcoin Core warns against public RPC access](https://github.com/bitcoin/bitcoin/blob/master/doc/JSON-RPC-interface.md#security). RPC authentication alone does not encrypt the connection. Never open the RPC port to the Internet or put a username and password into a remote URL.

1. Install [Bitcoin Core](https://bitcoincore.org/en/download/). For a local RPC server, configure `bitcoin.conf` with a full transaction index and keep the default loopback binding:

    ```conf
    server=1
    txindex=1
    ```

2. A watcher in a separate container cannot reach a host service via the container's own `127.0.0.1`. Provide a private, access-controlled path, such as a tunnel with an endpoint reachable only by the watcher. For separate hosts use an encrypted connection. If you cannot provide a private route, use Esplora.
3. For static credentials, use the local `share/rpcauth` utility distributed with the [Bitcoin Core source](https://github.com/bitcoin/bitcoin/tree/master/share/rpcauth). Put its `rpcauth` line in `bitcoin.conf` and the corresponding credentials in the watcher environment. Keep them out of command history and logs.
4. After applying the settings and restarting Bitcoin Core, check the chain and index separately:

    ```shell
    bitcoin-cli getblockchaininfo
    bitcoin-cli getindexinfo txindex
    ```

    Check [`initialblockdownload`](https://bitcoincore.org/en/doc/30.0.0/rpc/blockchain/getblockchaininfo/), compare the block height with the current chain tip and wait for [`txindex.synced`](https://bitcoincore.org/en/doc/30.0.0/rpc/util/getindexinfo/) to be true.

This configuration supports [confirmed transaction lookups by ID](https://bitcoincore.org/en/doc/30.0.0/rpc/rawtransactions/getrawtransaction/) without a block hash. Bitcoin Core's `txindex` is incompatible with pruning. Plan storage for the full chain and index, or use a suitable Esplora backend.
////

For Esplora, replace the entire `bitcoin` block in the example below. The operator guide uses the following base URL. Choose a backend you trust and update the sample height.

```yaml
bitcoin:
  type: esplora
  esplora:
    url: https://blockstream.info
  initial:
    height: 800000
```

### Ergo Configuration

Use a new wallet dedicated to the watcher. Set `MNEMONIC` in the private environment file. The file persists on disk. Use [the shared Ergo settings](watcher.md#localyaml-essentials) for reporting and rewards. Set `ergo.initialHeight` independently of the Bitcoin height. The watched network is Bitcoin, so keep its single observation confirmation setting.

### Example Configuration for Bitcoin Watcher

Replace both example URLs and both heights. Supply credentials through `.env` as described above. The HTTPS RPC URL represents your private encrypted endpoint, which must forward requests to Bitcoin Core.

```yaml
network: bitcoin
ergo:
  type: explorer
  initialHeight: 1234567
  node:
    url: https://ergo-node.example.org
bitcoin:
  type: rpc
  rpc:
    url: https://bitcoin-rpc.example.org
  initial:
    height: 800000
observation:
  confirmation: 1
```

## Get Your Watcher Permit

After setting up and running your watcher instance, access the watcher UI by visiting [localhost:3030](http://localhost:3030). From your dashboard, you can view network information, assets, and health status alongside action buttons. To activate your watcher, proceed to the 'LOCK' action, where you can utilize assets from the watcher wallet for registration and obtain reporting permits. Top up your wallet with the specified amounts of ERG and RSN to receive these permits.

As a watcher, your primary responsibility is to monitor your network and report actions related to the bridge. To report a bridge event, you must have report permits. Acquiring these permits involves two types of payments:

1. **Collateral:** Provide one-time collateral in the form of ERG and RSN tokens to obtain initial report permits. This collateral serves as a security measure to mitigate Sybil attacks. When you return all your report permits, the collateral is refunded, and your watcher is unregistered.

2. **RSN for Permits:** Lock RSN tokens to receive permit tokens. Use these tokens to create report permits for reporting events. The number of report permits determines how many concurrent reports you can create. In the event of a valid report, the permit is refunded along with your reward. If the report is invalid, the permit is seized as a penalty.

/// admonition | For tips, troubleshooting, FAQs, and other information, please refer to the main [watcher documentation](watcher.md).
    type: info
///
