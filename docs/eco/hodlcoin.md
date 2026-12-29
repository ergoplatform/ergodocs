---
tags:
  - Hodlcoin
  - Degen Finance
  - Gaming
  - dApp
owner: docs
last_reviewed: '2026-09-22'
source_repos:
  - repo: pulsarz/hodlcoin-frontend
    branch: master
    paths:
      - README.md
  - repo: PhoenixErgo/phoenix-hodlcoin-contracts
    branch: main
    paths:
      - README.md
source_of_truth:
  - https://github.com/pulsarz/hodlcoin-frontend
  - https://github.com/PhoenixErgo/phoenix-hodlcoin-contracts
  - https://app.hodlcoin.co.in/
  - https://phoenixfi.app/
---
# Hodlcoin: A High-Risk, High-Reward Game

Hodlcoin, a high-risk, high-reward game, was originally a concept conceived by one of the designers of Djed (SigmaUSD). The game encourages players to "HODL" their ERGs. The rules are straightforward: players can deposit their ERGs into a common reserve (HODLing) or withdraw ERGs from the reserve by burning their HODL ERGs (un-HODLing). While there are no fees for HODLing, un-HODLing incurs a penalty fee (e.g., 3% or 10%) that is added to the common reserve. This structure creates an incentive for players to hold their ERGs for longer periods, as they benefit from the fees paid by those who un-HODL.

Front-end interfaces available at [Hodlcoin](https://app.hodlcoin.co.in/) and [PhoenixFi](https://phoenixfi.app/).

## History

The idea for Hodlcoin dates back to 2020 when the goal was to simplify the design of Djed/SigmaUSD and create a stablecoin protocol that wouldn't require a reserve coin or an oracle. Although initially dismissed as a wild idea (especially if the goal was to create a stablecoin, given that the price of hodlERG only increases), the concept was revisited in 2022 and shared with @kushti_ru. By Spring of 2023, it was agreed that Hodlcoin could be an intriguing DegenFi product. The collaboration with @pulsarzz began shortly after, and the rapid progression of the project is a testament to Ergo's capacity for innovation.

## Security Incident

Krasavice Blasen found a vulnerability in the original bank contract and moved the ERG out of the bank box to protect it. The team’s [incident report](https://www.reddit.com/r/ergonauts/comments/14plqu9/hodlcoin_update/) describes how the flaw arose, the fix and the plan to refund users.

## Revamp and Relaunch

In response to this, a second version of Hodlcoin has been developed and launched by PhoenixErgo. This new version is being worked on by community developers MGpai and lgd, who are revising the contract and using a proxy contract to enhance security. The relaunched Hodlcoin now operates with two frontends using the same bank, one is available at [Hodlcoin](https://app.hodlcoin.co.in/), and the other at [PhoenixFi](https://phoenixfi.app/).

## Risk Management

It's important to reiterate the significance of [knowing your assumptions](kya.md) when participating in experimental decentralized finance. There are no guarantees, and the reliability of a protocol is best measured over time. Always manage your risks and trade wisely.
