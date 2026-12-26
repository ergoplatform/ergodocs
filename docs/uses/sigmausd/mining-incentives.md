---
owner: docs
last_reviewed: '2026-12-26'
source_of_truth:
  - https://github.com/ergoplatform/eips/blob/5cb67888f59683b1d4f3a382fa3dabe208088105/eip-0015.md
ia_status: directory
---

### Mining Incentives

A miner receives ERG but may have bills denominated in another currency. Converting some ERG to SigUSD can reduce exposure to moves in the dollar price of ERG between receiving a reward and paying an invoice. The miner still needs a way to pay the supplier.

### Key Points

- **Budget for the full exchange.** If a supplier only accepts fiat, include the cost and availability of converting the tokens or ERG to that currency. A bank redemption pays ERG.
- **Check the reserve ratio.** Under [EIP-15](https://github.com/ergoplatform/eips/blob/5cb67888f59683b1d4f3a382fa3dabe208088105/eip-0015.md#L108-L146), minting SigUSD requires the proposed bank output to retain at least 400% coverage. A later price drop can reduce coverage below that level. A severe shortfall reduces the redemption amount.
- **Distinguish SigRSV from SigUSD.** SigRSV participates in the residual equity of the bank. Fees add ERG to the bank, but a fall in equity can outweigh them. The bank can also reject a SigRSV redemption when it would leave too little coverage.

Mining rewards do not confer a special claim on the bank. See [worked examples](./examples.md) for the calculation and [why use SigUSD](why-sigusd.md) for the cost of a round trip.
