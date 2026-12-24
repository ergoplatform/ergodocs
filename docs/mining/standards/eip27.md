---
tags:
  - EIP
---
# EIP27: Emission Retargeting Soft-Fork

## Ergo Tokenomics and Emission

[EIP-27](https://github.com/ergoplatform/eips/blob/master/eip-0027.md) extended the period over which miners receive rewards by setting aside some of the original block rewards for later distribution. The [total supply](emission.md#total-supply-and-allocation) remains 97,739,925 ERG.

## The Original Emission Schedule

The original schedule released 75 ERG per block for roughly the first two years, including the Treasury share. It then reduced the reward by 3 ERG every 64,800 blocks. The schedule uses block heights. Calendar estimates assume a two-minute average block interval.

## EIP27 and the Adjustment of Ergo’s Emission Schedule

EIP-27 used a proposal-specific [miner signal](https://github.com/ergoplatform/eips/blob/master/eip-0027.md#voting-for-the-soft-fork). Lock-in required at least **888 of 1,024 blocks** in a voting epoch to signal an increase to parameter `8` (transaction output cost). This differs from the standard [block-version vote](soft-fork.md#voting-process).

The [mainnet configuration](https://github.com/ergoplatform/ergo/blob/v6.0.8/src/main/resources/mainnet.conf) defines two heights.

- **777,217** — Miners started reserving part of the original block reward for re-emission.
- **2,080,800** — The re-emission contract starts paying 3 ERG per block from that reserve.

During the reservation period, let `R` be the original reward in ERG. For `R >= 15`, miners set aside 12 ERG per block. For lower rewards they set aside `R - 3` ERG, leaving 3 ERG for the miner. For example, a 21 ERG reward leaves 9 ERG after the 12 ERG allocation, while a 9 ERG reward leaves 3 ERG after a 6 ERG allocation. Transaction fees are separate.

The proposal estimates that the reserve supports 4,566,336 blocks of re-emission, about 17.38 years at the target interval. See [solo node configuration](solo-node.md) for the mining and wallet settings used by the reference node.
