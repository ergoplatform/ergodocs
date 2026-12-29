
# Voting Cycles and Types of Changes

Miners signal preferences in the votes field of each block header. The reference client allows up to two ordinary parameter votes and one soft-fork signal per block. A [voting epoch](https://github.com/ergoplatform/ergo/blob/v6.0.9/src/main/resources/application.conf) on mainnet is 1,024 blocks. Difficulty adjustment follows a [separate schedule](eip37.md).

### Voting Mechanics

#### Affirmative Votes

A positive parameter ID requests an increase. An ordinary change needs more than half of the blocks in one epoch to support the same direction, or **513 of 1,024**. For example, a vote of `1` supports raising the storage fee factor.

#### Negative or Neutral Votes

A negative parameter ID requests a decrease. For example, `-1` supports lowering the storage fee factor. Zero fills an unused slot. For a standard [soft fork](soft-fork.md), `120` signals support. Withholding support does not produce a separate negative vote.

### System Constants

The [approval predicates](https://github.com/ergoplatform/ergo/blob/v6.0.9/ergo-core/src/main/scala/org/ergoplatform/settings/VotingSettings.scala) use strict comparisons. Mainnet uses these windows for the standard block-version vote.

| Stage | Mainnet setting |
| --- | --- |
| Voting | 32 epochs of 1,024 blocks each |
| Approval | More than 90% of the 32,768 blocks, at least **29,492** signals |
| Delay after approval | 32 more epochs before activation |

### Current Network Settings

Read `parameters` in `GET /info` from a synchronized node. Check `height` inside that object to identify the parameter set. For example, to inspect the current block size and validation cost limits, run

```bash
curl -fsS http://127.0.0.1:9053/info | jq '.parameters | {height, blockVersion, maxBlockSize, maxBlockCost}'
```

## Parameters Table

The [reference client](https://github.com/ergoplatform/ergo/blob/v6.0.9/ergo-core/src/main/scala/org/ergoplatform/settings/Parameters.scala) defines the following defaults, step sizes and limits. The defaults for IDs 1–8 are launch values. ID 9 was introduced later. Actual network values can change by vote.

A variable step is one percent of the current value, rounded down, with a minimum step of one. A dash in a limit column means the client uses its fallback of zero for the lower bound or 1,073,741,823 for the upper bound. The client compares the current value to the relevant bound before taking a step.

| ID | Description | Default | Step | Min | Max |
| --- | --- | --- | --- | --- | --- |
| 1 | Storage fee factor per byte per storage period | 1250000 | 25000 | 0 | 2500000 |
| 2 | Minimum box value per byte in nanoERG | 360 | 10 | 0 | 10000 |
| 3 | Maximum block size in bytes | 524288 | Variable | 16384 | — |
| 4 | Maximum cumulative computational cost of a block | 1000000 | Variable | 16384 | — |
| 5 | Token access cost | 100 | Variable | — | — |
| 6 | Cost per transaction input | 2000 | Variable | — | — |
| 7 | Cost per data input | 100 | Variable | — | — |
| 8 | Cost per transaction output | 100 | Variable | — | — |
| 9 | Subblocks per block | 30 | 1 | 2 | 2048 |
| 120 | Soft-fork signal for a block-version increase | — | — | — | — |

## How to Propose and Vote for Changes

The first block of a voting epoch proposes the changes that miners can support during that epoch. For example, the header vote bytes `(1, 120, 0)` signal an increase to the storage fee factor and support for an eligible soft fork. The unused slot is zero.

In the [node configuration](conf-voting.md), specify the desired target for an ordinary parameter. The miner compares that target with the current value to determine which direction to signal. A vote for a target cannot set the parameter to that value in one step. If the active parameter table lacks that ID, the [v6.0.9 client](https://github.com/ergoplatform/ergo/blob/v6.0.9/ergo-core/src/main/scala/org/ergoplatform/settings/Parameters.scala#L208-L224) skips the target.
