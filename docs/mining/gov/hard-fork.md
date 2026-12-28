---
tags:
  - Forking
  - Fork
owner: docs
last_reviewed: 2026-12-28
source_repos:
  - repo: ergoplatform/ergo
    branch: master
    paths:
      - src/it/scala/org/ergoplatform/it/ForkResolutionSpec.scala
source_of_truth:
  - https://github.com/ergoplatform/ergo/tree/master/src/it/scala/org/ergoplatform/it/ForkResolutionSpec.scala
---

# Hard Forks in Ergo

## Overview

A hard fork changes consensus rules so that an upgraded node can accept a block that older nodes reject. If miners continue producing blocks under incompatible rules, the two groups of nodes can follow different chains.

## Why Hard Forks Are Necessary

An incompatible change to block validity may require a hard fork. Examples include allowing a new type of transaction that older nodes reject or replacing a block validation rule with a less restrictive one. A node software release, a local policy change or a temporary split between miners does not by itself imply a hard fork.

## How Hard Forks Are Implemented in Ergo

For a proposed upgrade, check the specification and its implementation for the affected rule, network and activation condition. Operators need a compatible release before activation if they intend to follow the new rules. After activation, compare accepted blocks and chain progress across upgraded nodes.

### Fork resolution in tests

The reference client's [`ForkResolutionSpec`](https://github.com/ergoplatform/ergo/blob/v6.0.9/src/it/scala/org/ergoplatform/it/ForkResolutionSpec.scala#L18-L28) tests how nodes recover after mining in isolation under the same rules. The test builds a common chain of 129 blocks so the header 128 blocks behind a forked tip can serve as a shared reference for synchronization. This number belongs to the test setup and has no effect on mainnet activation.

### When to Use Hard Forks

First determine whether the change affects consensus. A node can change its own mempool or relay policy without changing which blocks it accepts. A proposal that changes block validity needs a compatibility review against the existing rules.

## Conclusion

To assess a specific upgrade, use its published activation rules and [node release notes](https://github.com/ergoplatform/ergo/releases). A passing fork-resolution test alone establishes no activation date or block height.
