---
owner: docs
last_reviewed: '2026-12-26'
source_of_truth:
  - https://github.com/ergoplatform/eips/blob/5cb67888f59683b1d4f3a382fa3dabe208088105/eip-0015.md
ia_status: directory
---

# SigmaUSD and SigmaRSV worked examples

Suppose the bank holds **40 ERG** with **20 SigUSD** and **1,000 SigRSV** in circulation. Each row below starts with those same balances. Changing the oracle price changes the dollar value of the bank. Only a transaction can change how many ERG the bank holds.

These examples follow the [EIP-15 bank script](https://github.com/ergoplatform/eips/blob/5cb67888f59683b1d4f3a382fa3dabe208088105/eip-0015.md#L101-L148). They exclude network and interface fees and assume the other box and transaction conditions are satisfied.

## SigmaRSV (Reservecoin) Simplified

### Overview

First calculate how many ERG would be needed to cover all SigUSD at the oracle rate. The bank recognises liabilities up to its actual balance. The remaining ERG are equity. The reserve ratio uses the **full amount needed** as the denominator, even if liabilities are capped.

| USD per ERG | ERG needed | Reserve ratio | Liabilities (ERG) | Equity (ERG) |
| --- | --- | --- | --- | --- |
| $4 | 5 | 800% | 5 | 35 |
| $2 | 10 | 400% | 10 | 30 |
| $1 | 20 | 200% | 20 | 20 |
| $0.25 | 80 | 50% | 40 | 0 |

Alice holds 100 of the 1,000 SigRSV. When equity is positive, the bank divides equity by the circulating SigRSV supply to calculate the nominal unit price, rounding down to whole nanoERG.

- **At $4**, Alice's nominal share is 3.5 ERG. After a 0.07 ERG bank fee she would receive 3.43 ERG. The bank retains 36.57 ERG. Its new ratio is 731% after integer division, so the redemption passes the 400% test.
- **At $2**, her nominal share is 3 ERG. Paying out 2.94 ERG after the fee would leave 37.06 ERG against 10 ERG needed, a ratio of 370% after integer division. The bank rejects this redemption.
- **At $0.25**, there is no remaining equity. The script uses a fallback nominal price of 1,000,000 nanoERG per SigRSV when equity or the circulating SigRSV supply is zero. The redemption ratio test still applies.

## SigmaUSD (Stablecoin) Simplified

Bob redeems **5 SigUSD** from the original bank in each scenario. The script divides the oracle's nanoERG per dollar by 100 to price one raw [SigUSD unit](https://api.ergoplatform.com/api/v1/tokens/03faf2cb329f2e90d6d23b58d91bbb6c046aa143261cc21f52fbe2824bfcbf04). Bob submits 500 units. [SigRSV](https://api.ergoplatform.com/api/v1/tokens/003bd19d0187117f130b62e1bcab0939929ff5c7709f843c5c4dd158949285d0) has zero decimal places.

| USD per ERG | Gross redemption (ERG) | Bank fee (ERG) | Bob receives (ERG) | Bank retains (ERG) |
| --- | --- | --- | --- | --- |
| $4 | 1.25 | 0.025 | 1.225 | 38.775 |
| $2 | 2.5 | 0.05 | 2.45 | 37.55 |
| $1 | 5 | 0.1 | 4.9 | 35.1 |
| $0.25 | 10 | 0.2 | 9.8 | 30.2 |

At $0.25 per ERG, the bank can cover only half the target value. Bob's 500 units represent one quarter of the 2,000 outstanding units, so the gross amount is one quarter of 40 ERG. The 400% floor does not apply to SigUSD redemption.

### Longterm framework of SigmaUSD

A price recovery, new deposits and other redemptions can all change the next quote. Recalculate from the current bank and oracle boxes before signing. See the [bank's exchange rules](sigmausd.md#how-does-sigmausd-work) for the other limits.
