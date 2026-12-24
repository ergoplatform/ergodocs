---
tags:
  - Node
  - Architecture
  - Technical
owner: docs
---

# Node Architecture

The [reference node](https://github.com/ergoplatform/ergo/blob/v6.0.8/src/main/scala/org/ergoplatform/ErgoApp.scala) connects to peers, validates blocks and transactions, and exposes a local REST API. If the panel reports different heights, check which part of the node each height describes.

## What the node tracks

The [node view holder](https://github.com/ergoplatform/ergo/blob/v6.0.8/src/main/scala/org/ergoplatform/nodeView/ErgoNodeViewHolder.scala) coordinates four components.

| Component | What it tracks | Where to look |
| --- | --- | --- |
| History | Headers, block sections and the selected chain. Headers can arrive ahead of complete blocks. | Compare `headersHeight` and `fullHeight` in `GET /info` during [synchronization](synchronisation.md). |
| State | The unspent boxes after applying the selected blocks, or their authenticated digest in Digest mode. | Choose a [node mode](modes.md) based on validation, storage and lookup needs. |
| Wallet | Keys and boxes relevant to the wallet's scans. A wallet rescan can lag behind the chain. | Check `walletHeight` using [`GET /wallet/status`](wallet-setup.md). |
| Mempool | This node's pending transactions. Peers can have different sets of pending transactions. | [Check a transaction](transaction-lifecycle.md#42-monitor) before treating it as confirmed. |

## From a peer to a query

1. The network layer exchanges chain information with [peers](peer-management.md) and requests missing headers and block sections.
2. The node validates the blocks it applies, updates its state and reconciles pending transactions. Keeping every old block body is a separate [retention setting](conf-node.md#blocks-to-keep).
3. The [REST API](swagger.md) reads the node's local view. A UTXO node can answer a current unspent-box lookup without a historical index.

The optional [extra index](indexed-node.md) supports historical transaction, box, address and token queries. It has its own progress indicator. Compare `indexedHeight` and `fullHeight` from `GET /blockchain/indexedHeight` before relying on indexed history.

## Choosing the right lookup

* To see whether a box is still unspent, query `GET /utxo/byId/{boxId}` on a synchronized UTXO node.
* To find the transaction that spent a historical box, inspect `spentTransactionId` in `GET /blockchain/box/byId/{boxId}` on a synchronized indexed node.
* To investigate a missing wallet payment, check the node's synchronization first, then the wallet's scan height and [rescan requirements](withdraw.md#step-3-checking-your-balance).
