---
title: eBiome
description: Ergo ecosystem analytics, explorer, and forensics dashboard.
tags:
  - ecosystem
  - analytics
  - explorer
  - dashboard
owner: docs
last_reviewed: 2026-07-02
---

# eBiome

eBiome is an Ergo ecosystem analytics dashboard covering SigmaUSD, Spectrum DEX, Rosen Bridge and mining.

## Status

The hosted dashboard timed out at the latest check. For transaction, box and token lookups, use an [Ergo explorer](explorer.md).

## What It Covers

The dashboard has included the following views.

- ecosystem overview;
- explorer search for transactions, addresses, tokens, and blocks;
- global ledger / address views;
- DeFi, lending, and stablecoin dashboards;
- smart-money, rich-list, and forensics views;
- mining and Rosen Bridge dashboards.

The forensics view groups addresses using heuristics. A cluster can include addresses controlled by different people.

A June 2026 project update described Forensics V2 as a daily-updated view over wallets above `0.5 ERG`, with all historical Ergo transactions analysed, address profiles, bot detection, round-trip transfer checks, cryptographically linked-wallet signals, and common deposit/spend/source/sink clustering. These remain heuristic signals, not proof of real-world identity.

<span id="links"></span>

## Historical addresses

The dashboard used `ebiome.cc`, with the explorer at `/explorer` and address analysis at `/forensics`. No public source repository has been verified for the dashboard.
