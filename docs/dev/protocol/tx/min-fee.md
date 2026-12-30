---
tags:
  - Fees
  - Transaction Fees
owner: docs
last_reviewed: '2026-12-29'
source_of_truth:
  - https://github.com/ergoplatform/ergo/blob/cf631e4c6abc6a50a559964272ee7e603cc2b12b/src/main/scala/org/ergoplatform/nodeView/mempool/ErgoMemPool.scala
  - https://github.com/ergoplatform/ergo/blob/cf631e4c6abc6a50a559964272ee7e603cc2b12b/ergo-core/src/main/scala/org/ergoplatform/utils/BoxUtils.scala
  - https://github.com/ergoplatform/ergo/blob/cf631e4c6abc6a50a559964272ee7e603cc2b12b/src/main/resources/application.conf
---

# Transaction Fees in Ergo

To pay a miner, include an explicit fee output in the [transaction](transactions.md). The node [adds the values of all outputs matching the fee script](https://github.com/ergoplatform/ergo/blob/cf631e4c6abc6a50a559964272ee7e603cc2b12b/src/main/scala/org/ergoplatform/nodeView/mempool/ErgoMemPool.scala#L448-L453). Simply leaving some input ERG unaccounted for violates value conservation.

## Minimum Values

Three separate settings affect a payment. These values come from the Ergo node v6.0.9 source.

| Setting | Default | Where it applies |
| --- | --- | --- |
| [`minValuePerByte`](https://github.com/ergoplatform/ergo/blob/cf631e4c6abc6a50a559964272ee7e603cc2b12b/ergo-core/src/main/scala/org/ergoplatform/settings/Parameters.scala#L309-L312) | 360 nanoERG per byte | Consensus check on **each** output box, using the current parameter |
| [`ergo.node.minimalFeeAmount`](https://github.com/ergoplatform/ergo/blob/cf631e4c6abc6a50a559964272ee7e603cc2b12b/src/main/resources/application.conf#L85-L95) | 1,000,000 nanoERG (0.001 ERG) | Local mempool admission for the **whole transaction** |
| [`ergo.wallet.defaultTransactionFee`](https://github.com/ergoplatform/ergo/blob/cf631e4c6abc6a50a559964272ee7e603cc2b12b/src/main/resources/application.conf#L325-L330) | 1,000,000 nanoERG (0.001 ERG) | Node wallet default for operations that supply a fee automatically |

For a 200-byte box at 360 nanoERG per byte, the [minimum box value](https://github.com/ergoplatform/ergo/blob/cf631e4c6abc6a50a559964272ee7e603cc2b12b/ergo-core/src/main/scala/org/ergoplatform/utils/BoxUtils.scala#L38-L42) is 72,000 nanoERG (0.000072 ERG). This amount stays in the box. The [validation rule](https://github.com/ergoplatform/ergo/blob/cf631e4c6abc6a50a559964272ee7e603cc2b12b/ergo-core/src/main/scala/org/ergoplatform/modifiers/mempool/ErgoTransaction.scala#L172-L192) applies to change and fee boxes too. Larger scripts, tokens or registers can increase the serialized size.

A miner vote can change the [per-byte parameter](governance.md). Consensus sets no minimum transaction fee. Each node operator controls their own [mempool admission threshold](https://github.com/ergoplatform/ergo/blob/cf631e4c6abc6a50a559964272ee7e603cc2b12b/src/main/scala/org/ergoplatform/nodeView/mempool/ErgoMemPool.scala#L360-L370). A transaction can satisfy the box rules and still be rejected by a node for paying too little.

## Miner Transaction Prioritization

The [node configuration](https://github.com/ergoplatform/ergo/blob/cf631e4c6abc6a50a559964272ee7e603cc2b12b/src/main/scala/org/ergoplatform/settings/NodeConfigurationSettings.scala#L108-L115) selects a local sorting policy. With the default `mempoolSorting = "random"`, the node chooses one of the two strategies when it reads the configuration. It then ranks transactions by [fee relative to serialized size or execution cost](https://github.com/ergoplatform/ergo/blob/cf631e4c6abc6a50a559964272ee7e603cc2b12b/src/main/scala/org/ergoplatform/nodeView/mempool/ErgoMemPool.scala#L185-L192).

- `bySize` uses fee per byte.
- `byExecutionCost` uses fee per cost unit, with an estimate when the cost is unavailable.

## Fee Collection

The [standard fee script](https://github.com/ergoplatform/sigmastate-interpreter/blob/v6.0.10/interpreter/shared/src/main/scala/org/ergoplatform/ErgoTreePredef.scala#L49-L69) requires the collecting transaction to create a single reward output for the block's miner, with the current creation height. The [720-block delay](https://github.com/ergoplatform/ergo/blob/cf631e4c6abc6a50a559964272ee7e603cc2b12b/src/main/resources/application.conf#L208-L212) applies to spending that reward output. The miner can collect the fees in the block that includes the payment.

## Determining Appropriate Fees

For a simple payment with a 2 ERG input, a 1.5 ERG recipient output and a 0.001 ERG fee output, change is **0.499 ERG**. The three outputs together account for 2 ERG. Check each final box against the current minimum, including any token change.

Use your wallet's fee estimate and the target node's policy. Some [wallet API methods](transaction-lifecycle.md) require an explicit fee. Increasing the fee cannot fix a box below its minimum value.

## Confirmation Levels and Security

Mempool acceptance does not guarantee inclusion. After inclusion, track the transaction on the best chain. [How long to wait](transaction-lifecycle.md#43-how-long-to-wait) depends on the value of the payment.

## Related

### Babel Fees

[Babel fees](babel-fees.md) let a user exchange tokens for ERG within the payment transaction. The fee output still pays the miner in ERG.

### ErgoMixer

See the [ErgoMixer discussion](https://www.ergoforum.org/t/ergomixer-zerojoin-mixer-for-erg-and-tokens/318/10) for historical context on application-specific fee management.
