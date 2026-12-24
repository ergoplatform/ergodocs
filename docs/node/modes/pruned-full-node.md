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

The [Ergo Protocol Reference Client 5.0.13](https://github.com/ergoplatform/ergo/releases/tag/v5.0.13) introduced a new feature: bootstrapping using a *verified UTXO set snapshot* and [NiPoPoWS](nipopows.md). This feature allows you to achieve full node security on a standard laptop within minutes, eliminating the need to check approximately 95% of the blockchain. This addresses the increasing demands for downloading, storing, and processing the entire blockchain.

This mode is akin to the *fast-sync* in Geth or Grothendieck and *warp-mode* in Parity, used by Ethereum protocol clients, but with more aggressive optimizations.

## Getting Started

> **Wallet recovery** — The [v6.0.8 wallet service](https://github.com/ergoplatform/ergo/blob/v6.0.8/src/main/scala/org/ergoplatform/nodeView/wallet/ErgoWalletService.scala) rejects restoration when full blocks are pruned. Use an [unpruned node](wallet-setup.md#initializing-the-wallet-for-the-first-time) with the required history for recovery. The [snapshot wallet proposal](https://github.com/ergoplatform/ergo/pull/2337) closed without merging.

Add the following `utxo` and `nipopow` sections to your node configuration to enable UTXO Set Snapshots.

```conf
ergo {
    node {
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
