---
owner: docs
last_reviewed: 2026-12-26
source_repos:
  - repo: ergoplatform/eips
    branch: master
    paths:
      - eip-0015.md
source_of_truth:
  - https://github.com/ergoplatform/eips/blob/master/eip-0015.md
ia_status: directory
---

# SigmaUSD

SigmaUSD implements the [AgeUSD protocol](https://github.com/Emurgo/age-usd) on Ergo. A shared bank holds ERG. **SigUSD** targets one US dollar per token. **SigRSV** gives holders exposure to the ERG left after covering SigUSD liabilities. Neither token guarantees a return or an exit at a particular price.

## Project Profile

| Field | Details |
| --- | --- |
| Category | Stablecoin and reserve asset |
| Interface | [SigmaUSD](https://sigmausd.io/) |
| Contract reference | [EIP-15](https://github.com/ergoplatform/eips/blob/5cb67888f59683b1d4f3a382fa3dabe208088105/eip-0015.md), a proposal documenting the bank script |
| Risks | ERG price changes, oracle updates, reserve limits, fees and market liquidity |

## Key Resources

- [SigmaUSD interface source](https://github.com/anon-real/sigma-usd)
- [AgeUSD reference implementation](https://github.com/Emurgo/age-usd)
- [Worked examples](sigmausd/examples.md) covering both tokens and a reserve shortfall

## How does SigmaUSD work?

The bank mints tokens in exchange for ERG and redeems them for ERG. The [EIP-15 exchange rules](https://github.com/ergoplatform/eips/blob/5cb67888f59683b1d4f3a382fa3dabe208088105/eip-0015.md#L101-L148) use the oracle rate and the bank's **input** balances to price an exchange. They check the reserve ratio of the proposed **output**.

For a positive obligation, divide the bank's ERG balance by the ERG needed to cover all circulating SigUSD at the oracle rate. Multiply by 100 before integer division to get the whole percentage the script tests.

| Bank operation | Required output reserve ratio |
| --- | --- |
| Mint SigUSD | At least 400% |
| Redeem SigUSD | No ratio floor |
| Mint SigRSV | At most 800% after block 460,000 |
| Redeem SigRSV | At least 400% |

These are transaction constraints. Market movements can take the ratio outside this range. When the amount needed is zero, the script assigns the applicable maximum ratio. The script also requires a minimum bank output of 10,000,000 nanoERG and checks the oracle, receipt, token balances and other box conditions. Check the current contract before building a transaction.

## Common Questions

/// details | What happens if the reserve loses value?
     {type: question, open: false}

SigRSV holders absorb the reduction in equity first. If the bank cannot cover all SigUSD at the oracle rate, the nominal redemption price per raw SigUSD unit is capped at the available ERG divided by the number of circulating units. The fee reduces the payout further. See [Bob's redemption example](sigmausd/examples.md#sigmausd-stablecoin-simplified).
///

/// details | Where can I get SigUSD?
     {type: question, open: false}

The [SigmaUSD interface](https://sigmausd.io/) supports bank operations. A separate market trade can have a different price and fees. Check the token ID, amounts and destination in your wallet.
///

/// details | How does the reserve work?
     {type: question, open: false}

The bank records circulating SigUSD in R4 and SigRSV in R5. For a given rate, outstanding SigUSD determines how much of the reserve counts as liabilities, up to the bank balance. The rest is equity. New exchanges can change both the balance and the number of tokens sharing it.

![Diagram of the SigmaUSD reserve](sigmausd_overview.png)
///

/// details | Why might transactions fail?
     {type: question, open: false}

A competing exchange can spend the bank box on which your quote was based. The oracle box can also change, or the proposed exchange may fail a reserve constraint. Refresh the boxes and review a new quote before signing again.
///

/// details | Understanding fees
     {type: question, open: false}

The EIP-15 bank fee is **2%** of the absolute nominal exchange amount, rounded down to whole nanoERG. The fee stays in the bank. For a nominal amount of 5 ERG, a minter contributes 5.1 ERG and a redeemer receives 4.9 ERG.

A client may add its own charge. For example, the [AgeUSD reference client](https://github.com/Emurgo/age-usd/blob/e810b195c8a3356c5e04b05c4a107fd03d3383eb/ageusd-headless/src/parameters.rs#L19-L24) defines a 0.25% implementer fee and [calculates it separately](https://github.com/Emurgo/age-usd/blob/e810b195c8a3356c5e04b05c4a107fd03d3383eb/ageusd-headless/src/protocol.rs#L504-L514). Check the actual quote, network fee and any ERG reserved for other outputs.
///

/// details | How does SigmaUSD compare with other stablecoins?
     {type: question, open: false}

See [stablecoin designs](comparison.md) and [why use SigUSD](why-sigusd.md).
///

## Explore

/// details | Accessing SigUSD as a Developer
     {type: info, open: false}

See [the developer examples](sigusd-dev.md) for Mosaik and AppKit integrations.
///

/// details | Useful Links
     {type: info, open: false}

- [ERG/USD Explorer](https://explorer.ergoplatform.com/en/oracle-pool-state/ergusd)
- [ergo.watch](https://ergo.watch/sigmausd)
- [Bank script address](https://explorer.ergoplatform.com/en/addresses/MUbV38YgqHy7XbsoXWF5z7EZm524Ybdwe5p9WDrbhruZRtehkRPT92imXer2eTkjwPDfboa1pR3zb3deVKVq3H7Xt98qcTqLuSBSbHb7izzo5jphEpcnqyKJ2xhmpNPVvmtbdJNdvdopPrHHDBbAGGeW7XYTQwEeoRfosXzcDtiGgw97b2aqjTsNFmZk7khBEQywjYfmoDc9nUCJMZ3vbSspnYo3LarLe55mh2Np8MNJqUN9APA6XkhZCrTTDRZb1B4krgFY1sVMswg2ceqguZRvC9pqt3tUUxmSnB24N6dowfVJKhLXwHPbrkHViBv1AKAJTmEaQW2DN1fRmD9ypXxZk8GXmYtxTtrj3BiunQ4qzUCu1eGzxSREjpkFSi2ATLSSDqUwxtRz639sHM6Lav4axoJNPCHbY8pvuBKUxgnGRex8LEGM8DeEJwaJCaoy8dBw9Lz49nq5mSsXLeoC4xpTUmp47Bh7GAZtwkaNreCu74m9rcZ8Di4w1cmdsiK1NWuDh9pJ2Bv7u3EfcurHFVqCkT3P86JUbKnXeNxCypfrWsFuYNKYqmjsix82g9vWcGMmAcu5nagxD4iET86iE2tMMfZZ5vqZNvntQswJyQqv2Wc6MTh4jQx1q2qJZCQe4QdEK63meTGbZNNKMctHQbp3gRkZYNrBtxQyVtNLR8xEY8zGp85GeQKbb37vqLXxRpGiigAdMe3XZA4hhYPmAAU5hpSMYaRAjtvvMT3bNiHRACGrfjvSsEG9G2zY5in2YWz5X9zXQLGTYRsQ4uNFkYoQRCBdjNxGv6R58Xq74zCgt19TxYZ87gPWxkXpWwTaHogG1eps8WXt8QzwJ9rVx6Vu9a5GjtcGsQxHovWmYixgBU8X9fPNJ9UQhYyAWbjtRSuVBtDAmoV1gCBEPwnYVP5GCGhCocbwoYhZkZjFZy6ws4uxVLid3FxuvhWvQrVEDYp7WRvGXbNdCbcSXnbeTrPMey1WPaXX)
///

/// details | SigmaUSD Calculators
     {type: info, open: false}

- [Spreadsheet](https://docs.google.com/spreadsheets/d/1_lX0FrkIpNHmpMNKWrhhJpC93Wt5wco8oKlf-Wef9fw/edit?usp=sharing)
///

/// details | Related Articles
     {type: info, open: false}

- [Building Ergo: How the AgeUSD stablecoin works](https://old.ergoplatform.com/en/blog/2021-02-05-building-ergo-how-the-ageusd-stablecoin-works/)
- [AgeUSD Protocol: SigRSV and SigUSD](https://old.ergoplatform.com/en/blog/2021-07-30-ergos-ageusd-protocol-sigrsv-and-sigusd/)
- [SigmaUSD vs the competition.](https://curiaregiscrypto.medium.com/sigmausd-vs-the-competition-e70b23fe37a3)
- [SigmaUSD on Ergo - Privacy, Stability and Governance](https://curiaregiscrypto.medium.com/sigmausd-on-ergo-a36e0cdff743)
- [Risk and reward mechanism](https://upwindstrategy.medium.com/introduction-to-ergos-sigmausd-stablecoin-risk-and-reward-mechanism-18690b52d672)
///

/// details | Explainer Threads
     {type: info, open: false}

- [Noob tries to explain SigmaUSD/RSV (an attempt at an ELI5)](https://www.reddit.com/r/ergonauts/comments/nhjc1f/noob_tries_to_explain_sigmausdrsv_an_attempt_at/)
- [PSA: sigRSV is not a simple long position](https://www.reddit.com/r/ergonauts/comments/prxpag/psa_sigrsv_is_not_a_simple_long_position/)
///

/// details | SigmaUSD Videos
     {type: info, open: false}

- [Ergo Summit 2021 - The IOHK Perspective - Designing the AgeUSD StableCoin](https://youtu.be/zG-rxMCDIa0?t=9247)
- [Overview Video (with diagrams)](https://www.youtube.com/watch?v=O3hPEp3tzoU)
- [Youtube Playlist](https://www.youtube.com/playlist?list=PL8-KVrs6vXLSu_rLQV5-Pu8389_PLd06q)
- [Buying Guide](https://youtu.be/FR1NCJbzn7w)
- [Buying Guide2](https://www.youtube.com/watch?v=cJuKRfRrTG4)
///
