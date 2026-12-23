---
tags:
  - Oracle Pools
  - Oracles
  - EIP-23
  - DeFi
owner: docs
last_reviewed: 2026-05-26
source_repos:
  - repo: ergoplatform/eips
    branch: eip16
    paths:
      - eip-0016.md
  - repo: ergoplatform/oracle-core
    branch: develop
    paths:
      - docs/how_to_bootstrap.md
source_of_truth:
  - https://error1100.github.io/oracle-stats/
  - https://multi-oracle-dashboard.vercel.app/
  - https://github.com/ergoplatform/eips/tree/eip16/eip-0016.md
  - https://github.com/ergoplatform/oracle-core/tree/develop/docs/how_to_bootstrap.md
---

# Oracle Pools Version 2

## Overview

Oracle Pools provide on-chain data feeds for Ergo applications. Version 2 reduces the box complexity and dust issues found in the original Oracle Pool design while keeping the pool box usable as a data input for dApps.

The core implementation is [Oracle Core](https://github.com/ergoplatform/oracle-core), written in Rust.

## Project Status

Oracle Core is maintained as the source implementation for running and bootstrapping Oracle Pool v2 infrastructure. The source repository includes operator documentation, release notes, and a testnet bootstrap guide.

For operators, start with [Bootstrap an Oracle Pool](oracle-bootstrap.md). For a technical specification, read [EIP-0023 Oracle Pool 2.0](https://github.com/ergoplatform/eips/pull/41).

## Why Version 2

The document described below outlines a proposed upgrade to Oracle Pool version 1.0, as presently deployed and detailed in [EIP16](https://github.com/ergoplatform/eips/blob/eip16/eip-0016.md). The necessity for these modifications emerges from several perceived limitations within Oracle Pool v1.0:

1. Excessive dust generation from rewards.
2. Inadequate reward provision (interrelated with point 1).
3. Two distinct types of pool boxes, complicating dApps and the update mechanism.
4. Non-transferability of Oracle tokens, resulting in the permanent locking of oracles. This issue also applies to ballot tokens.

Version 2.0 aims to mitigate these issues.

## Core Design Changes

- **Single Pool Address**: In v2.0, the pool will have only a singular address, known as the *pool address*.
- **Epoch Counter**: To accommodate more complex dApps, the pool box will store an additional counter that increments upon each collection.
- **Compact Pool Box**: The pool box is dissociated from pool management logic, which is now encapsulated within a **refresh** box. This results in a considerably smaller pool box, conducive for use in other dApps.
- **Refresh Box**: This box functions for the collection of data-points.

## Rewards And Tokens

- **Reward in Tokens**: Instead of Ergs, rewards for posting will be issued in tokens. These tokens can be redeemed separately, outside of the protocol.
  - The pool box will emit these reward tokens.
- **No Separate Funding Process**: The pool box will only emit reward tokens and will not distribute Ergs. Consequently, a separate funding process is not required.
- **Reward Accumulation**: To avoid dust, a new box for each reward posting will not be created. Instead, rewards will be directly accumulated within the oracle boxes.
- **Oracle Boxes Used in Collection**: As rewards must be accumulated, the oracle boxes will function as inputs instead of data-inputs when collating individual rates for averaging.
  - These inputs will be spent, creating a copy of the box with the reward.
  - This system enables reward accumulation while maintaining a transaction size akin to the usage of them as data-inputs in v1.0.
  - Additionally, it allows us to delegate part of the reward logic to the oracle boxes.
  - **Note:** The pool box will continue to serve as a data input in other dApps.
- **Transferable Oracle Tokens**: Oracle tokens can be freely transferred among public keys.
- **Updated Mechanism**: The update mechanism in v2.0 will remain similar to v1.0, requiring a threshold number of ballot token holders to vote for an update.
- **Transferable Ballot Tokens**: Analogous to oracle tokens, ballot tokens can be freely transferred between public keys.

### Measure the rewards from one USD pool refresh

How many DORT reward tokens did the oracles receive in [this mainnet refresh](https://api.ergoplatform.com/api/v1/transactions/e54f0e31e087e928c5dee27af2ae8ad8b8379da3acb6386f5519e83d62398ebf)? The eight replacement oracle boxes hold 209,119 units. How much did they already hold?

Save the following as `refresh.py` and run `python3 refresh.py`. It makes one read-only Explorer request. The script identifies boxes by token ID and reads the epoch from the pool’s R5 register. It matches oracle boxes by the public key in R4, so input and output order can differ.

```python
import json
from urllib.request import urlopen

tx_id = "e54f0e31e087e928c5dee27af2ae8ad8b8379da3acb6386f5519e83d62398ebf"
pool_nft = "6a2b821b5727e85beb5e78b4efb9f0250d59cd48481d2ded2c23e91ba1d07c66"
oracle_token = "74fa4aee3607ceb7bdefd51a856861b5dbfa434a8f6c93bfe967de8ed1a30a78"
dort = "ae399fcb751e8e247d0da8179a2bcca2aa5119fff9c85721ffab9cdc9a3cb2dd"

url = f"https://api.ergoplatform.com/api/v1/transactions/{tx_id}"
with urlopen(url, timeout=30) as response:
    tx = json.load(response)


def amount(box, token):
    return sum(a["amount"] for a in box["assets"] if a["tokenId"] == token)


def snapshot(boxes):
    pool, = [box for box in boxes if amount(box, pool_nft)]
    oracles = [box for box in boxes if amount(box, oracle_token)]
    epoch = pool["additionalRegisters"]["R5"]["renderedValue"]
    balances = {}
    for box in oracles:
        key = box["additionalRegisters"]["R4"]["renderedValue"]
        balances[key] = balances.get(key, 0) + amount(box, dort)
    return epoch, amount(pool, dort), balances


before, reserve_in, held_in = snapshot(tx["inputs"])
after, reserve_out, held_out = snapshot(tx["outputs"])
assert held_in.keys() == held_out.keys()
gains = sorted(held_out[key] - held_in[key] for key in held_in)
print(f"Epoch {before} -> {after}")
print(f"Pool spent {reserve_in - reserve_out} DORT")
print(f"Oracles gained {sum(gains)} DORT")
print(gains)
```

You should see the epoch advance from 38401 to 38402. Check both sides of the transfer.

| Boxes | DORT in inputs | DORT in outputs | Change |
| --- | ---: | ---: | ---: |
| Pool | 248,968,002 | 248,967,986 | −16 |
| Oracles | 209,103 | 209,119 | +16 |

Did each oracle gain two units? The last line prints `[1, 2, 2, 2, 2, 2, 2, 3]`. Dividing 16 by eight hides the difference. Summing the outputs alone would count 209,103 units from earlier epochs again.

This example assumes the same oracle keys on both sides of the refresh. If the assertion fails on another transaction, check which keys entered or left before attributing the changes to rewards.

## Operator Resources

- [Oracle Core](https://github.com/ergoplatform/oracle-core): source implementation.
- [Bootstrap an ERG/XAU pool on testnet](https://github.com/ergoplatform/oracle-core/blob/develop/docs/how_to_bootstrap.md): upstream operator guide.
- [Bootstrap an Oracle Pool](oracle-bootstrap.md): ErgoDocs operator guide.
- [Oracle Stats](https://error1100.github.io/oracle-stats/): status page for v2 oracle pools.
- [oracle-stats repository](https://github.com/error1100/oracle-stats): self-hostable monitoring tool.

## Integration And Monitoring

Oracle Stats was described as a lightweight status page for v2 oracle pools. Its main purpose is visualising oracle activity per epoch, simple health status, and transaction monitoring. Active datapoints link to on-chain transactions, while inactive oracles are shown separately.

The [AVL Oracle Pool](https://github.com/cannonQ/AVL-Multi-Oracle-Ergo-Pool) puts multiple feeds in one on-chain AVL tree. The related [AVL Oracle SDK](https://github.com/cannonQ/avl-oracle-sdk) and [multi-oracle dashboard](https://multi-oracle-dashboard.vercel.app/) support integrations and monitoring.

## Recent updates

- `Jan 9`: [Oracle Core v2.0.5](https://github.com/ergoplatform/oracle-core/releases/tag/v2.0.5) shipped with a Coingecko user-agent fix.
- `Jan 10`: [Oracle Core v2.0.6](https://github.com/ergoplatform/oracle-core/releases/tag/v2.0.6) followed with datapoint robustness work and an overlapping datapoint-submit fix.
- `Jan 9` onward: [robustness work](https://github.com/ergoplatform/oracle-core/pull/343) added Coinpaprika and Bitpanda sources and removed CoinCap.
- `Feb-Apr`: [Oracle Stats](https://error1100.github.io/oracle-stats/) went live, with a self-hostable [oracle-stats repository](https://github.com/error1100/oracle-stats).
- `Apr 1`: the [AVL Oracle Pool](https://github.com/cannonQ/AVL-Multi-Oracle-Ergo-Pool) went public on Ergo mainnet after 1,300+ testing epochs, with 20 feeds in one on-chain AVL tree. The related [AVL Oracle SDK](https://github.com/cannonQ/avl-oracle-sdk) and [multi-oracle dashboard](https://multi-oracle-dashboard.vercel.app/) support integrations and monitoring.

The January robustness work was triggered by CoinCap API removal and CoinGecko requiring a user-agent header. Oracle operators should prefer the current Oracle Core release and configured data-source mix rather than relying on a single external price API.

## Background Video

For historical context, see [Oracle Pool v2 | greenhat | Ergoversary Summit 2023](https://youtube.com/watch?v=WeQcUmVUhoI). This is background material, not the latest development source.
