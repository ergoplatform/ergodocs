---
tags:
  - Indexing
  - Custom Indexer
  - SDK
  - Fleet SDK
  - Sigma-Rust
  - Appkit
  - Database
  - Off-Chain
  - Ergowatch
  - Scanner
  - Chain Grabber
  - RocksDB
  - PostgreSQL
owner: docs
last_reviewed: 2026-12-12
source_repos:
  - repo: ergoplatform/explorer-backend
    branch: master
    paths:
      - modules/chain-grabber
      - modules/chain-grabber/src/main/resources/application.conf
  - repo: 4EYESLabs/sigmalok-indexer
    branch: main
    paths:
      - docs/swagger.yaml
      - config.example.yaml
  - repo: nautls/hergmes
    branch: master
    paths:
      - README.md
  - repo: mgpai22/ergo-streaming
    branch: main
    paths:
      - README.md
source_of_truth:
  - https://github.com/ergoplatform/explorer-backend/tree/master/modules/chain-grabber
  - https://github.com/ergoplatform/explorer-backend/tree/master/modules/chain-grabber/src/main/resources/application.conf
  - https://github.com/4EYESLabs/sigmalok-indexer
  - https://api-sigmalok.phoenixfi.app/docs
  - https://github.com/nautls/hergmes
  - https://github.com/mgpai22/ergo-streaming
---

# Indexing Strategy: Building a Custom Indexer

For many production dApps and services on Ergo, building a custom off-chain indexer provides the optimal balance of performance, query flexibility, and control over data. While this approach offers the most power, it also involves the most complexity. However, **leveraging existing tools and frameworks can significantly simplify the process.**

## Concept

A custom indexer is a dedicated service that connects to an Ergo node API, processes blockchain data, and stores relevant information in an optimized database for application queries.

**Core Tasks:**

1. **Connect:** Establish a connection to a trusted Ergo node API ([your own](node-api-direct.md) or a reliable public one).
2. **Fetch:** Retrieve new blocks as they appear on the chain.
3. **Parse:** Decode block, transaction, and box data.
4. **Extract:** Identify and pull out data relevant to your application (e.g., boxes matching specific scripts, token transfers, register values).
5. **Store:** Transform and save the extracted data into your chosen database (e.g., PostgreSQL, RocksDB, MongoDB).
6. **Handle Reorgs:** Detect blockchain reorganizations and update the database accordingly to maintain consistency.

Your application then queries this custom database, benefiting from optimized performance and data structures.

```mermaid
graph LR
    A[Ergo Node API] -->|1. Fetch New Blocks| B(Indexer Service);
    B -->|2. Parse Block/Tx/Box Data| B;
    B -->|3. Extract Relevant Info| B;
    B -->|4. Store in DB| C[(Database)];
    B -->|5. Handle Reorgs| C;
    D[Your Application] -->|6. Query Optimized Data| C;

    style C fill:#ccf,stroke:#333,stroke-width:2px
```

## Leveraging Existing Tools & Frameworks ("Quick Start")

Building an indexer from scratch involves solving several complex problems (like efficient block fetching and robust reorg handling). Before starting from zero, consider adapting existing open-source tools:

