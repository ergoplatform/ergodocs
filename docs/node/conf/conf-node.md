---
owner: docs
last_reviewed: 2026-12-28
source_repos:
  - repo: ergoplatform/ergo
    branch: master
    paths:
      - src/main/scala/org/ergoplatform/nodeView/history/extra/ExtraIndexer.scala
      - src/main/scala/org/ergoplatform/nodeView/history/extra/IndexedContractTemplate.scala
      - src/main/resources/application.conf
source_of_truth:
  - https://github.com/ergoplatform/ergo/tree/master/src/main/scala/org/ergoplatform/nodeView/history/extra/ExtraIndexer.scala
  - https://github.com/ergoplatform/ergo/pull/2442
  - https://github.com/ergoplatform/ergo/commit/cdf3061d25f9343fd45bd7a6c2be124158ff314a
  - https://github.com/ergoplatform/ergo/tree/master/src/main/scala/org/ergoplatform/nodeView/history/extra/IndexedContractTemplate.scala
  - https://github.com/ergoplatform/ergo/tree/master/src/main/resources/application.conf
---

# Node Configuration

The `ergo.node` configuration section specifies general settings for the node view holder regime. It includes parameters for state type, extra index, block and transaction verification, mining configuration, memory pool management, and more.

## State Type

```conf
stateType = "utxo"
```

The `stateType` setting sets the type of state the node maintains. Possible options are `utxo`, where the node keeps a full utxo set allowing it to validate arbitrary blocks and generate ADProofs, and `digest`, where the node only keeps the state root hash and validates transactions via ADProofs.

## Extra Index

```conf
ergo.node.extraIndex = false
ergo.cache.history.extraCacheSize = 1000
```

