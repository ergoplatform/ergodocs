---
tags:
  - Storage Rent
  - Demurrage
  - Mining
  - Economics
owner: docs
last_reviewed: 2026-12-26
source_repos:
  - repo: ergoplatform/eips
    branch: master
    paths:
      - eip-0039.md
source_of_truth:
  - https://github.com/ergoplatform/eips/tree/master/eip-0039.md
---

# Ergo's Demurrage (aka Storage Rent)

Storage rent, also called demurrage, allows an eligible [box](box.md) to be spent under the network's rent rules. Eligibility depends on the age of each box. A recent payment from a wallet leaves any unspent boxes in that wallet at their original age.

## Key Features

- The [rent rule](https://github.com/ergoplatform/ergo/blob/cf631e4c6abc6a50a559964272ee7e603cc2b12b/ergo-wallet/src/main/scala/org/ergoplatform/wallet/interpreter/ErgoInterpreter.scala#L72-L87) applies when the difference between the current block height and the box's declared creation height reaches **1,051,200 blocks**.
- Reaching that age makes the box eligible for collection. It does not make the balance disappear automatically.
- A miner can include a rent collection transaction in a block. The owner can still spend the box normally as long as it remains unspent and the original spending conditions are met.

## Understanding *'Demurrage'*

The rent charge depends on the serialized size of the box and the storage fee factor. Different boxes in one wallet can have different charges. See [storage rent fees](rent-fees.md) for the calculation and an example.

## What About Tokens, NFTs, etc?

If a box holds more ERG than the calculated rent, a rent collection must preserve its tokens in a replacement box. If the value is equal to or below the charge, collection can consume the whole box, including [tokens and NFTs](rent-tokens.md). ERG held in other boxes does not count towards this comparison.

## How to Check the Age of Your Boxes?

Look up each unspent box's `creationHeight` in your wallet, node or explorer. Add 1,051,200 to get its first rent-eligible height. Compare that with the current chain height. For example, a box created at height 900,000 becomes eligible at height **1,951,200**.

[TokenJay](token-jay.md) also provides a [box consolidation tool](https://tokenjay.app/app/#boxconsolidation). Check the selected inputs and change outputs before signing.

## How to consolidate a wallet

1. Use your wallet’s consolidation tool to select the old boxes you want to spend.
2. Check the transaction before signing. The new boxes should return the ERG and tokens to addresses you control, less the transaction fee.
3. After confirmation, verify that the selected boxes were spent and check the creation height of the new boxes. Boxes left out of the transaction retain their original age.

See [Ergo’s storage rent explainer](https://ergoplatform.org/en/blog/2022-02-18-ergo-explainer-storage-rent/) for how spending a box affects its age.

## Additional Resources

- [HF-4.0 Reduce storage rent period #1144](https://github.com/ergoplatform/ergo/issues/1144) - Rejected
- [EIP-0045 Redistribution contracts for Storage Rent Fees #93](https://github.com/ergoplatform/eips/pull/93)
- [EIP-39 Monotonic box creation height rule](https://github.com/ergoplatform/eips/blob/master/eip-0039.md)
- [EIP-33: Token burning during rent collection #68](https://github.com/ergoplatform/eips/pull/68)
- [Demurrage details (ergoforum)](https://www.ergoforum.org/t/storage-rent-details/256).
