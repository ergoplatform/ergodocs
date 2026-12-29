---
tags:
  - Mew Finance
  - DEX
  - Asset Trading
  - dApp
owner: docs
last_reviewed: 2026-12-29
source_repos:
  - repo: AcoSmrkas/mewfinance-ui
    branch: master
    paths:
      - README.md
      - src/lib/components/tokenomics/Tokenomics.svelte
  - repo: AcoSmrkas/mew-smart-contracts
    branch: main
    paths:
      - README.md
      - contracts/fund/pledge.es
      - contracts/lend/lend.es
      - contracts/mart/offer.es
      - contracts/dex/pool-n2t.es
  - repo: AcoSmrkas/mew-prediction
    branch: main
    paths:
      - README.md
  - repo: AcoSmrkas/mew-lock
    branch: main
    paths:
      - README.md
source_of_truth:
  - https://mewfinance.com/
  - https://github.com/AcoSmrkas/mewfinance-ui
  - https://github.com/AcoSmrkas/mew-smart-contracts
  - https://github.com/AcoSmrkas/mew-sdk
  - https://dex.mewfinance.com/
---

# Mew Finance

## Overview

[Mew Finance](https://mewfinance.com/) is a collection of Ergo applications for swaps, lending, token trading and crowdfunding. The apps build transactions for a connected wallet to sign. Check the assets, amounts, fees and destination boxes before signing.

## Project Profile

| Field | Details |
| --- | --- |
| Status | Active ecosystem project. |
| Category | DEX, marketplace, community DeFi tools. |
| Links | [Website](https://mewfinance.com/), [Telegram](https://t.me/MewFinance), [X](https://x.com/Mew_Finance). |
| Source | [Contract sources and deployment records](https://github.com/AcoSmrkas/mew-smart-contracts). |
| Caveats | Different versions of the same product can have unspent boxes. Match the box to its contract version before building a transaction. |

<a id="future-developments-as-of-early-2025"></a>

## Products and Services

* **Mew DEX.** [Swap tokens or manage liquidity](https://dex.mewfinance.com/) on Ergo.
* **Mew Mart.** A listing sets the price for an asset. An [Offer v2](https://github.com/AcoSmrkas/mew-smart-contracts/blob/c0c0155b54b5e8e1ec9d495081fa2a3f9dcf43f1/contracts/mart/offer.es) works in the other direction. The buyer locks ERG or tokens and specifies the exact amount of a token they want to receive.
* **Mew Lend.** A borrower posts collateral against a loan offer. In [Lend v2](https://github.com/AcoSmrkas/mew-smart-contracts/blob/c0c0155b54b5e8e1ec9d495081fa2a3f9dcf43f1/contracts/lend/lend.es#L38-L52), the repayment window includes the block at `creationHeight + duration`. After that height the lender can [claim the collateral](https://github.com/AcoSmrkas/mew-smart-contracts/blob/c0c0155b54b5e8e1ec9d495081fa2a3f9dcf43f1/contracts/lend/lend.es#L184-L224).
* **Mew Fund.** All-or-nothing [crowdfunding](#mew-fund-pledges) in ERG or a campaign token.
* **Mew Lock.** A [time lock](https://github.com/AcoSmrkas/mew-smart-contracts/blob/c0c0155b54b5e8e1ec9d495081fa2a3f9dcf43f1/contracts/mew-lock/lock.es) restricts when the owner can spend the locked assets.

<a id="liquidity"></a>

### Mew DEX liquidity and orders

In [Mew DEX](https://dex.mewfinance.com/), **Zap-In** takes a single asset and swaps part of it to deposit both assets. Check the swap quote as well as the deposit amounts. A full-range pool and a concentrated position expose different choices. For a concentrated position, check the lower and upper price bounds and the assets you may hold if the price leaves that range.

For a [LithosDex V2](lithos.md#lithosdex-v2) order, check which execution mode the quote uses. The protected and public paths have different fees and settlement rules.

<a id="recent-updates"></a>

## Published Contract Sources

The [smart-contract repository](https://github.com/AcoSmrkas/mew-smart-contracts) publishes individual ErgoScript sources, deployed addresses and compiler settings in `deployed.json`, and verification commands for recompiling each source and comparing its bytes with the published deployment. It distinguishes current Mart/Lend versions from legacy contracts and includes MEOW staking and Lithos Lock campaign/position contracts.

For Mew Fund, [`npm run verify`](https://github.com/AcoSmrkas/mew-smart-contracts/blob/c0c0155b54b5e8e1ec9d495081fa2a3f9dcf43f1/scripts/verify.mjs#L114-L134) compares the compiler and template outputs with the trees and addresses of three example campaigns. To check a particular campaign, use its actual settings.

The repository lists Mew V2 full-range pools for ERG/token and token/token trades. A V2 swap order names a single pool and sets the minimum the trader will accept. MewPayments v2 instead fixes the amount due for each accepted asset. For names, use Registrar V6 and Name Record V3 when checking new registrations, renewal or release after expiry. Older records have separate sources under `legacy/`.

The [Mew SDK](https://github.com/AcoSmrkas/mew-sdk/blob/6fa13db7c7b8b8776990a2398f14a08e58d5c137/README.md#L1-L13) works with boxes, transactions and heights supplied by the caller. Use `@mewfinance/sdk/dex/rules` to inspect Mew V2 pool and order data without loading the wallet transaction builders. Preserve raw amounts as `bigint`.

Existing boxes remain governed by the contract version at their address. Read the matching current or legacy source before relying on fees, cancellation, lending, tier staking, or lock terms. A match between source and address gives no assurance of an independent security audit or future returns.

### Mew Fund pledges

Each contribution creates a separate box. The [campaign settings](https://github.com/AcoSmrkas/mew-smart-contracts/blob/c0c0155b54b5e8e1ec9d495081fa2a3f9dcf43f1/contracts/fund/README.md#campaign-settings) determine the address, asset, goal, fees and payout deadlines. The [pledge script](https://github.com/AcoSmrkas/mew-smart-contracts/blob/c0c0155b54b5e8e1ec9d495081fa2a3f9dcf43f1/contracts/fund/pledge.es#L44-L79) checks the block height when a box is spent.

- Through the campaign end plus 720 blocks (`_soloEnd`), only the creator can authorize a payout. The pledges spent together must reach the goal and the transaction must pay the creator and fee address as the contract specifies.
- After `_soloEnd` through the end plus 2,160 blocks (`_payoutEnd`), anyone can submit a payout under the same payment rules.
- After `_payoutEnd`, a backer can reclaim an unspent pledge by satisfying the proposition stored in its `R4`. A refund requires a transaction.

<a id="mew-tier-system"></a>

## MEOW Tier System

The [tier page](https://github.com/AcoSmrkas/mewfinance-ui/blob/b2036f184edaa2fb1ffc85c08ae7db36d4dcea14/src/lib/components/tokenomics/Tokenomics.svelte#L164-L177) lists service fee discounts and quarterly rewards. Its [eligibility rules](https://github.com/AcoSmrkas/mewfinance-ui/blob/b2036f184edaa2fb1ffc85c08ae7db36d4dcea14/src/lib/components/tokenomics/Tokenomics.svelte#L37-L45) require an active tier of 4 or higher for the full quarter. For Tier 6, the MEOW Kitty NFT must also stay at the address for the full quarter. The [staking contract](https://github.com/AcoSmrkas/mew-smart-contracts/blob/c0c0155b54b5e8e1ec9d495081fa2a3f9dcf43f1/contracts/meow-staking/stake.es) checks the depositor's signature and token ID. It does not calculate a quarterly payout.

<a id="financial-highlights-q4-2024"></a>

Check pool fees separately from platform discounts. For example, a [Mew V2 ERG/token pool](https://github.com/AcoSmrkas/mew-smart-contracts/blob/c0c0155b54b5e8e1ec9d495081fa2a3f9dcf43f1/contracts/dex/pool-n2t.es#L6-L17) with `R4 = 9970` applies a 0.3% liquidity provider fee. A zero service fee does not make that swap free.

<a id="partnerships"></a>

## Community Links

The [project's links](https://github.com/AcoSmrkas/mewfinance-ui/blob/b2036f184edaa2fb1ffc85c08ae7db36d4dcea14/src/lib/components/nav/Footer.svelte#L8-L11) include [Telegram](https://t.me/MewFinance), [Ergo Discord](https://discord.com/invite/ergo-platform-668903786361651200) and [X](https://x.com/Mew_Finance).
