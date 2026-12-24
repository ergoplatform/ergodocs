---
owner: docs
last_reviewed: 2026-10-14
source_repos:
  - repo: ergoplatform/ergo
    branch: master
    paths:
      - src/main/resources/testnet.conf
source_of_truth:
  - https://github.com/ergoplatform/ergo/tree/master/src/main/resources/testnet.conf
  - https://github.com/ergoplatform/ergo/pull/2415
  - https://github.com/ergoplatform/ergo/releases/tag/v6.0.4RC1
---

# Testnet Configuration

This document describes the main sections and fields of the [Ergo node configuration file for the Test Network](https://github.com/ergoplatform/ergo/blob/master/src/main/resources/testnet.conf). This configuration serves the need for non-breaking changes testing.

## Ergo Configuration Section

### Network Type

`ergo.networkType = "testnet"`
This setting defines the network type. For testing purposes, it's set to "testnet".

### Node Configuration

`ergo.node`
This section contains parameters related to the node settings.

- `headerChainDiff` defines the maximum allowed number of blocks difference between the current local chain and the network. If the difference exceeds this value, the node is considered unsynchronized.
- `internalMinersCount` sets the number of internal miner threads. This helps reproduce real-world scenarios like having multiple GPU miners.
- `internalMinerPollingInterval` is the polling interval for GPU miners.
- `maxTransactionCost` sets the maximum cost for a transaction to be propagated across the network.
- `adProofsSuffixLength` determines the size of the suffix for dumping ADProofs during bootstrapping.
- `checkpoint` is a mandatory checkpoint introduced due to some violations in the PaiNet.

### Chain Configuration

`ergo.chain`
This section includes parameters related to the blockchain.

- `protocolVersion = 4` selects the protocol version in the v6.0.8 profile.
- `addressPrefix` is the prefix for network addresses. Reserved values include 0 (for mainnet) and 16 (for testnet).
- `initialDifficultyHex` sets the initial difficulty for the network.
- `epochLength` defines the length of an epoch in difficulty recalculation. A value of 1 means difficulty is recalculated every block.
- `blockInterval = 45s` is the target time between testnet blocks.
- `monetary.minerRewardDelay` sets the delay between when a block is mined and when the reward can be spent.
- `voting` contains parameters related to the voting mechanism, such as the length of a voting epoch, the number of epochs for soft-fork voting, and activation epochs for a soft-fork after acceptance.
- `reemission` includes parameters related to the emission process.
- `genesisStateDigestHex` is the Base16 representation of the genesis state roothash.

For 6.0-era networks, protocol version 4 corresponds to the 6.0 interpreter feature set. Testnet settings are intended for non-breaking feature testing and may diverge from mainnet activation heights. Current `testnet.conf` sets the 6.0 voting `activationHeight` to `100000001`, keeping that activation effectively out of normal testnet operation unless the configuration is changed.

A June 2026 testnet review found that missing explicit V2 settings could let testnet inherit mainnet V2 activation defaults. [PR #2415](https://github.com/ergoplatform/ergo/pull/2415) added explicit testnet overrides: `version2ActivationHeight = 2147483647` and `version2ActivationDifficultyHex = "20"`. These settings are included in the [v6.0.4RC1](https://github.com/ergoplatform/ergo/releases/tag/v6.0.4RC1) prerelease; operators debugging older testnet binaries or data directories should compare their local config before assuming peer or miner faults.

### Voting Configuration

`ergo.voting`
This section allows configuration of voting parameters.

### Wallet Configuration

`ergo.wallet.secretStorage.secretDir`
Sets the directory for the wallet's secret storage.

## Scorex Configuration Section

### Network Configuration

`scorex.network`
This section includes parameters related to the network settings.

- `magicBytes` is a unique identifier for the network protocol.
- `scorex.network.bindAddress` uses P2P port `9023` in the [v6.0.8 testnet profile](https://github.com/ergoplatform/ergo/blob/v6.0.8/src/main/resources/testnet.conf). The local [REST API](testnet-resources.md#port-reference) uses `9052`.
- `nodeName` assigns a visible name to your node for other participants in the P2P network.
- `knownPeers` is a list of bootstrap nodes that your node will connect to upon initialization.

### REST API Configuration

`scorex.restApi`
This section allows the setting of the node's REST API parameters.

- `apiKeyHash` is the hash of your API key. The API key protects the invocation of critical API methods.

**Note:** Ensure to secure the transmission of the API key as it is transmitted as plain text in the HTTP header and can be intercepted during network transit!

## Storage Rent Mempool Policy

`ergo.node.rejectStorageRentTxs = false` allows storage-rent claims to enter the testnet mempool. Mainnet defaults to `true`. The flag affects mempool admission and relay, while valid storage-rent claims remain valid in blocks. See [Node Configuration](conf-node.md).
