---
tags:
  - Node
  - Devnet
  - Configuration
owner: docs
last_reviewed: 2026-07-10
source_repos:
  - repo: ergoplatform/ergo
    branch: master
    paths:
      - src/main/resources/devnet.conf
source_of_truth:
  - https://github.com/ergoplatform/ergo/tree/master/src/main/resources/devnet.conf
  - https://github.com/ergoplatform/ergo/releases/tag/v6.5.0-RC3
---

# Ergo Node Devnet Configuration Documentation

This document describes the main sections and fields of the [Ergo node configuration file for the Development Network](https://raw.githubusercontent.com/ergoplatform/ergo/master/src/main/resources/devnet.conf). This configuration serves the need for protocol-breaking changes testing.

## Matrix DevNet RC

[Ergo Matrix 6.5.0 RC3](https://github.com/ergoplatform/ergo/releases/tag/v6.5.0-RC3) is a prerelease node build for a special testing devnet. It is not a mainnet node release. The release includes an example `devnet` configuration with 60-second blocks, short voting epochs, `offlineGeneration = true`, devnet magic bytes, a bootstrap peer for protocol-breaking change testing, and p2p-layer fixes since RC2.

## Ergo Configuration Section

### Network Type

`ergo.networkType = "devnet"`
This setting defines the network type. For development purposes, it's set to "devnet".

### Chain Configuration

`ergo.chain`
This section includes parameters related to the blockchain.

- `protocolVersion` sets the protocol version.
- The [v6.0.8 devnet configuration](https://github.com/ergoplatform/ergo/blob/v6.0.8/src/main/resources/devnet.conf#L13-L23) sets `ergo.chain.addressPrefix = 16`, the same prefix as testnet. [`NetworkType.DevNet`](https://github.com/ergoplatform/ergo/blob/v6.0.8/src/main/scala/org/ergoplatform/settings/NetworkType.scala#L44-L51) declares 32, but the [node address encoder](https://github.com/ergoplatform/ergo/blob/v6.0.8/src/main/scala/org/ergoplatform/settings/ErgoSettings.scala#L19) uses the configured chain prefix. Check the network before reusing any address.
- `initialDifficultyHex` sets the initial difficulty for the network.
- `epochLength` defines the length of an epoch in difficulty recalculation. A value of 1 means difficulty is recalculated every block.
- `blockInterval` is the desired time interval between blocks.
- `monetary.minerRewardDelay` sets the delay between when a block is mined and when the reward can be spent.
- `voting` contains parameters related to the voting mechanism, such as the length of a voting epoch, the number of epochs for soft-fork voting, and activation epochs for a soft-fork after acceptance.
- `genesisStateDigestHex` is the Base16 representation of the genesis state roothash.

### Wallet Configuration

`ergo.wallet.secretStorage.secretDir`
Sets the directory for the wallet's secret storage.

## Scorex Configuration Section

### Network Configuration

`scorex.network`
This section includes parameters related to the network settings.

- `magicBytes` is a unique identifier for the network protocol.
- `bindAddress` sets the IP address and port number where the node will accept incoming connections. By default, it listens on all available network adapters.
- `nodeName` assigns a visible name to your node for other participants in the P2P network.
- `knownPeers` is a list of bootstrap nodes that your node will connect to upon initialization.

### REST API Configuration

`scorex.restApi.apiKeyHash`
This parameter represents the hash of your API key. In `devnet.conf` it is set to the Blake2b256 hash of `hello` (`324dcf02…`), the same placeholder as the other shipped configs; change it before exposing the API. The API key protects the invocation of critical API methods.

**Note:** Even with a placeholder key for development, you must ensure to secure the transmission of the API key in a real-world scenario, as it is transmitted as plain text in the HTTP header and can be intercepted during network transit!
