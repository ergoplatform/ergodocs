---
tags:
  - Snapshots
  - nipopows
owner: docs
last_reviewed: 2026-07-02
source_of_truth:
  - https://github.com/ergoplatform/ergo/pull/2337
---

# Pruned Full-Node Mode

A pruned UTXO node can synchronize headers with [NiPoPoWs](nipopows.md), load a UTXO snapshot and validate later blocks. This avoids replaying the full history. Sync time depends on peer availability, bandwidth and disk performance.

Use a fresh data directory. The [reference client](https://github.com/ergoplatform/ergo/blob/v6.0.9/src/main/scala/org/ergoplatform/settings/ErgoSettingsReader.scala#L176-L204) rejects snapshot bootstrap with Digest state and rejects the extra index on pruned nodes.

## Getting Started

> **Wallet recovery** — The [v6.0.9 wallet service](https://github.com/ergoplatform/ergo/blob/v6.0.9/src/main/scala/org/ergoplatform/nodeView/wallet/ErgoWalletService.scala) rejects restoration when full blocks are pruned. Use an [unpruned node](wallet-setup.md#initializing-the-wallet-for-the-first-time) with the required history for recovery. The [snapshot wallet proposal](https://github.com/ergoplatform/ergo/pull/2337) closed without merging.

This example retains 5,040 full blocks, about one week at the target interval. Change `blocksToKeep` to suit your history requirements. The setting does not cap the size of the UTXO set.

```conf
ergo {
    node {
        stateType = "utxo"
        blocksToKeep = 5040
        mining = false

        utxo {
           utxoBootstrap = true
           storingUtxoSnapshots = 0
        }
        nipopow {
           nipopowBootstrap = true
           p2pNipopows = 2
        }
    }
}

scorex {
    restApi {
        bindAddress = "127.0.0.1:9053"
        apiKeyHash = "REPLACE_WITH_YOUR_API_KEY_HASH"
    }
}
```

Replace `REPLACE_WITH_YOUR_API_KEY_HASH` with a [locally generated API key hash](conf.md#rest-api-settings) before starting the node.

**Note on Progress Reporting:** Currently, the node may not provide detailed progress updates specifically during the *download phase* of the UTXO snapshot itself when `utxoBootstrap = true`. Synchronization progress for headers and subsequent blocks is typically visible via the node panel (`/panel`) or logs, but the snapshot download phase might appear as a period of inactivity before regular block processing resumes.

## Technical Details

The UTXO set authentication uses an AVL+ tree, outlined in [this research paper](https://eprint.iacr.org/2016/994) and available in the [Scrypto framework](https://github.com/ergoplatform/scrypto). [This research paper](https://eprint.iacr.org/2018/129) indicates that this method can be as secure as processing all blocks under certain statistical assumptions.

For more information see the [Technical Details](pruned-impl.md).
