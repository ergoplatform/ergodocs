---
tags:
  - Gluon
  - Stablecoin
  - Djed
  - SigmaGold
  - SigGold
  - Oracles
  - dApp
  - dApp-Live
owner: docs
last_reviewed: 2026-12-12
source_repos:
  - repo: StabilityNexus/Gluon-Ergo-UI
    branch: main
    paths:
      - README.md
source_of_truth:
  - https://gold.ergo.gluon.stability.nexus/
  - https://dollar.ergo.gluon.stability.nexus/
  - https://github.com/StabilityNexus/Gluon-Ergo-UI
---

# Gluon

## Introduction

During the [Ergoversary Summit 2023](https://www.youtube.com/watch?v=tnvm1we6xts&list=PL8-KVrs6vXLRxmOmprVdXkHDcO4IaQZOY&index=23&t=803s), Bruno Woltzenlogel Paleo presented a new stablecoin protocol called Gluon W±. The protocol aims to address the limitations and issues found in existing stablecoin protocols like Djed and SigmaUSD. Bruno, along with Alexander Chapournoy, Kii, and Sangeet, has been working on developing Gluon W± with the support of the Djed Alliance.

The [Gluon v3 interface](https://github.com/StabilityNexus/Gluon-Ergo-UI) has two deployments. Check the reactor and token pair before connecting a wallet.

| Reactor | Stable token (neutron) | Leveraged token (proton) |
| --- | --- | --- |
| [Gluon Gold](https://gold.ergo.gluon.stability.nexus/) | GOLD3 | GRS |
| [Gluon Dollar](https://dollar.ergo.gluon.stability.nexus/) | USDG | USDRS |

For other monetary systems, see [Stablecoins](stablecoins.md), [SigmaUSD](sigmausd.md), and [Dexy](dexy.md).

## Actions and Reactions

Fission splits ERG into a reactor’s two tokens. Fusion combines them to return ERG. Transmutation exchanges one reactor token for the other.

## User Interface and Operations

The static v3 interface reads chain state from an indexed node and history from the Explorer. Connect Nautilus to review and sign transactions.

If the fusion ratio `q` leaves the 50%–98% range, swaps pause. The **Adjust peg** card on the Swap and Reactor pages shows how many adjustments the current oracle price requires. Each step changes the peg factor by 1% and requires a signed transaction. The testing override can display the card even for a healthy reactor, so check the ratio before signing.

## Duality Concept

Bruno introduces the concept of duality in relation to liquidity pools. While liquidity pools involve two assets remaining in the pool, Gluon W± operates with one asset (base coin) remaining in the reserve while the newly generated assets (stablecoins and reservecoins) exist outside the reserve. The protocol's design reflects this duality and mirrors the operations found in liquidity pools.

## Get Involved

Bruno invites interested individuals to join the [Djed Alliance Discord server](https://discord.gg/6FY8qJesjn), follow them on [Twitter](https://twitter.com/DjedAlliance), and explore their [GitHub](https://github.com/DjedAlliance) repositories to stay updated on the development of Gluon W± and related projects.
