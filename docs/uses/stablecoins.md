---
owner: docs
last_reviewed: 2026-07-27
source_repos:
  - repo: ergoplatform/ergo-jde
    branch: main
    paths:
      - kiosk/src/test/scala/kiosk/dexy
      - kiosk/src/test/scala/kiosk/dexy/Dexy.md
      - kiosk/src/test/scala/kiosk/dexy/DexySpec.scala
  - repo: arkadianet/citadel
    branch: main
    paths:
      - README.md
source_of_truth:
  - https://github.com/ergoplatform/ergo-jde/tree/main/kiosk/src/test/scala/kiosk/dexy
  - https://github.com/ergoplatform/ergo-jde/tree/main/kiosk/src/test/scala/kiosk/dexy/Dexy.md
  - https://github.com/ergoplatform/ergo-jde/tree/main/kiosk/src/test/scala/kiosk/dexy/DexySpec.scala
  - https://github.com/arkadianet/citadel/releases/tag/v0.2.4-alpha
  - https://github.com/arkadianet/citadel
  - https://github.com/DefiLlama/peggedassets-server/pull/700
---

# Stablecoins

Blockchain assets can be extremely volatile. That’s why investors often seek digital assets which are pegged to national currencies. A Stablecoin is the most primitive integration of cryptocurrencies with the off-chain world. Until DAI, fiat custody services were provided by centralized services. The first example of a stable coin, USDT, is backed by [actual dollars](https://cryptobriefing.com/external-auditor-first-confirm-tethers-usdt-backing/) held in banks. However, for a decentralized financial system, we need other means of fiat-pegged currencies.

## SigmaUSD
>
> [sigmausd.io](https://sigmausd.io), The worlds first UTxO-based stable coin - an instantiation of the [AgeUSD protocol](https://github.com/Emurgo/age-usd). Its economic model designed in partnership between IOHK, Ergo, and Emurgo maintains the conservative settings for collateral reserves and avoids the need for liquidations. Along with that, it supports a fully decentralised stablecoin emission setup.

For an overview, see [SigmaUSD](sigmausd.md). The interface source is available in [anon-real/sigma-usd](https://github.com/anon-real/sigma-usd).

- [Ergo Summit 2021 - The IOHK Perspective - Designing the AgeUSD StableCoin](https://youtu.be/zG-rxMCDIa0?t=9247)
- [Overview Video (with diagrams)](https://www.youtube.com/watch?v=O3hPEp3tzoU)
- [Building Ergo: How the AgeUSD stablecoin works](https://old.ergoplatform.com/en/blog/2021-02-05-building-ergo-how-the-ageusd-stablecoin-works/)
- [Lessons for sigmausd from the DJED paper](https://www.ergoforum.org/t/lessons-for-sigmausd-from-the-djed-paper/2345)

## Dexy

Dexy uses seigniorage. Its two coins, USE and DexyGold, have been out of service since their liquidity pools were drained on 7 September 2026; see [Contract Revisions and Recovery](dexy.md#contract-revisions-and-recovery).

- [Dexy overview](dexy.md)
- [USE stablecoin](use_stablecoin.md)
- [DexySpec](https://github.com/ergoplatform/ergo-jde/blob/main/kiosk/src/test/scala/kiosk/dexy/DexySpec.scala)
- [Dexy Stablecoin Design](https://github.com/ergoplatform/ergo-jde/blob/main/kiosk/src/test/scala/kiosk/dexy/Dexy.md)
- [Dexy: USD Simplest Stablecoin](https://www.ergoforum.org/t/dexy-usd-simplest-stablecoin-design/1430)
- [Dexy enhancements to counter various attacks in vanilla proposal](https://github.com/ergoplatform/ergo-jde/blob/main/kiosk/src/test/scala/kiosk/dexy)
- [Citadel v0.2.4-alpha](https://github.com/arkadianet/citadel/releases/tag/v0.2.4-alpha) added SigUSD routing, token-to-token swaps, LP deposit/redeem support, and Dexy LP display fixes.
- [Citadel](https://github.com/arkadianet/citadel) is a local-first alpha desktop client for SigmaUSD, Dexy, and other Ergo DeFi protocols. It connects directly to an Ergo node with `extraIndex = true` and delegates signing to Nautilus; its warning notes that it can operate with real ERG.
- [USE pegged asset on DefiLlama](https://github.com/DefiLlama/peggedassets-server/pull/700) tracks the USE stablecoin alongside its public protocol information.

## Gluon

[Gluon](gluon.md) is a stablecoin protocol on Ergo using fission, fusion, and beta-decay operations. Its current Ergo UI is tracked separately from SigmaUSD and Dexy.
