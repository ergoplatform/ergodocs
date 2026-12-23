---
tags:
  - Etcha
  - Options
  - P2P Trading
owner: docs
last_reviewed: 2026-12-23
ia_status: directory
source_repos:
  - repo: cannonQ/ergo-p2p-options-frontend
    branch: master
    paths:
      - README.md
      - packages/core
      - packages/web
source_of_truth:
  - https://github.com/cannonQ/ergo-p2p-options-frontend
  - https://www.ergoforum.org/t/decentralized-p2p-options-contracts-on-ergo/3763
---

# Etcha

Etcha is an Ergo P2P options interface. It lets users write and trade options on oracle-tracked assets, with on-chain settlement and no intermediary.

The frontend repository describes physical delivery for assets such as rsADA, rsBTC, rsETH, DexyGold, and ERG, plus cash settlement with USE or SigUSD. It uses Fleet SDK transaction builders, a Next.js frontend, and a permissionless bot that watches pending option boxes and handles mint, deliver, and close transactions.

The experimental options wizard at `ergo-p2p-options-frontend-web.vercel.app/app/wizard` timed out during the latest availability check. Verify contract details, settlement terms, and wallet prompts before signing.

## Links

- [Etcha repository](https://github.com/cannonQ/ergo-p2p-options-frontend)
- [Transaction builders and shared code](https://github.com/cannonQ/ergo-p2p-options-frontend/tree/master/packages/core)
- [P2P options discussion](https://www.ergoforum.org/t/decentralized-p2p-options-contracts-on-ergo/3763)
