---
tags:
  - Governance
  - Mining
  - Voting
  - Soft Fork
  - Forking
---

# Governance

Ergo's governance model is designed to facilitate network upgrades and parameter adjustments through a decentralized voting mechanism among miners. This approach ensures the long-term economic stability and adaptability of the Ergo network.

Ergo implements various measures to prevent disruptive hard forks, such as pushing complexity to the application layer and enabling many features to be implemented via soft-forks. For more information on Ergo's forking mechanism, see the [Forking](forking.md) page.

Miners can vote on [individual protocol parameters](voting.md#parameters-table). An ordinary change needs a majority of blocks in a voting epoch. The standard [soft-fork process](soft-fork.md#voting-process) requires support in more than 90% of blocks over 32 epochs, followed by a 32-epoch activation delay.

See [Voting](voting.md) for the vote identifiers and [Voting Configuration Settings](conf-voting.md) for node configuration.
