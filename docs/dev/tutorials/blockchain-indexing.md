---
tags:
  - Indexing
  - Blockchain Data
  - API
  - Explorer
  - Node
  - SDK
  - Fleet SDK
  - Sigma-Rust
  - Appkit
  - Tutorial
  - Off-Chain
  - Ergowatch
owner: docs
last_reviewed: 2026-12-12
source_repos:
  - repo: FlyingPig5/Ergo-node-explorer
    branch: main
    paths:
      - README.md
  - repo: jellymlg/nodeview.xyz
    branch: master
    paths:
      - README.md
  - repo: andrehafner/indexed_node_explorer_replacement
    branch: main
    paths:
      - README.md
  - repo: 4EYESLabs/sigmalok-indexer
    branch: main
    paths:
      - docs/swagger.yaml
      - config.example.yaml
  - repo: nautls/hergmes
    branch: master
    paths:
      - README.md
source_of_truth:
  - https://github.com/FlyingPig5/Ergo-node-explorer
  - https://github.com/jellymlg/nodeview.xyz
  - https://github.com/andrehafner/indexed_node_explorer_replacement
  - https://github.com/4EYESLabs/sigmalok-indexer
  - https://github.com/nautls/hergmes
---

# Indexing Ergo Blockchain Data

Accessing and processing blockchain data efficiently is crucial for building responsive dApps, wallets, analytics tools, and other off-chain services on Ergo. Simply querying a live node for every piece of information can be slow and resource-intensive. Indexing involves processing blockchain data (blocks, transactions, boxes) and storing it in a readily queryable format (like a database) optimized for your application's specific needs.

This guide provides an overview and comparison of different strategies for indexing Ergo data.

## Why Index?

* **Performance:** Querying a pre-built index (e.g., a database) is typically much faster than repeatedly querying the node's API, especially for complex lookups.
* **Data Aggregation:** Indexers can aggregate data across multiple blocks or transactions (e.g., calculate total volume for a token, track historical balances).
* **Custom Data Structures:** You can structure the indexed data precisely how your application needs it, simplifying application logic.
* **Reduced Node Load:** Offloads complex queries from the Ergo node.

## Indexing Strategies Overview

There are three primary approaches to accessing indexed blockchain data:

1. **[Using Public Explorer APIs](explorer-apis.md):** Leverage the APIs provided by public blockchain explorers. Easiest to start, but relies on third parties and has limitations.
2. **[Querying Your Own Node's API Directly](node-api-direct.md):** Run your own node and query its REST API. Offers control but node APIs aren't optimized for complex queries.
3. **[Building a Custom Indexer with SDKs](custom-indexer.md):** Develop a dedicated service to process blocks from your node and store relevant data in an optimized database. Most flexible and performant, but requires significant development effort.

## Choosing the Right Strategy

The best approach depends on your application's specific requirements:

| Need                        | [Explorer API](explorer-apis.md) | [Node API Direct](node-api-direct.md) | [Custom Indexer](custom-indexer.md) |
| :-------------------------- | :----------------------------------------------------: | :---------------------------------------------------------: | :-------------------------------------------------------: |
| Simple Balance/Tx Lookup    |                           ✅                           |                             ⚠️¹                            |                            ✅                             |
| High Query Volume           |                           ❌                           |                             ✅                            |                            ✅                             |
| Complex/Custom Queries      |                           ❌                           |                             ❌                            |                            ✅                             |
| Aggregated/Historical Data  |                           ⚠️²                          |                             ❌                            |                            ✅                             |
| Real-time Data Sensitivity  |                           ⚠️³                          |                             ✅                            |                            ⚠️⁴                           |
| Development Effort          |                          Low                           |                          Medium                           |                           High                            |
| Infrastructure Required     |                          Low                           |                           High⁵                           |                         High⁵⁺⁶                         |
| Control & Trust             |                          Low                           |                           High                            |                           High                            |

**Notes:**
¹ Node API can be slow for historical lookups.
² Depends on the specific explorer's capabilities.
³ Explorer data might have slight delays.
⁴ Indexer needs time to process new blocks.
⁵ Requires running an Ergo node.
⁶ Requires running the indexer service and database.

For many non-trivial applications, building a **[Custom Indexer](custom-indexer.md)** provides the best balance of performance, flexibility, and control, despite the higher initial development effort. Explore the linked pages for more details on each strategy.

Recent community prototypes worth reviewing before starting a new explorer/indexer include [Ergo-node-explorer](https://github.com/FlyingPig5/Ergo-node-explorer), [nodeview.xyz](https://github.com/jellymlg/nodeview.xyz), an [indexed node explorer replacement](https://github.com/andrehafner/indexed_node_explorer_replacement), [sigmalok-indexer](https://github.com/4EYESLabs/sigmalok-indexer), and [hergmes](https://github.com/nautls/hergmes), a real-time relay with REST box reads and WebSocket updates for addresses, small-supply tokens and contract templates. These are independent projects, so check each repository's current status before depending on it.

For wallets, distinguish confirmed outputs from what the relay sees as spendable now. [hergmes](https://github.com/nautls/hergmes) serves confirmed boxes at `GET /v1/addresses/{address}/boxes`. Its `/boxes/spendable` variant subtracts pending spends and includes pending outputs. A mempool replacement or reorganization can reverse those changes. See [Custom Indexer](custom-indexer.md) for tracking individual spends.
