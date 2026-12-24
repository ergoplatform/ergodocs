---
tags:
  - Voting
---

# Voting Configuration Settings

The [reference node](https://github.com/ergoplatform/ergo/blob/v6.0.8/src/main/scala/org/ergoplatform/settings/VotingTargets.scala) reads miner preferences from `ergo.voting`. These settings affect the votes included in candidate blocks. Changing them on a node that only validates blocks does not cast a vote.

## Rules to Disable

The `rulesToDisable` array contains validation rule IDs associated with a proposed protocol update. These are separate from parameter IDs. The [v6.0.8 mainnet profile](https://github.com/ergoplatform/ergo/blob/v6.0.8/src/main/resources/mainnet.conf) includes the following list for the 6.0 update.

```conf
ergo.voting.rulesToDisable = [215, 409]
```

This is a profile setting. Leave it inherited unless you are deliberately configuring a specific protocol update. Replacing the list with `[]` overrides the supplied list.

## Voting on Soft-Fork

The [candidate generator](https://github.com/ergoplatform/ergo/blob/v6.0.8/src/main/scala/org/ergoplatform/mining/CandidateGenerator.scala) tests whether `ergo.voting.120` equals `1` to request soft-fork support. Setting it to `0` withholds that signal. Signaling also depends on the protocol version, the network's starting height and the voting window. The setting cannot activate a fork by itself.

## Parameter targets

For ordinary parameters, the [voting logic](https://github.com/ergoplatform/ergo/blob/v6.0.8/ergo-core/src/main/scala/org/ergoplatform/settings/Parameters.scala) compares the target with the current value. For example, parameter `1` is the storage fee factor.

```conf
ergo.voting.1 = 1000000
```

This example requests movement toward a value of `1000000`. A higher target requests an increase, a lower target requests a decrease, and an equal target requests no change. The target does not directly set the network value.
