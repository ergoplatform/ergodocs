---
tags:
  - SigmaFi
  - DeFi
  - Bonds
  - Lending
  - P2P
  - dApp
  - dApp-Live
owner: docs
last_reviewed: 2026-12-28
source_repos:
  - repo: Lithos-Protocol/Sigma-Finance-V2
    branch: master
    paths:
      - README.MD
      - SigmaBonds.MD
      - docs/FI_STANDARD.md
      - contracts/bonds/core
      - contracts/bonds/fi/core
  - repo: capt-nemo429/sigmafi-ui
    branch: main
    paths:
      - src/offchain/plugins.ts
source_of_truth:
  - https://github.com/Lithos-Protocol/Sigma-Finance-V2/blob/a7af1d7534a253a7c61081162da86966dc442309/docs/FI_STANDARD.md
  - https://github.com/Lithos-Protocol/Sigma-Finance-V2/blob/master/README.MD
  - https://github.com/capt-nemo429/sigmafi-ui/tree/main/src/offchain/plugins.ts
source_watch_note: Site remains running and usable; repository updates are rare.
---

# SigmaFi

[SigmaFi](https://sigmafi.app/) is a P2P DeFi bond market that is currently live and open-source.

SigmaFi enables any Ergo wallet holder to request a loan, specifying the loan amount, term, and interest. The loans are guaranteed by collateral, which the lender can claim if the loan is not repaid by the end of the term. Due to the volatility of cryptocurrencies, loans need to be over-collateralized to get funded. For instance, a loan of 100 SigUSD might require ERG worth 150 SigUSD as collateral.

Each new loan request generates a smart contract that outlines the loan terms. This contract holds the collateral and offers the loan on the SigmaFi website. If a user agrees to the loan terms, they can lend the money via the website. The requester then receives the loan, and the lender is either repaid with interest or claims the collateral.

Current off-chain plugin updates include repayment flow fixes, support for non-SigUSD token lending, open-order UI fees, and HodlERG support.

SigmaFi exemplifies decentralized finance (DeFi), facilitating the creation and funding of loan requests directly between individuals, without the need for banks or other intermediaries.

The platform utilizes the extended unspent transaction output (eUTXO) model to create these loans. All SigmaFi contracts are open-source, providing a foundation for developers to build upon. SigmaFi implements various real-world financial instruments and agreements, encouraging developers to learn from and enhance DeFi applications in the Ergo ecosystem.

## Resources

- [Telegram](https://t.me/sigmafi)
- [Documentation](https://sigmafi.gitbook.io/sigmafi-docs/)
- [Contracts](https://github.com/K-Singh/Sigma-Finance)
- [User Interface](https://github.com/capt-nemo429/sigmafi-ui)
- [Off-chain Plugins](https://github.com/capt-nemo429/sigmafi-ui/blob/main/src/offchain/plugins.ts)

## Sigma Finance V2 Research

The separate [Sigma Finance V2 repository](https://github.com/Lithos-Protocol/Sigma-Finance-V2/blob/master/README.MD) develops two SigmaBonds standards.

- **Zero coupon (ZC)** bonds support tradeable bond assets, pluggable collateral and liquidation policies, fractional shares and paid refreshes. The borrower makes no scheduled interest payments.
- **Fixed interest (FI)** bonds add a coupon schedule. The borrower pays into a separate coupon vault for each bond. The holder of the circulating bond unit can collect those payments. A missed coupon can trigger liquidation once its grace period expires. The [FI pricing rules](https://github.com/Lithos-Protocol/Sigma-Finance-V2/blob/a7af1d7534a253a7c61081162da86966dc442309/docs/FI_STANDARD.md#L286-L297) account for interest accrued between coupons when calculating repayment.

The repository describes both current contract sets as **undeployed**. The [FI specification](https://github.com/Lithos-Protocol/Sigma-Finance-V2/blob/a7af1d7534a253a7c61081162da86966dc442309/docs/FI_STANDARD.md#L3-L19) distinguishes offline tests of the [merged contracts](https://github.com/Lithos-Protocol/Sigma-Finance-V2/pull/1) from [mainnet runs of an earlier version](https://github.com/Lithos-Protocol/Sigma-Finance-V2/blob/a7af1d7534a253a7c61081162da86966dc442309/docs/FI_STANDARD_RUNS.md#L1-L7). First-generation contracts remain under `contracts/old/`, with separate CLI commands for existing boxes. Match contract trees and addresses to the specific [Lithos client release](lithos.md) before interpreting a bond.
