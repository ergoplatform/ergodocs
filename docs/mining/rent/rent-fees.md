---
owner: docs
last_reviewed: 2026-12-26
source_repos:
  - repo: ergoplatform/ergo
    branch: master
    paths:
      - src/test/scala/org/ergoplatform/tools/FeeSimulator.scala
source_of_truth:
  - https://github.com/ergoplatform/ergo/tree/master/src/test/scala/org/ergoplatform/tools/FeeSimulator.scala
  - https://github.com/ergoplatform/eips/pull/105
  - https://github.com/ergoplatform/ergo/pull/2438
---

# Ergo Storage Rent Fees

An unspent box becomes eligible for storage rent when the current height minus its declared creation height reaches [1,051,200 blocks](https://github.com/ergoplatform/ergo/blob/c1a69f65df2228ce26b7d1c2360b472ef79fc55c/ergo-core/src/main/scala/org/ergoplatform/settings/Constants.scala#L26-L37), about four years at two minutes per block. Rent is collected by spending an eligible box. No calendar event deducts a fee from a wallet.

## Key Metrics

The [node's launch parameters](https://github.com/ergoplatform/ergo/blob/c1a69f65df2228ce26b7d1c2360b472ef79fc55c/ergo-core/src/main/scala/org/ergoplatform/settings/Parameters.scala#L296-L304) set the storage fee factor to 1,250,000 nanoERG per serialized byte. Use the actual box size and the network parameter applicable at collection time.

For example, at the launch value, a **105-byte** box incurs `105 × 1,250,000 = 131,250,000 nanoERG`, or **0.13125 ERG**. This is an illustrative size. Tokens, registers and scripts affect the size of each box.

## Connection to Transaction Fees

The [minimum output value](min-fee.md#minimum-values) is a separate rule. The launch value of `minValuePerByte` is 360 nanoERG. For the same 105 bytes this gives a minimum of **37,800 nanoERG**. A box can pass that check at creation and still contain too little ERG to cover rent years later.

[Parameter votes](governance.md) can adjust the two values independently. For example, an increase of one step takes the minimum output rate from 360 to 370 nanoERG **per byte**. The storage fee factor has its own step of 25,000 nanoERG per byte.

### Estimating rent per block

The node's [FeeSimulator](https://github.com/ergoplatform/ergo/blob/c1a69f65df2228ce26b7d1c2360b472ef79fc55c/src/test/scala/org/ergoplatform/tools/FeeSimulator.scala#L33-L55) models an illustrative set of 60,000,000 boxes. Suppose each box is 105 bytes, can cover a full period of rent and is collected once, with collection evenly spread over 1,051,200 blocks. The average would be:

```text
0.13125 ERG × 60,000,000 / 1,051,200 ≈ 7.49 ERG per block
```

Real boxes vary in size and age. Many are spent before they become eligible. Neither the number of boxes in this scenario nor the result is a measurement of network activity.

See also [A Systematic Approach to Cryptocurrency Fees](https://fc18.ifca.ai/bitcoin/papers/bitcoin18-final18.pdf).

## Storage Rent Fee Collection

The [v6.0.8 rent check](https://github.com/ergoplatform/ergo/blob/c1a69f65df2228ce26b7d1c2360b472ef79fc55c/ergo-wallet/src/main/scala/org/ergoplatform/wallet/interpreter/ErgoInterpreter.scala#L42-L55) compares the box value with the calculated charge.

- If the value **exceeds** the charge, the replacement must have the current height, preserve every register except R0 and R3, and retain at least the original value minus rent. A 1 ERG box in the example must retain at least 0.86875 ERG.
- If the value is **equal to or below** the charge, rent collection can consume the whole box. [Tokens and NFTs](rent-tokens.md) in it are at risk.

Other transaction rules still apply. See [rent collection and validation](rent-spending.md).

/// admonition | Open storage-rent repair proposal
    type: warning

[EIP-0048](https://github.com/ergoplatform/eips/pull/105) proposes two block-version-5-gated repairs: use 64-bit storage-fee arithmetic and allow expired EIP-27 reward boxes to satisfy the re-emission-token burn rule while being recreated. The [reference implementation](https://github.com/ergoplatform/ergo/pull/2438) is still a draft and changes no network behavior unless a later version vote activates it. Do not assume these proposed rules are active.
///

## Further Reading on Storage Rent Potential

If you're keen on diving deeper into Ergo's potential storage rent gains, here are some community-contributed resources:

- [Exploring Ergo's Storage Rent Potential: Part 1](https://www.reddit.com/r/ergonauts/comments/tyymax/tracking_storage_rent_potential/)
- [Unlocking the Secrets of Ergo's Storage Rent: Part 2](https://www.reddit.com/r/ergonauts/comments/xeke0b/discover_ergos_storage_rent_potential/)
- [A Continual Look at Ergo's Storage Rent Potential: Part 3](https://www.reddit.com/r/ergonauts/comments/13e8f8g/tracking_storage_rent_potential_3rd_ed/)
