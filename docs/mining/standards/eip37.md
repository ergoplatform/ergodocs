# EIP37: Tweaking Difficulty Adjustment Algorithm

## Overview

- **Author**: kushti
- **Status**: Implemented
- **Created On**: September 23, 2022
- **Type of Change**: Hard Fork Required

> [Full Documentation](https://github.com/ergoplatform/eips/blob/ddbca24fef5e91e0c80c6881fc31d8831ae69768/eip-0037.md)

## Why Is This Important?

The goal of a difficulty adjustment algorithm is to stabilize the time it takes to produce a new block, based on how fast blocks are being mined. In Ergo, we aim for a 120-second average block time. While Bitcoin's algorithm works well in certain conditions, it has its limitations—especially in fluctuating mining environments. Ergo's original algorithm performed well but was prone to erratic difficulty changes. This proposal aims to make the algorithm more stable and responsive.

## Background and Comparative Analysis

Bitcoin uses a relatively simple adjustment algorithm, but it can struggle with issues like "coin hopping," where miners switch between coins to maximize profits. Ergo previously used a predictive method to anticipate such behaviors. To improve upon both, this proposal blends features from Bitcoin's "classic" algorithm and Ergo's predictive model.

## Key Proposed Changes

The [mainnet profile](https://github.com/ergoplatform/ergo/blob/v6.0.8/src/main/resources/mainnet.conf) sets the difficulty epoch to 128 blocks. The separate [voting epoch](voting.md) remains 1,024 blocks.

The [reference implementation](https://github.com/ergoplatform/ergo/blob/v6.0.8/ergo-core/src/main/scala/org/ergoplatform/mining/difficulty/DifficultyAdjustment.scala) calculates a predictive estimate over eight difficulty epochs and a Bitcoin-style estimate for the latest epoch. It constrains the predictive estimate to between half and one and a half times the previous difficulty, averages it with the Bitcoin-style estimate, then applies the same bounds to the result before encoding it.

## Simulation Results

We've simulated various scenarios including price fluctuations, consistent growth, and coin hopping. The proposed changes consistently result in lower errors and delays compared to the existing algorithms. This suggests that the proposed changes will make the algorithm more robust and efficient.

## Activation Criteria

The [original proposal](https://github.com/ergoplatform/eips/blob/master/eip-0037.md#activation) specified a window after height 843,776 and before height 851,969. Activation required at least 232 signals in the preceding 256 blocks, checked at 128-block intervals.

## How To Upgrade

Support first appeared in reference client 4.0.100. For a current installation, follow the [node upgrade guide](upgrades.md) and verify the release before starting it.
