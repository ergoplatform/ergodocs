---
tags:
  - Mew Finance
  - DEX
  - Asset Trading
  - dApp
owner: docs
last_reviewed: 2026-12-28
source_repos:
  - repo: AcoSmrkas/mewfinance-ui
    branch: master
    paths:
      - README.md
  - repo: AcoSmrkas/mew-smart-contracts
    branch: main
    paths:
      - README.md
      - contracts/fund/pledge.es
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
---

# Mew Finance

## Overview

Mew Finance is a decentralized finance (DeFi) platform operating on the Ergo Blockchain. Launched in October 2024, it aims to provide a suite of innovative, accessible, secure, and user-centric financial applications. The platform is known for its distinctive visual theme and focus on community engagement.

**Visit the official platform:** [https://mewfinance.com/](https://mewfinance.com/)

## Project Profile

| Field | Details |
| --- | --- |
| Status | Active ecosystem project. |
| Category | DEX, marketplace, community DeFi tools. |
| Links | [Website](https://mewfinance.com/), [Telegram](https://t.me/MewFinance), [X](https://x.com/Mew_finance). |
| Source | Public project site and community links listed below. |
| Caveats | Financial figures, tier counts, fee addresses, and contract addresses are time-specific; check the live platform and current repository state before interacting with deployed contracts. |

## Recent updates

- `Jun 24`: Mew Lock documentation rotated service and DEX fee wallets, plus affected marketplace contract references, after a seed-breach response. Historical contract/index values remain useful for explorers and statistics, but integrations should use current upstream addresses.
- `Jan 10`: Mew Mart's shopping cart went live with Nautilus and ErgoPay support.

## Products and Services

Mew Finance launched with six core products in Q4 2024:

* **Mew DEX:** A decentralized exchange designed for simple and fast token trading on Ergo.
* **Mew Mart:** A marketplace for trading various tokens and NFTs within the Ergo ecosystem.
* **Mew Store:** A marketplace focused on physical assets, including collaborations like the Sigma Shop.
* **Mew Fund.** All-or-nothing [crowdfunding](#mew-fund-pledges) in ERG or a campaign token.
* **Mew Tools:** A collection of utilities to assist users with blockchain transactions.
* **Mew Fun:** A lottery service developed in collaboration with ErgOne, aimed at improving liquidity for both projects.


## Published Contract Sources

The [smart-contract repository](https://github.com/AcoSmrkas/mew-smart-contracts) publishes individual ErgoScript sources, deployed addresses and compiler settings in `deployed.json`, and verification commands for recompiling each source and comparing its bytes with the published deployment. It distinguishes current Mart/Lend versions from legacy contracts and includes MEOW staking and Lithos Lock campaign/position contracts.

For Mew Fund, [`npm run verify`](https://github.com/AcoSmrkas/mew-smart-contracts/blob/c0c0155b54b5e8e1ec9d495081fa2a3f9dcf43f1/scripts/verify.mjs#L114-L134) compares the compiler and template outputs with the trees and addresses of three example campaigns. To check a particular campaign, use its actual settings.

The repository lists Mew V2 full-range pools for ERG/token and token/token trades. A V2 swap order names a single pool and sets the minimum the trader will accept. MewPayments v2 instead fixes the amount due for each accepted asset. For names, use Registrar V6 and Name Record V3 when checking new registrations, renewal or release after expiry. Older records have separate sources under `legacy/`.

Existing boxes remain governed by the contract version at their address. Read the matching current or legacy source before relying on fees, cancellation, lending, tier staking, or lock terms. A match between source and address gives no assurance of an independent security audit or future returns.

### Mew Fund pledges

Each contribution creates a separate box. The [campaign settings](https://github.com/AcoSmrkas/mew-smart-contracts/blob/c0c0155b54b5e8e1ec9d495081fa2a3f9dcf43f1/contracts/fund/README.md#campaign-settings) determine the address, asset, goal, fees and payout deadlines. The [pledge script](https://github.com/AcoSmrkas/mew-smart-contracts/blob/c0c0155b54b5e8e1ec9d495081fa2a3f9dcf43f1/contracts/fund/pledge.es#L44-L79) checks the block height when a box is spent.

- Through the campaign end plus 720 blocks (`_soloEnd`), only the creator can authorize a payout. The pledges spent together must reach the goal and the transaction must pay the creator and fee address as the contract specifies.
- After `_soloEnd` through the end plus 2,160 blocks (`_payoutEnd`), anyone can submit a payout under the same payment rules.
- After `_payoutEnd`, a backer can reclaim an unspent pledge by satisfying the proposition stored in its `R4`. A refund requires a transaction.

## MEW Tier System

Mew Finance utilizes a tiered system to reward user engagement and investment in the platform. Higher tiers offer greater benefits.

* **Tiers:** The system consists of Tiers 1 through 6.
* **Benefits:**
  * **Revenue Sharing:** Tier 4, 5, and 6 members share 5% of the service fee revenue (from Mart, Store, Tools, Fund).
  * **DEX Fee Revenue Sharing:** Tier 6 members exclusively share 5% of the DEX fee revenue.
  * **Zero DEX Fees:** Tier 6 members enjoy zero fees on transactions made through Mew DEX.
* **MEW Kitty NFTs:** Associated with the tier system, these NFTs provide additional benefits or recognition. As of Q4 2024, 25 out of 50 had been claimed.
* **Q4 2024 Snapshot:**
  * Tier 6: 20 members
  * Tier 5: 3 members
  * Tier 4: 0 members
  * Tier 3: 1 member
  * Tier 2: 3 members
  * Tier 1: 4 members
  * Revenue Share Distributed (Q4 2024): 93.48 ERG (equivalent to 8,113.08 MEW) was distributed to eligible Tier 4/5/6 members.

## Liquidity

* **MEW Token:** As of the end of Q4 2024, the MEW token was reported as the 3rd most liquid asset on the Ergo Blockchain (after RSN and SigUSD), with approximately $200,000 in DEX liquidity.
* **Liquidity Boosting:** A "Mew Christmas Sale" in Q4 2024 successfully sold 20,000 ERG worth of MEW tokens. All ERG proceeds were used to increase the liquidity of the MEW token.

## Partnerships

Mew Finance actively collaborates with other projects and initiatives within the Ergo ecosystem:

* **Sigmanauts:** Partnered to launch the "Sigma Shop" on the Mew Store, offering Ergo-based merchandise.
* **ErgOne:** Collaborated to integrate the Mew Fun lottery, aiming to boost liquidity for both Mew Finance and ErgOne.
* **Ergosanta:** Mew Finance supported the 2024 Ergosanta community initiative, helping to collect and distribute over $2,000 worth of prizes.

## Future Developments (As of early 2025)

Mew Finance plans to expand its ecosystem with:

* **Mew Lend:** A decentralized platform for borrowing and lending assets securely on the Ergo blockchain.
* **Offer Functionality in Mew Mart:** An upcoming feature allowing users to make offers on specific assets listed in the marketplace.

## Financial Highlights (Q4 2024)

* **Total Revenue:** 2,289.17 ERG ($3,662.67 USD)
* **DEX Fees:** 1,633.17 ERG ($2,613.07 USD) - 76.3% of total revenue.
* **Service Fees (Mart, Store, Tools, Fund):** 656 ERG ($1,049.60 USD, including $150 from token listing fees) - 23.7% of total revenue.
* **Team Operating Costs:** Reported as 1000 ERG per month during this period.

*Note: Financial figures and tier counts are specific to Q4 2024 as per the source document.*

## Community Links

* **Website:** [https://mewfinance.com/](https://mewfinance.com/)
* **Telegram:** [https://t.me/MewFinance](https://t.me/MewFinance)
* **Discord:** [https://discord.gg/KQrCH5UE](https://discord.gg/KQrCH5UE) (Note: Discord invite links can expire)
* **X (Twitter):** [https://x.com/Mew_finance](https://x.com/Mew_finance)
