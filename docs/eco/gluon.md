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
last_reviewed: 2026-12-23
source_repos:
  - repo: StabilityNexus/Gluon-Ergo-Contracts
    branch: main
    paths:
      - docs/v3-beta-launch.md
  - repo: StabilityNexus/Gluon-Ergo-UI
    branch: main
    paths:
      - README.md
source_of_truth:
  - https://github.com/StabilityNexus/Gluon-Ergo-Contracts/blob/main/docs/v3-beta-launch.md
  - https://gold.ergo.gluon.stability.nexus/
  - https://dollar.ergo.gluon.stability.nexus/
  - https://github.com/StabilityNexus/Gluon-Ergo-UI
---

# Gluon

## Introduction

During the [Ergoversary Summit 2023](https://www.youtube.com/watch?v=tnvm1we6xts&list=PL8-KVrs6vXLRxmOmprVdXkHDcO4IaQZOY&index=23&t=803s), Bruno Woltzenlogel Paleo presented a new stablecoin protocol called Gluon W±. The protocol aims to address the limitations and issues found in existing stablecoin protocols like Djed and SigmaUSD. Bruno, along with Alexander Chapournoy, Kii, and Sangeet, has been working on developing Gluon W± with the support of the Djed Alliance.

The [Gluon v3 mainnet beta](https://github.com/StabilityNexus/Gluon-Ergo-Contracts/blob/main/docs/v3-beta-launch.md) has two reactors. They use the same contract with different oracle feeds. Check the reactor and token pair before connecting a wallet.

| Reactor | Stable token (neutron) | Leveraged token (proton) |
| --- | --- | --- |
| [Gluon Gold](https://gold.ergo.gluon.stability.nexus/) | GOLD3 | GRS |
| [Gluon Dollar](https://dollar.ergo.gluon.stability.nexus/) | USDG | USDRS |

For other monetary systems, see [Stablecoins](stablecoins.md), [SigmaUSD](sigmausd.md), and [Dexy](dexy.md).

## Actions and Reactions

Fission splits ERG into the reactor's two tokens. Fusion combines the tokens in proportion to their supplies to return ERG. **Beta decay +** exchanges protons for neutrons. **Beta decay −** goes in the other direction.

The fusion ratio `q` is the target value of circulating neutrons divided by the reserve value. Fission, fusion and beta decay require `0.50 ≤ q ≤ 0.98`. A beta decay must also leave the reactor inside that range. Each user transaction must reference an oracle box fewer than 35 blocks old.

## User Interface and Operations

The [v3 interface](https://github.com/StabilityNexus/Gluon-Ergo-UI#node-failover) reads one consistent set of reactor boxes from a single indexed node. If that node times out, lags or lacks a required box, the interface retries the full read on another node. It tries a failed node last for five minutes. A stale oracle is a protocol condition and does not trigger failover. History comes from the Explorer and Nautilus submits through its own node.

For a self-hosted frontend, set `NEXT_PUBLIC_NODE_URL` to an indexed node that allows browser requests. `NEXT_PUBLIC_FALLBACK_NODE_URLS` takes a comma-separated list in priority order. Leave it unset for the public defaults, or set it to an empty string to disable fallbacks. A local primary has no default fallbacks.

Outside the healthy range, **Adjust Peg** changes the peg factor by 1% per transaction. Above 98% it lowers the target, and below 50% it raises it. Anyone can submit a step. Check the ratio again before signing each adjustment. The dollar and gram-of-gold targets can move and are not guaranteed redemption values.

The [launch notes](https://github.com/StabilityNexus/Gluon-Ergo-Contracts/blob/main/docs/v3-beta-launch.md) identify the v3 reviews as AI reviews and describe later code changes. The earlier human audit predates v3. The reviews do not cover the SDK or frontends.

## Duality Concept

Bruno introduces the concept of duality in relation to liquidity pools. While liquidity pools involve two assets remaining in the pool, Gluon W± operates with one asset (base coin) remaining in the reserve while the newly generated assets (stablecoins and reservecoins) exist outside the reserve. The protocol's design reflects this duality and mirrors the operations found in liquidity pools.

## Get Involved

Bruno invites interested individuals to join the [Djed Alliance Discord server](https://discord.gg/6FY8qJesjn), follow them on [Twitter](https://twitter.com/DjedAlliance), and explore their [GitHub](https://github.com/DjedAlliance) repositories to stay updated on the development of Gluon W± and related projects.