The `extraIndex` setting, if set to true, allows the node to store all transactions, boxes, addresses, and contract-template indexes used by indexed API routes. [`ergo.cache.history.extraCacheSize`](conf-cache.md#history) sets the number of recently used extra indexes kept in memory.

Contract-template indexing hashes `ErgoTree.template` under the current version context. If an older or unversioned tree cannot expose a template, the node logs the failure and falls back to hashing the full ErgoTree bytes so indexing can continue instead of failing the extra indexer.

Check the [extra index prerequisites](indexed-node.md#enable-the-index) before enabling this option. The node refuses to start with both block pruning and the extra index enabled.

Enable this for nodes serving dApps, explorers, Rosen watcher health checks, and any workload that needs `/blockchain/...` indexed routes. Leave it disabled for a simple validating node where lower disk and indexing overhead matter more than query features.

After enabling it, monitor [indexed height](indexed-node.md) separately from node sync height.

Current extra-index state tracks the indexed header ID as well as height. During a reorganisation, the indexer checks parent continuity, defers blocks that do not extend its recorded tip, rolls indexed data back to the branch point, and then resumes catch-up. A later full-block event also restarts catch-up if it was deferred, preventing the indexed height from remaining stalled after a temporary fork. Continue monitoring indexed height after reorgs; API availability alone does not prove the index has caught up.

## P2P Local Access

The current upstream `application.conf` uses `allowLocal` to control whether the node accepts site-local, link-local, and loopback P2P connections. Keep it `false` for normal public nodes; enable it only when you need local-only or private-network connectivity.

## Verify Transactions

```conf
verifyTransactions = true
```

If `verifyTransactions` is set to true, the node will download block transactions and verify them.

## Blocks to Keep

```conf
blocksToKeep = -1
```

The default `blocksToKeep = -1` keeps all block bodies. A positive value limits the retained suffix of full blocks, including transactions and ADProofs. Headers remain available for older blocks. A wallet cannot rescan block bodies that have been discarded.

## PoPoW Bootstrap

Use [`ergo.node.nipopow.nipopowBootstrap`](#nipopow-bootstrap) to bootstrap headers. On v6.0.9 it requires a configured genesis ID and either UTXO snapshot bootstrap or a nonnegative `blocksToKeep`. See the [settings checks](https://github.com/ergoplatform/ergo/blob/v6.0.9/src/main/scala/org/ergoplatform/settings/ErgoSettingsReader.scala).

## Mining

```conf
mining = false
maxTransactionCost = 1000000
maxTransactionSize = 98304 // 96 KiB
useExternalMiner = true
internalMinersCount = 1
internalMinerPollingInterval = 500ms
miningPubKeyHex = null
```

These are the [base defaults](https://github.com/ergoplatform/ergo/blob/v6.0.9/src/main/resources/application.conf). The [mainnet profile](https://github.com/ergoplatform/ergo/blob/v6.0.9/src/main/resources/mainnet.conf) overrides `maxTransactionCost` to `4900000` and [testnet](https://github.com/ergoplatform/ergo/blob/v6.0.9/src/main/resources/testnet.conf) sets it to `800000`.

These settings determine if you are mining through the node, the maximum transaction cost and size to propagate, whether to use an external miner, the number of internal miner threads to spawn, how frequently to ask for new block candidates, and a dedicated public key for mining rewards.

## Offline Generation

```conf
offlineGeneration = false
```

The base setting is `false`. The mainnet profile sets it to `true`. When `mining` and `offlineGeneration` are both enabled, [the node starts the miner immediately](https://github.com/ergoplatform/ergo/blob/v6.0.9/src/main/scala/org/ergoplatform/ErgoApp.scala).

## Keep Versions

```conf
keepVersions = 200
```

The `keepVersions` setting specifies the number of state snapshots diffs to keep, which defines the maximum rollback depth.

## Acceptable Chain Update Delay

```conf
acceptableChainUpdateDelay = 30m
```

The `acceptableChainUpdateDelay` setting is the acceptable difference between the current time and the timestamp of the latest chain update or best block. It helps to discover syncing issues.

## Memory Pool Configuration

The mempool settings define the maximum number of unconfirmed transactions the node will accept, the interval for re-checking a transaction in the memory pool, the mempool transaction sorting scheme, the number of transactions to rebroadcast at each epoch, and the minimum fee amount for transactions.

Current defaults include:

```conf
mempoolCapacity = 1000
mempoolCleanupDuration = 30s
mempoolSorting = "random"
rebroadcastCount = 3
minimalFeeAmount = 1000000
```

For public API nodes, mempool routes can become expensive under load. Put rate limits and request timeouts at the reverse proxy layer if exposing transaction or mempool queries beyond localhost.

## Blacklisted Transactions

```conf
blacklistedTransactions = []
```

The `blacklistedTransactions` setting is a list of hex-encoded identifiers of transactions banned from the memory pool.

## Header Chain Diff

```conf
headerChainDiff = 100
```

The node checks the latest header timestamp against `headerChainDiff × blockInterval`. At mainnet defaults this window is 100 × 2 minutes. Testnet uses 800 × 45 seconds. Check `fullHeight` separately to monitor block processing.

## Checkpoint

```conf
checkpoint = null
```

The optional `checkpoint` pairs a height with a trusted block header ID. While processing full blocks through that height (inclusive), the node skips each transaction's stateless and stateful validation, including script execution. In UTXO mode, it still applies state changes and checks the resulting root. In Digest mode, ADProofs must still be present and their digest must match the header; this does not guarantee full proof validation through the checkpoint height. The header at the checkpoint height must match the configured `blockId`. Leave `checkpoint = null` to validate transactions from genesis.

<a id="adproofs"></a>

## ADProofs Suffix Length

```conf
adProofsSuffixLength = 114688 // 112k
```

The `adProofsSuffixLength` setting specifies the length of the `ADProofs` suffix dumped during bootstrapping.

## UTXO Bootstrap

The [mainnet defaults](https://github.com/ergoplatform/ergo/blob/v6.0.9/src/main/resources/mainnet.conf) are nested under `ergo.node.utxo`.

```conf
ergo.node.utxo {
  utxoBootstrap = false
  storingUtxoSnapshots = 2
  p2pUtxoSnapshots = 2
}
```

Enable `utxoBootstrap` to start from a snapshot and apply subsequent full blocks. This requires UTXO state. [Digest nodes reject it at startup](https://github.com/ergoplatform/ergo/blob/v6.0.9/src/main/scala/org/ergoplatform/settings/ErgoSettingsReader.scala#L176-L178). `storingUtxoSnapshots` controls how many snapshots to save locally. Zero disables local snapshot storage. `p2pUtxoSnapshots` sets the required number of matching snapshot announcements before downloading.

## NiPoPoW Bootstrap

The mainnet defaults for header bootstrapping are independent of UTXO snapshot storage.

```conf
ergo.node.nipopow {
  nipopowBootstrap = false
  p2pNipopows = 2
}
```

`nipopowBootstrap` enables header synchronization using NiPoPoWs. `p2pNipopows` sets how many proofs the node compares. For [Digest mode](light-full-node.md), set `blocksToKeep` to a nonnegative value. A [pruned UTXO node](pruned-full-node.md) can also use snapshot bootstrap.

## Storage Rent Policy

`ergo.node.rejectStorageRentTxs` controls admission of storage-rent claim transactions to the mempool. It recognizes an empty spending proof together with context-extension variable `127`. The effective mainnet default is `true`; testnet and the base configuration default to `false`. This is relay/admission policy, not a change to whether a claim is valid in a block.

Reference-client [v6.0.9](https://github.com/ergoplatform/ergo/releases/tag/v6.0.9) can build rent claims directly into mining candidates. This example requires an [unpruned node](indexed-node.md#enable-the-index).

```conf
ergo.node.extraIndex = true
ergo.node.mining = true
ergo.node.storageRentCollection = true
ergo.chain.reemission.checkReemissionRules = true
ergo.wallet.checkEIP27 = true
```

On mainnet, the node requires `checkReemissionRules` for mining. Enable `checkEIP27` for the wallet to handle reward spends. Wait for the extra index to catch up, using `/blockchain/indexedHeight`. Collection is disabled by default and needs both mining and the extra index. A rent claim is placed before mempool transactions; a conflicting transaction that spends an eligible box can be invalidated from this node's mempool when a candidate is rebuilt, even if this miner never finds a block. Other nodes' mempools are unaffected.

`ergo.node.storageRentTokenWhitelist` preserves listed tokens when a claim fully consumes a box: they are carried to the miner's proceeds instead of burned. Use lowercase hexadecimal token IDs; uppercase IDs do not match the canonical comparison. See [Storage rent spending](rent-spending.md) for the validation rules.
