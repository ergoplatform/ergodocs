---
tags:
  - Node
  - Reference Client
  - Installation
  - Setup
  - Guide
owner: docs
last_reviewed: 2026-12-28
source_repos:
  - repo: ergoplatform/ergo
    branch: master
    release_watch: true
    paths:
      - src/main/resources/application.conf
      - src/main/scala/org/ergoplatform/nodeView/
source_of_truth:
  - https://github.com/ergoplatform/ergo
  - https://github.com/ergoplatform/ergo/releases/tag/v6.0.9
  - https://github.com/ergoplatform/ergo/releases/tag/v6.1.9
  - https://github.com/ergoplatform/ergo/releases/tag/v6.5.0-RC3
---

# The Ergo Reference Client (Node)

The Ergo Node is the core software that connects to the Ergo [P2P network](p2p-protocol-overview.md), validates [transactions](transactions.md) and [blocks](block.md), and maintains a copy of the blockchain. Running a node is crucial for the network's decentralization and security. This page outlines the installation options and resources for the Ergo reference client.

/// details | Alternatives
    {type: info, open: true}
If you're simply looking for a secure place to store your ERG, see the [Wallets](wallets-overview.md) page. Some wallets like [Satergo](satergo.md) offer an integrated option to install and run a full node.
///

///// details | Installing the Ergo Reference Client
    {type: tip, open: true}
//// details | Minimum Requirements & Pre-requisites
    {type: warning, open: false}
**Java**

Install a current Java 11 build from [Eclipse Temurin](https://adoptium.net/temurin/releases/?version=11) for your operating system and processor. Confirm the active version in a terminal.

```bash
java -version
```

**Hardware**

Plan disk space for the [mode you choose](modes.md). An archival node keeps the full block history. A pruned UTXO node still needs space for the current UTXO set, headers and recent blocks. Allow for growth and use a fast SSD for synchronization. If you set `-Xmx4G`, leave memory available for the rest of the JVM and the operating system.

The default `application.conf` is a testnet configuration and advertises `appVersion = 6.0.9`. Both mainnet and testnet chain configurations use protocol version 4 for the 6.0 interpreter feature set.

Use the [v6.0.9 stable release](https://github.com/ergoplatform/ergo/releases/tag/v6.0.9) for LevelDB. The [v6.1.9 prerelease](https://github.com/ergoplatform/ergo/releases/tag/v6.1.9) uses RocksDB and needs a separate data directory. Verify the JAR checksum and [stop the node cleanly](upgrades.md) before replacing an existing JAR.

////
//// details | Modes of operation
    {type: notes, open: true}
Choose a [mode of operation](modes.md) based on how much history you need and how you want to synchronize.
/// details | Full Archival Node
    {type: tip, open: false}
This mode stores the entire blockchain history. To install from scratch, refer to the [manual install](manual.md) page for detailed instructions.
///
/// details | Pruned Full Node
    {type: tip, open: false}
A [pruned full node](pruned-full-node.md) can start from a UTXO snapshot and use [NiPoPoWs](nipopows.md) for header synchronization. It validates subsequent blocks without replaying the full history. Sync time depends on peers, network speed and disk performance.

For wallet recovery that requires a full rescan, use an [unpruned node](wallet-setup.md).
///
/// details | Light Full Node
    {type: tip, open: false}
[This mode](light-full-node.md) only holds the root digest of the state dictionary and checks full blocks or a suffix of the blockchain, depending on the `blocksToKeep` setting ([History Pruning](history-pruning.md)).
///
////

//// details | Per device
    {type: notes, open: true}
/// details | Android
    {type: tip, open: false}
Sync the entire Ergo blockchain on your [mobile device](node-android.md)!
///
/// details | Raspberri Pi
    {type: tip, open: false}
Run a node on a [Raspberry Pi](pi.md)!
///
////

//// details | Developer Resources
    {type: notes, open: false}

To build the node from source, follow the [node repository instructions](https://github.com/ergoplatform/ergo#building-and-running-the-node-and-ui).

/// details | Get setup on Testnet
    {type: tip, open: false}
Alternatively, if you want to get started on the [testnet](testnet.md), there is a dedicated [testnet setup guide](testnet.md) available.
///
/// details | Use Docker
    {type: tip, open: false}
For more convenience, Docker provides a streamlined way to install and run the Ergo Node. Refer to the [Docker guide](docker.md) for instructions on setting up the node using Docker.
///
/// details | Toolkits
    {type: notes, open: false}

- [Explorer & Node Bundles](explorer-stack.md): Access pre-packaged bundles that include an Ergo Node and explorer-related services for easy setup.
- [Ergosphere](https://ergosphere.cloud/): Ergosphere is an Umbrel-like solution that simplifies the setup of self-hosted Ergo services. Please note that it is currently in the BETA stage.
- [Lumen](https://github.com/from-ufa/lumen) is a live Ergo node and oracle dashboard. Its optional outbound WebSocket bridge exposes allowlisted read-only node data without opening the node REST port; protect the bridge token like a password and verify the operator documentation before deployment.
- [Ergode](https://github.com/ross-weir/ergode) (ergo-node) is an Ergo node implementation in TypeScript, targeting web and native runtimes.
- [Ergo Rust Node](rust-node.md) is an experimental Rust implementation that reached mainnet validation to tip during 2026 testing.
- [Ergo Proxy](ergo-proxy.md) and [Ergo Relay](ergo-relay.md) are lightweight P2P/broadcast tools for relay experiments and transaction broadcast; they do not replace a validating full node.
///
/// details | Resources
    {type: notes, open: false}
- Check [peer connections and sync progress](monitoring.md) on your node. [Ergonodes](https://ergonodes.net/) provides a separate view of publicly discoverable peers.
- [Node Frequently Asked Questions](node-faq.md): Find answers to common questions about the Ergo Node.
- [Modes of Operation](modes.md): Learn about the different modes of operation available for the Ergo Node.
- [Node APIs](swagger.md): Explore the APIs provided by the Ergo Node for interacting with the blockchain.
- [Node Configuration](conf.md): Details on configuring the node via the `application.conf` file.
- [Node Protocol Details](protocol.md): Information on the underlying network protocol.
///
////
