---
tags:
  - Forking
  - Fork
---

# Soft Forks

A soft fork is a backward-compatible protocol update that introduces new rules or deactivates existing ones without requiring a hard fork. Soft forks allow the Ergo network to evolve and incorporate improvements while maintaining compatibility with non-upgraded nodes. This approach ensures a smooth transition and minimizes disruption to the network.

## Overview

Ergo's soft-fork mechanism is governed by a strict voting process that involves miners and unfolds over a series of epochs. The process is designed to ensure that protocol changes are introduced in a transparent and decentralized manner, with the support of a significant majority of the network.

The soft-fork process consists of the following key stages:

1. **Proposal**: A soft-fork proposal is initiated by a miner, signaling the start of the voting process.
2. **Voting**: The voting process spans multiple epochs, during which miners cast their votes for or against the proposed change.
3. **Activation**: If the proposal secures the required support, an activation period begins, preparing the network for the implementation of the new protocol rules.
4. **Implementation**: At the end of the activation period, the new protocol rules come into effect, and the network operates under the updated rules.

## Soft-Fork Mechanism in Ergo

Soft forks in the Ergo blockchain allow for backward-compatible protocol updates, enabling the network to introduce new rules or deactivate existing ones without requiring a hard fork. The soft-fork process is governed by a strict voting mechanism that involves miners and unfolds over a series of epochs. This article outlines the key steps, rules, and technical details involved in implementing a soft fork in the Ergo blockchain.

### Preconditions for a Soft Fork

1. **Software Update:** A protocol developer releases an updated version of the Ergo software that includes changes to existing rules or introduces new ones. This updated software version is made available to miners and nodes on the network.
2. **Proposal:** A soft-fork proposal is initiated when a miner includes a specific identifier (e.g., 120) in the first block of a new epoch, signaling the start of the voting process.

### Voting Process

The [mainnet settings](https://github.com/ergoplatform/ergo/blob/v6.0.8/src/main/resources/application.conf) and [approval check](https://github.com/ergoplatform/ergo/blob/v6.0.8/ergo-core/src/main/scala/org/ergoplatform/settings/VotingSettings.scala) define the standard block-version vote.

1. Voting runs for 32 epochs of 1,024 blocks, a total of 32,768 blocks.
2. More than 90% of those blocks must signal support. **29,491 signals fail. 29,492 signals pass.** The denominator includes blocks without a signal.
3. If the vote fails, another proposal can begin one epoch after the voting window ends.
4. If the vote succeeds, a separate 32-epoch activation period begins.

### Activation and Implementation

If voting begins at height `H`, the voting window ends just before `H + 32,768`. A successful update takes effect at `H + 65,536`. The [parameter update logic](https://github.com/ergoplatform/ergo/blob/v6.0.8/ergo-core/src/main/scala/org/ergoplatform/settings/Parameters.scala) increments the block version and applies the proposed validation changes at activation.

### Technical Details

- The vote is in the **block header**. The extension at an epoch boundary records the cumulative vote count (parameter `121`) and starting height (`122`). Parameter `123` records the block version.
- The [candidate generator](https://github.com/ergoplatform/ergo/blob/v6.0.8/src/main/scala/org/ergoplatform/mining/CandidateGenerator.scala) checks the protocol version, start height, voting window and [miner settings](conf-voting.md) before signaling.
- Some historical changes used their own activation rules. For instance, [EIP-27](eip27.md) used a signal on parameter `8`.

### Examples

For an illustrative vote starting at height 1,024, the last voting block is 33,791. If 500 blocks signal during the first epoch and 600 during the second, the cumulative count at height 3,072 is 1,100.

- With 29,491 signals in the full window, the vote fails. A new vote can start at height 34,816.
- With 29,492 signals, the activation period begins at height 33,792. The new version takes effect at height 66,560.

See the [Ergo Forum discussion](https://www.ergoforum.org/t/voting-for-a-soft-fork-in-ergo/2958) for the original examples.
