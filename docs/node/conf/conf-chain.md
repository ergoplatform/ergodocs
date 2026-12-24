# Chain Configuration Settings

The [v6.0.8 base settings](https://github.com/ergoplatform/ergo/blob/v6.0.8/src/main/resources/application.conf) are combined with the selected [mainnet](https://github.com/ergoplatform/ergo/blob/v6.0.8/src/main/resources/mainnet.conf) or [testnet](https://github.com/ergoplatform/ergo/blob/v6.0.8/src/main/resources/testnet.conf) profile. Let the node load these parameters under `ergo.chain`. Changing them can make your node incompatible with its peers.

### protocolVersion

```
protocolVersion = 4
```

Both profiles set protocol version 4. This number is distinct from the node software release version.

### addressPrefix

```
addressPrefix = 0  # mainnet
```

This parameter denotes the network address prefix. Currently, the reserved values are 0 for Ergo mainnet and 16 for Ergo testnet.

### Monetary Configuration

These settings under `ergo.chain.monetary` describe the original mainnet schedule. [EIP-27](eip27.md) reallocates part of the miner reward to a later period. All monetary amounts below are in nanoERGs.

#### fixedRatePeriod

```
fixedRatePeriod = 525600
```

This parameter specifies the number of blocks during which the reward amount does not change. In this case, it is set to remain constant for approximately two years.

#### fixedRate

```
fixedRate = 75000000000
```

This sets the number of coins (75 Ergo) to be issued every block during the `fixedRatePeriod`.

#### foundersInitialReward

```
foundersInitialReward = 7500000000
```

The initial foundation allocation is 7.5 ERG per block during `fixedRatePeriod`.

#### epochLength

```
epochLength = 64800
```

The original emission schedule reduces the rate every 64,800 blocks after the fixed-rate period, approximately 90 days at the mainnet target interval. This is separate from the difficulty adjustment epoch.

#### oneEpochReduction

```
oneEpochReduction = 3000000000
```

This indicates the amount by which the reward decreases after each epoch (3 Ergo).

#### minerRewardDelay

```
minerRewardDelay = 720
```

This represents the delay (about 1 day) between the block being mined and the miner being able to spend the reward.

### Reemission Configuration

The [mainnet profile](https://github.com/ergoplatform/ergo/blob/v6.0.8/src/main/resources/mainnet.conf) specifies the identifiers and injection box used by [EIP-27](https://github.com/ergoplatform/eips/blob/master/eip-0027.md). Use the profile supplied with your node. Empty identifiers would discard these network-specific values.

| Mainnet setting | Block height | Meaning |
| --- | ---: | --- |
| `ergo.chain.reemission.activationHeight` | 777,217 | The re-emission rules take effect. |
| `ergo.chain.reemission.reemissionStartHeight` | 2,080,800 | The reserve starts releasing 3 ERG per block. |

### noPremineProof

The [mainnet proof](https://github.com/ergoplatform/ergo/blob/v6.0.8/src/main/resources/mainnet.conf) includes Bitcoin and Ethereum block hashes and contemporary news headlines. The [genesis box](faq.md#background) stores these values in its additional registers. The base file contains different example values.

### foundersPubkeys

The [genesis state builder](https://github.com/ergoplatform/ergo/blob/v6.0.8/src/main/scala/org/ergoplatform/nodeView/state/ErgoState.scala) uses the founder public keys to construct a two-of-three condition for the foundation box. The keys are defined in the [base configuration](https://github.com/ergoplatform/ergo/blob/v6.0.8/src/main/resources/application.conf).
