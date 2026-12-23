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

> Important: You cannot restore an old wallet with a pruned node. The recommended approach is to create a new wallet and transfer funds to it.

May 2026 wallet-snapshot work proposed a narrower improvement for snapshot-bootstrapped nodes: after UTXO snapshot bootstrap, the wallet scans the UTXO set to rebuild confirmed wallet boxes and balances, then resumes normal block scanning after the snapshot height. Track [`ergoplatform/ergo#2337`](https://github.com/ergoplatform/ergo/pull/2337) for that implementation thread before relying on restored-wallet behavior in pruned / snapshot-based setups.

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
