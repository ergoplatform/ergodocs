---
tags:
  - Node
  - Devnet
  - Configuration
  - Testing
owner: docs
last_reviewed: 2026-09-23
source_repos:
  - repo: ergoplatform/ergo
    branch: master
    paths:
      - src/main/scala/org/ergoplatform/settings/NetworkType.scala
      - src/main/resources/devnet.conf
  - repo: arkadianet/ergo
    branch: main
    paths:
      - scripts/devnet-mixed/genesis.conf
source_of_truth:
  - https://github.com/ergoplatform/ergo/blob/master/src/main/scala/org/ergoplatform/settings/NetworkType.scala
  - https://github.com/arkadianet/ergo/blob/main/scripts/devnet-mixed/genesis.conf
---

# Fixed-Difficulty Devnet (devnet60)

Run a private network with the Scala node and the arkadianet Rust node on one machine. This configuration
uses 6.0 launch parameters and keeps the difficulty at 1 for short test runs. The first mined header has
version 1 because the candidate generator has no parent. Version 4 headers start at block 2.
For a single node with a wallet, see [Fork Your Own Chain](mine-your-own-chain.md).
For public compatibility testing, use [testnet](testnet.md).

## What devnet60 Is

`ergo.networkType = "devnet60"` selects a network type the node defines but ships no config file or CLI flag
for. The [node settings](https://github.com/ergoplatform/ergo/blob/v6.0.8/src/main/scala/org/ergoplatform/settings/ErgoSettings.scala#L35-L43)
select different launch parameters for `devnet60` and the supplied [`devnet.conf`](devnetconf.md).

| | `devnet` (`devnet.conf`) | `devnet60` (this page) |
|---|---|---|
| Launch parameters | block version 3 (5.0 rules) | block version 4 (6.0 rules) |
| Difficulty | starts at 1, adjusts every 16 blocks | starts at 1, with a 33,554,432-block adjustment epoch |
| Block interval | 100 ms | 20 s (block production is set by the miner's polling interval, below) |
| Rust interoperability | different launch parameters | matches the `arkadianet/ergo` mixed-node fixture (`network = "devnet"`) |

The test chain normally ends well before the first difficulty adjustment or voting epoch boundary.
The miner still needs a valid candidate and the node checks the resulting block.

## Configuration

Save as `devnet60.conf`. The `chain` section fixes the chain identity (several of its values already match
`application.conf` defaults and are stated for completeness); `node`, `wallet` and `scorex` are one node's
local settings.

```conf
ergo {
  directory = "./devnet60-A"
  networkType = "devnet60"

  chain {
    protocolVersion = 4
    addressPrefix = 16
    initialDifficultyHex = "01"
    epochLength = 33554432          # 2^25 blocks between difficulty adjustments
    blockInterval = 20s
    # Root hash of the genesis UTXO state. It depends on the genesis boxes (the emission box script
    # embeds monetary.minerRewardDelay): change the monetary settings, and derive it again (see below).
    genesisStateDigestHex = "cb63aa99a3060f341781d8662b58bf18b9ad258db4fe88d09f8f71cb668cad4502"
    monetary.minerRewardDelay = 720
    voting {
      votingLength = 33554432
      softForkEpochs = 32
      activationEpochs = 32
      version2ActivationHeight = 2147483647   # the historical v2 hard fork never fires, as on testnet
      version2ActivationDifficultyHex = "20"
    }
    reemission {
      checkReemissionRules = false
      activationHeight = 100000001
    }
  }

  node {
    stateType = "utxo"
    verifyTransactions = true
    blocksToKeep = -1
    mining = true                       # the miner; set false on followers
    offlineGeneration = true            # mine with no peers (the first node has none)
    useExternalMiner = false
    internalMinerPollingInterval = 2s   # about one block per poll at difficulty 1: this sets the block rate
  }

  wallet {
    # The node's public test mnemonic (application.conf): gives the internal miner a key without a wallet
    # initialised through the API. Any funds on this chain are worthless; never use it elsewhere.
    testMnemonic = "ozone drill grab fiber curtain grace pudding thank cruise elder eight picnic"
    testKeysQty = 5
  }
}

scorex {
  network {
    magicBytes = [7, 7, 7, 7]           # the magic arkadianet's devnet uses; a second network on the same host takes another value on all its nodes
    bindAddress = "127.0.0.1:9030"
    # no declaredAddress on a loopback setup (see "A Second Node")
    nodeName = "devnet60-A"
    knownPeers = []                     # followers: ["127.0.0.1:9030"]
    allowLocal = true                   # required on a node that dials 127.0.0.1 (knownPeers); inbound loopback is accepted regardless
  }
  restApi {
    bindAddress = "127.0.0.1:9052"
    apiKeyHash = "REPLACE_WITH_YOUR_API_KEY_HASH"
  }
}
```

Replace `REPLACE_WITH_YOUR_API_KEY_HASH` with a [locally generated API key hash](conf.md#rest-api-settings) before starting the node.

Run these commands from the directory containing the config and JAR. Create a separate data directory for
this node. Both listeners bind to loopback for the single-machine setup. Start with **no network flag**.
The `--devnet` flag selects a different network and conflicts with the file. There is no `--devnet60` flag.

```bash
mkdir -p ./devnet60-A
java -Xmx1g -jar ergo-6.0.6.jar -c devnet60.conf
```

The log says `Running without network config`; that is expected, the file carries the whole identity. Blocks
appear at the polling interval: `curl -s 127.0.0.1:9052/info | jq .fullHeight`.

## A Second Node

Copy the file to `devnet60-B.conf`. Give the follower its own data directory, node name and ports.
Keep the same chain settings and magic bytes. Remove the miner's `wallet` section from the copy.

| Setting | Follower value |
| --- | --- |
| `ergo.directory` | `"./devnet60-B"` |
| `ergo.node.mining` and `ergo.node.offlineGeneration` | `false` |
| `scorex.network.nodeName` | `"devnet60-B"` |
| `scorex.network.bindAddress` | `"127.0.0.1:9031"` |
| `scorex.restApi.bindAddress` | `"127.0.0.1:9054"` |
| `scorex.network.knownPeers` | `["127.0.0.1:9030"]` |
| `scorex.network.allowLocal` | `true` |

```bash
mkdir -p ./devnet60-B
java -Xmx1g -jar ergo-6.0.6.jar -c devnet60-B.conf
```

Leave `declaredAddress` unset for this loopback setup. The [network controller](https://github.com/ergoplatform/ergo/blob/v6.0.8/src/main/scala/scorex/core/network/NetworkController.scala#L521-L532)
prefers a peer's local address when available. With only a declared address matching the node's external IP,
it tries a UPnP lookup, which can leave it without a destination. Check `/peers/connected` on both nodes for
the other node's name. After sync, compare `stateRoot` in `/info` at the same `fullHeight`.

If the nodes do not stay connected, check `magicBytes` on both sides. When the handshake includes a
session ID with a different network magic, the [Scala node closes the connection and removes that peer](https://github.com/ergoplatform/ergo/blob/v6.0.8/src/main/scala/scorex/core/network/NetworkController.scala#L447-L459).
Correct the settings and restart the affected nodes.

## The Genesis Digest

`genesisStateDigestHex` is the root hash of the genesis UTXO set: the emission box (whose script embeds
`monetary.minerRewardDelay` and the emission schedule), the no-premine box and the foundation box. A UTXO node
computes it at first start, logs `Genesis UTXO state generated with hex digest <value>`, and, if the configured
value differs, fails an assertion: the node view holder never starts, the REST API reports no height, and the
process has to be stopped by hand (a digest-mode node trusts the configured value).
To derive it for other monetary settings: start once with any value, read that log line, put the value in the
file and start again. The value above is the one for `minerRewardDelay = 720` (it is also `devnet.conf`'s and
`testnet.conf`'s, which share these genesis boxes).

## The arkadianet Rust Node on the Same Chain

The [arkadianet/ergo](rust-node.md) v0.8.0 mixed-node example pairs a [Scala configuration](https://github.com/arkadianet/ergo/blob/v0.8.0/scripts/devnet-mixed/genesis.conf)
with a [Rust configuration](https://github.com/arkadianet/ergo/blob/v0.8.0/scripts/devnet-mixed/rust-node.toml).
Its Rust node expects the Scala peer on port `19530`. To follow node A on this page, keep
`network = "devnet"` and set `known = ["127.0.0.1:9030"]` and `allow_local = true` in the existing
`[peers]` section. The Rust node can follow without mining. The example also enables the mining API
under `[mining]` for an external miner using `GET /mining/candidate` and `POST /mining/solution`.

## Operator Notes

- `addressPrefix = 16` (testnet's) keeps addresses distinct from mainnet.
- `internalMinerPollingInterval` is the throttle. At difficulty 1 the miner solves on the first attempt, so
  the interval, not `blockInterval`, sets how fast the chain grows. 500 ms is fine for one miner; with several
  miners on one machine, 1 s or more avoids constant sibling forks.
- The wallet section above is for the miner only. Followers need no wallet.
- The explicit data directories above keep both nodes separate from the default `.ergo` directory and from any existing `DATADIR`.
