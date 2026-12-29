---
tags:
  - Storage Rent
---

# Ergo's Storage Rent System

*(Back to: [Protocol Overview](protocol-overview.md))*

[Unspent outputs](eutxo.md), also called [boxes](box.md), become eligible for storage rent after 1,051,200 blocks, about four years. The [reference node](https://github.com/ergoplatform/ergo/blob/cf631e4c6abc6a50a559964272ee7e603cc2b12b/ergo-wallet/src/main/scala/org/ergoplatform/wallet/interpreter/ErgoInterpreter.scala#L72-L87) compares the spending height with each box's declared creation height. An eligible box stays in the UTXO set until someone spends it.

The [rent calculation](rent-fees.md) depends on the box's size and the storage fee factor. When the charge is at least the value of the box, a rent collection transaction can consume it entirely. This can put [tokens and NFTs](rent-tokens.md) at risk.

For a more in-depth understanding of Ergo's storage rent system, please refer to this [detailed guide](rent.md).

/// admonition | Guide
    type: tip

[How do I consolidate my wallet?](rent.md#how-to-consolidate-a-wallet)
///
