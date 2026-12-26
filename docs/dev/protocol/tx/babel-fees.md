---
owner: docs
last_reviewed: 2026-12-26
source_repos:
  - repo: ergoplatform/eips
    branch: master
    paths:
      - eip-0031.md
source_of_truth:
  - https://github.com/ergoplatform/eips/blob/master/eip-0031.md
  - https://tokenjay.app/babel.html
---

# Babel Fees

[Babel fees](https://github.com/ergoplatform/eips/blob/master/eip-0031.md) let you exchange tokens for ERG in the same transaction that spends them. The miner fee is still paid in ERG. A provider supplies that ERG by offering to buy a particular token. This can help when your wallet holds the token but has too little spare ERG to cover the fee.

For example, suppose a provider offers 100,000 nanoERG per raw token unit. Exchanging 11 units releases 1,100,000 nanoERG. That covers a fee of 1,100,000 nanoERG if the other outputs are already funded. You also need enough ERG for each new box, including any change.

/// details | How Babel Fees Work on Ergo
    {type: info, open: false}

1. A provider locks ERG in a box whose script specifies the token ID. Register R4 identifies the provider's withdrawal condition. R5 gives the price in nanoERG per raw token unit.
2. A wallet finds an unspent offer with a suitable price and enough ERG. The wallet includes it as an input alongside the user's boxes.
3. The swap recreates the offer with the same script, R4 and R5. R6 records the ID of the spent offer. The first token in the replacement must be the specified token. The swap can release at most the increase in token units multiplied by the price.
4. The transaction distributes ERG between the fee, payments and change. The user's remaining assets go to the intended outputs, including a change address controlled by the user.

A provider can also spend the offer using the withdrawal condition. If another transaction spends the box first, the wallet must find a fresh offer and recalculate the quote.

For background, see [the original Babel fees proposal](https://www.iog.io/news/babel-fees) and [the ErgoMix discussion](https://www.ergoforum.org/t/paying-fee-in-ergomix-in-primary-tokens/73).

///

## Providing Babel Fee Liquidity

Providing liquidity is an offer to **buy tokens with ERG at a fixed rate**. The tokens accumulate in the recreated box until the provider spends it. A trade can execute at the offered rate even after the market price moves. There is no guaranteed return.

Check the token ID, decimals, exchange rate, ERG budget and withdrawal condition before funding an offer. See the [wallet walkthrough](babel-howto.md#providing-babel-fee-liquidity) and [TokenJay's guide](https://tokenjay.app/babel.html).

## Developers

The [Fleet plugin](babel-fleet.md) builds the swap. The [implementation guide](babel-impl.md) demonstrates how to preview an unsigned transaction with a testnet wallet.