* **Ergo Blockchain Scanner (`ergoplatform/scanner`):**
  * **Repository:** [github.com/ergoplatform/scanner](https://github.com/ergoplatform/scanner)
  * **Description:** A foundational project maintained by the Ergo Platform team, designed specifically for scanning the blockchain for boxes matching certain criteria. It handles node communication and reorgs, providing a solid base upon which to build your custom data extraction and storage logic. Adapting this can be significantly faster than implementing the core scanning and reorg logic yourself.
* **Explorer Chain-Grabber (`ergoplatform/explorer-backend`):**
  * **Repository:** [github.com/ergoplatform/explorer-backend/tree/master/modules/chain-grabber](https://github.com/ergoplatform/explorer-backend/tree/master/modules/chain-grabber)
  * **Description:** The module used by the official Ergo Explorer to fetch and initially process chain data. While potentially more complex to adapt than the dedicated scanner, it contains battle-tested logic for interacting with the node and handling chain events.
* **Forking Existing Indexers:** Explore open-source indexers like [ErgoWatch](#ergowatch) or [Pragmaxim's Chain Indexer](#pragmaxims-chain-indexer) (see below). Forking and modifying them to suit your specific data needs can be a viable strategy.

**Key Takeaway:** Don't reinvent the wheel for core functionalities like block fetching and reorg handling if existing, well-maintained tools can provide a foundation.

### Explorer Chain-Grabber Configuration Shape

The Explorer backend chain-grabber config shows the operational pieces a production indexer needs:

```conf
chain-poll-interval = 15s
epoch-poll-interval = 60s
write-orphans = true

network {
  master-nodes = ["http://213.239.193.208:9053"]
}

indexes {
  box-registers = true
  script-constants = true
  block-extensions = true
  ad-proofs = true
  block-stats = true
}

db.url = "jdbc:postgresql://localhost:5432/explorer"
redis-cache.url = "redis://localhost:6380"
```

This is a useful checklist even if you do not run Explorer backend directly: define polling cadence, node sources, orphan/reorg behavior, selected indexes, durable PostgreSQL storage, and cache layer separately.

## Tools & SDKs for Custom Logic

Even when using a framework, you'll likely use SDKs for parsing specific data or implementing custom extraction logic:

* **[Sigma-Rust](sigma-rust.md):** (Rust) Ideal for high-performance parsing and data manipulation within your indexer logic.
* **[Fleet SDK (JS/TS)](fleet.md):** (Node.js) Useful if building the indexer service in JavaScript/TypeScript, particularly for interacting with node APIs and deserializing data.
* **[Appkit (Scala)](appkit.md):** (JVM) Suitable for JVM-based indexers, allowing interaction with node APIs and data processing.

## Database Choices

The choice of database impacts performance, query capabilities, and storage requirements:

* **PostgreSQL:**
  * **Pros:** Mature, robust relational database. Excellent for complex SQL queries, joins, and structured data. Supports JSONB for semi-structured data.
  * **Cons:** Can require more careful schema design; potentially higher storage overhead for very simple key-value lookups compared to NoSQL options.
  * **Used By:** ErgoWatch.
* **RocksDB:**
  * **Pros:** High-performance key-value store optimized for fast reads and writes, especially on SSDs. Efficient storage. Suitable for storing raw blockchain data or simple indexed lookups.
  * **Cons:** Less suited for complex relational queries compared to SQL databases. Often used as an embedded database within the indexer process itself.
  * **Used By:** Pragmaxim's Chain Indexer, Ergo Node (for UTXO state).
* **MongoDB:**
  * **Pros:** Flexible document-oriented database (NoSQL). Good for evolving schemas and storing nested JSON-like data. Scales horizontally well.
  * **Cons:** Less suited for complex relational joins; transaction support can be different from SQL databases.

Choose the database that best matches your indexer's data structure and query patterns.

## Key Challenges & Considerations

* **Initial Sync:** Indexing the entire blockchain history can take a very long time. Strategies include:
  * Starting indexing from a specific recent height if historical data isn't needed.
  * Using database snapshots or pre-synced data dumps if available.
  * Designing the indexer for parallel processing if possible.
* **Reorg Handling:** This is critical for data consistency. The indexer must detect when blocks are invalidated and roll back the corresponding data changes in the database. Using frameworks like `ergoplatform/scanner` often simplifies this significantly.
* **Selective Indexing:** Indexing *everything* can lead to massive storage requirements. Carefully define *only* the data points your application truly needs to query (e.g., only boxes matching specific script templates, only certain register values, only specific token IDs).
* **Infrastructure:** Running the indexer service, the database, and potentially your own Ergo node requires server resources and maintenance.

### Rehearse a chain reorganization in SQLite

What should your index return if the node replaces two blocks? Use Python 3 and its built-in `sqlite3` module to rehearse that change offline. This index stores a block ID and height for each block, plus the transaction IDs found in it. A transaction row belongs to its block, so removing a block also removes its indexed transactions.

The checkpoint below is [Ergo mainnet block 2](https://api.ergoplatform.com/api/v1/blocks/855fc5c9eed868b43ea2c3df99ec17dd9d903187d891e2365a89b98125c994b2). The two branches above it use short, invented IDs to make the fork visible. Each input tuple contains the header's `height`, `id` and `parentId`, followed by the transaction IDs from that block.

Save this complete example as `reorg.py`.

```python
import sqlite3

checkpoint = "855fc5c9eed868b43ea2c3df99ec17dd9d903187d891e2365a89b98125c994b2"
db = sqlite3.connect(":memory:")
db.execute("PRAGMA foreign_keys = ON")
db.execute("CREATE TABLE blocks (height INTEGER PRIMARY KEY, id TEXT UNIQUE NOT NULL)")
db.execute("""
    CREATE TABLE txs (
        id TEXT PRIMARY KEY,
        block_id TEXT NOT NULL REFERENCES blocks(id) ON DELETE CASCADE
    )
""")
with db:
    db.execute("INSERT INTO blocks VALUES (?, ?)", (2, checkpoint))


def replace_after(ancestor_id, branch):
    with db:
        row = db.execute("SELECT height FROM blocks WHERE id = ?", (ancestor_id,)).fetchone()
        if row is None:
            raise ValueError("unknown common ancestor")
        height, parent_id = row[0], ancestor_id
        db.execute("DELETE FROM blocks WHERE height > ?", (height,))
        for new_height, block_id, parent, tx_ids in branch:
            if new_height != height + 1 or parent != parent_id:
                raise ValueError("branch does not extend its parent")
            db.execute("INSERT INTO blocks VALUES (?, ?)", (new_height, block_id))
            db.executemany(
                "INSERT INTO txs VALUES (?, ?)", ((tx_id, block_id) for tx_id in tx_ids)
            )
            height, parent_id = new_height, block_id


def indexed_transactions():
    return [row[0] for row in db.execute("SELECT id FROM txs ORDER BY id")]


old = [(3, "old-3", checkpoint, ["tx-A"]), (4, "old-4", "old-3", ["tx-B"])]
new = [(3, "new-3", checkpoint, ["tx-C"]), (4, "new-4", "new-3", ["tx-D"])]
replace_after(checkpoint, old)
print(indexed_transactions())
replace_after(checkpoint, new)
print(indexed_transactions())
```

Run `python reorg.py`. Both branches end at height 4. The second query shows which transactions survived the switch.

```text
['tx-A', 'tx-B']
['tx-C', 'tx-D']
```

To test an interrupted replacement, append the following code and run the script again. The second candidate block has the wrong parent. The `with db` transaction rolls back both the deletion and the first insert, so the previous index survives.

```python
try:
    replace_after(checkpoint, [old[0], (4, "broken-4", "missing-parent", [])])
except ValueError as error:
    print(error)
else:
    raise AssertionError("inconsistent branch accepted")
assert indexed_transactions() == ["tx-C", "tx-D"]
```

In a running indexer, obtain the selected tip from your node. Follow `parentId` backward until you find a stored block ID, then supply the replacement blocks oldest first to a single database writer. If the two branches share no retained checkpoint, rebuild from an earlier checkpoint. Each transaction row in this example belongs to the block that created it. An index that also records spends must undo changes to outputs created below the fork.

## Existing Solutions & Examples

### ErgoWatch

* **Repository:** [github.com/abchrisxyz/ergowatch](https://github.com/abchrisxyz/ergowatch)
* **Description:** Open-source Rust indexer using `sigma-rust` and PostgreSQL. Good reference for custom indexing patterns.

### Pragmaxim's Chain Indexer

* **Repository:** [github.com/pragmaxim-com/chain-indexer/tree/ergo-boxes](https://github.com/pragmaxim-com/chain-indexer/tree/ergo-boxes)
* **Description:** An emerging, high-performance Rust-based indexer using RocksDB, known for speed even on low-power devices like Raspberry Pis. Demonstrates an alternative database approach.

### Explorer Backends

* Source code for public explorers (e.g., `ergoplatform/explorer-backend`) contains complex indexing logic.

### SigmaSpace

* The [SigmaSpace.io](https://sigmaspace.io/) explorer project has developed its own indexing services, potentially with optimizations worth investigating if their code is available or described elsewhere.

### dApp-Specific Indexers

* [sigmalok-indexer](https://github.com/4EYESLabs/sigmalok-indexer) is a Go indexer for SigmaLok-style mempool and rollback handling. July 2025 dev updates said the SigmaLok contract and contract review were finished, the indexer was complete, and the interface was close to complete. The indexer was described as handling mempool transactions, replacement transactions, non-confirming mempool transactions, and normal rollbacks.
* [hergmes](https://github.com/nautls/hergmes) is a Rust real-time Ergo blockchain data relay that sits in front of an indexed node. It tracks addresses, small-supply tokens and contract templates, serves confirmed boxes through REST (`/v1/addresses/{address}/boxes` and similar routes), and streams new boxes, spends, mempool activity, balance changes and reorgs over WebSocket. It needs a node with `extraIndex = true` and UTXO state (not digest mode), is configured with `hergmes.toml` or the `ERGO_NODE_URL`, `HERGMES_LISTEN_ADDR` and `HERGMES_METRICS_ADDR` environment variables, and can expose Prometheus metrics. It is an independent project, so check its current release before depending on it.
* [Ergo Streaming](https://github.com/mgpai22/ergo-streaming) is a Rust/Kafka service for streaming block, transaction, and mempool events from an Ergo node. Its README is a useful reference for event-topic design, rollback sequencing, RocksDB-backed chain and mempool caches, and operational knobs such as batch size and mempool polling interval.

### Tracking spends with hergmes

Use [`GET /v1/boxes/{boxId}`](https://github.com/nautls/hergmes) for a known box, including a spent one. A `null` value in `spentBy` means the relay sees no spend. Otherwise `spentBy.transactionId` identifies the spending transaction and `spentBy.pending` distinguishes a mempool spend from one included in a block. After a reorganization, retry `503 not_ready` once the relay has rebuilt its mempool view. Do not treat it as a missing box.

Token metadata marked `pending: true` can change if the mint is replaced. Fetch it again after confirmation. Large address histories can be slower on nodes without the proposed [address-specific input and output filters](https://github.com/ergoplatform/ergo/pull/2964). For browser clients, `allow_origins` accepts exact origins and patterns such as `http://localhost:*` for development.

## Alternative: Node API Scanning

For simpler, non-historical use cases, the Ergo Node API offers `/scan` endpoints. These allow you to register criteria (e.g., script templates) and have the node notify you or track boxes matching those criteria *going forward*.

* **Pros:** Much simpler than building a full indexer; less infrastructure needed.
* **Cons:** **Not historical.** Scans only find boxes created *after* the scan is registered. Cannot be used to find past transactions or boxes. Limited query flexibility compared to a custom database.
* **When to Use:** Monitoring for specific *new* boxes or events in real-time, simple notification systems.

## Conclusion

Building a custom indexer offers the most power and flexibility for complex dApps. However, developers should strongly consider **leveraging existing frameworks like `ergoplatform/scanner` or adapting open-source indexers** to avoid rebuilding complex core logic like reorg handling. Choose your tools, SDKs, and database carefully based on your specific needs and performance requirements.
