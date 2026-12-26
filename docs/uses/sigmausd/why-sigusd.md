---
owner: docs
last_reviewed: '2026-12-26'
source_of_truth:
  - https://github.com/ergoplatform/eips/blob/5cb67888f59683b1d4f3a382fa3dabe208088105/eip-0015.md
ia_status: directory
---

### What is a stablecoin?

A stablecoin targets a reference value. SigUSD targets one US dollar. Its bank pays redemptions in ERG, so the amount of ERG changes with the oracle rate. A market quote for SigUSD can also differ from the bank quote.

### Why?

Someone who prices goods in dollars may prefer to hold a dollar-targeting asset between selling goods and paying a bill. Whether SigUSD serves that purpose depends on the cost of entering and leaving the position and the amount of ERG available when they exit.

For example, suppose the oracle price stays at $1 per ERG, reserves are sufficient and the bank accepts both exchanges. Under the [EIP-15 fee rule](https://github.com/ergoplatform/eips/blob/5cb67888f59683b1d4f3a382fa3dabe208088105/eip-0015.md#L138-L146), minting 5 SigUSD costs 5.1 ERG. Redeeming the same tokens returns 4.9 ERG. The difference is **0.2 ERG**, before any client or network fees. The two fees apply to the nominal exchange amounts on their respective trades.

A fall in the ERG price can reduce reserve coverage. A later redemption may return less than the dollar target even before fees. See the [worked examples](./examples.md) for the effect on both SigUSD and SigRSV.
