---
tags:
  - Data Model
owner: docs
last_reviewed: 2026-12-29
source_of_truth:
  - https://github.com/ergoplatform/ergo/blob/v6.0.9/ergo-wallet/src/main/scala/org/ergoplatform/wallet/boxes/DefaultBoxSelector.scala
  - https://github.com/ergoplatform/ergo/blob/v6.0.9/ergo-core/src/main/scala/org/ergoplatform/modifiers/mempool/ErgoTransaction.scala
---

<a id="understanding-model-transaction"></a>

# How a Wallet Spends Boxes and Returns Change

An Ergo wallet can show one balance even when the funds are spread across many [boxes](box.md). Each unspent transaction output (UTXO) is a box. A single address can receive many boxes, and generating a new address creates no box on the blockchain. A transaction must create an output that pays to that address.

## Where the tokens go

Suppose you want to send 31 ERG. Your wallet selects a box containing 50 ERG and 92,000 SigRSV. You want to keep all the SigRSV. Why does the transaction preview show those tokens moving?

A spending input consumes a whole box. The wallet creates a payment output, a [fee output](min-fee.md) and a change output that returns the remaining assets to you. Here the fee is 0.0011 ERG.

| Box | ERG | SigRSV |
| --- | ---: | ---: |
| Spending input | 50 | 92,000 |
| Recipient output | 31 | 0 |
| Fee output | 0.0011 | 0 |
| Your change output | 18.9989 | 92,000 |

Your balance falls by 31.0011 ERG. Your SigRSV balance is unchanged. The original box is spent and the change has a new box ID. Any boxes your wallet left unspent keep their IDs and contents.

## What to check before signing

1. Match the recipient's address and amounts against the payment you intended.
2. Check the fee and confirm that you control the change address. A wallet can use a different address for change.
3. Add up each token ID across the outputs. In this example all 92,000 SigRSV should return to you. A transaction can [burn tokens](burn.md), so seeing them in the inputs alone is insufficient.

## Summary

A wallet's selection policy determines which boxes it uses. The [reference wallet's selector](https://github.com/ergoplatform/ergo/blob/v6.0.9/ergo-wallet/src/main/scala/org/ergoplatform/wallet/boxes/DefaultBoxSelector.scala#L36-L106) considers both ERG and token requirements. It can [split change across several boxes](https://github.com/ergoplatform/ergo/blob/v6.0.9/ergo-wallet/src/main/scala/org/ergoplatform/wallet/boxes/DefaultBoxSelector.scala#L130-L159), each needing enough ERG to meet the [minimum box value](min-fee.md#minimum-values). A different selection can give the same payment a different list of inputs and change outputs.
