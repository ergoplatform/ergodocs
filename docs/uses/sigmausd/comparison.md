---
owner: docs
last_reviewed: '2026-12-26'
source_of_truth:
  - https://github.com/ergoplatform/eips/blob/5cb67888f59683b1d4f3a382fa3dabe208088105/eip-0015.md
ia_status: directory
---

## Other Stablecoins

Stablecoins differ in what backs them, how a holder redeems them and who bears losses. The examples below describe specific designs, including historical ones. They do not establish current liquidity, market value or eligibility to redeem.

## Direct Comparison

### MakerDAO and SigmaUSD { #advantages-over-makerdao }

Maker's [Liquidation 2.0 module](https://github.com/makerdao/dss/blob/fa4f6630afb0624d04a003e920b0d71a00331d98/src/dog.sol) can send collateral from an unsafe vault to auction. The [SigmaUSD bank](https://github.com/ergoplatform/eips/blob/5cb67888f59683b1d4f3a382fa3dabe208088105/eip-0015.md#L101-L148) pools ERG across users. It has no individual borrower vaults to liquidate. As coverage falls, SigRSV equity falls first. When ERG reserves are insufficient, SigUSD redemptions can return less than the target. See the [reserve calculations](./examples.md).

### TerraUSD and SigmaUSD { #advantages-over-ust }

The original TerraUSD (UST) mechanism let holders exchange UST for a dollar's worth of LUNA. UST [lost its peg in May 2022](https://www.bis.org/publications/aer-2022/future-monetary-system). SigmaUSD pays out of the ERG already in the bank. A visible balance lets users estimate coverage, but cannot prevent a shortfall or guarantee a market price.

## Overview

| Design | Example | What to check |
| --- | --- | --- |
| Fiat reserves | [USDC issuer disclosures](https://www.circle.com/transparency) | What assets back the token, who holds them and who can redeem directly? |
| Mixed backing | [Original FRAX v1](https://docs.frax.finance/frax-v1-original/original-design) | What fraction of a redemption was paid in collateral and what fraction in a second token? |
| Individual vaults | MakerDAO's liquidation module | How does the system sell collateral and cover bad debt? |
| Pooled ERG | [SigmaUSD](sigmausd.md) | What are the oracle price, available equity and output reserve ratio? |
| Algorithmic conversion | Historical TerraUSD | How did issuing the second asset affect its ability to absorb redemptions? |

## Notes

For related Ergo proposals and historical commentary, see [A Public Good Stablecoin](https://www.ergoforum.org/t/a-proposal-for-a-public-good-stablecoin/3432) and [SigmaUSD vs the competition](https://curiaregiscrypto.medium.com/sigmausd-vs-the-competition-e70b23fe37a3). Check the relevant contract and redemption terms before relying on a comparison.
