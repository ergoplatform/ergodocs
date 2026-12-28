---
tags:
- P2P
owner: docs
last_reviewed: 2026-12-28
source_repos:
  - repo: ergoplatform/ergo
    branch: master
    paths:
      - ergo-core/src/main/scala/org/ergoplatform/modifiers
      - ergo-core/src/main/scala/org/ergoplatform/network/message/InvSpec.scala
      - ergo-core/src/main/scala/org/ergoplatform/network/message/ModifiersSpec.scala
      - ergo-core/src/main/scala/org/ergoplatform/network/message/RequestModifierSpec.scala
source_of_truth:
  - https://github.com/ergoplatform/ergo/tree/master/ergo-core/src/main/scala/org/ergoplatform/modifiers
  - https://github.com/ergoplatform/ergo/tree/master/ergo-core/src/main/scala/org/ergoplatform/network/message/InvSpec.scala
  - https://github.com/ergoplatform/ergo/tree/master/ergo-core/src/main/scala/org/ergoplatform/network/message/ModifiersSpec.scala
  - https://github.com/ergoplatform/ergo/tree/master/ergo-core/src/main/scala/org/ergoplatform/network/message/RequestModifierSpec.scala
---

# Modifier Exchange

In Ergo's P2P protocol, blocks and transactions are referred to as "modifiers". Modifiers are transmitted between nodes as part of the network synchronization process. The Modifier Exchange process encompasses the protocols and systems in place to exchange this information efficiently and securely across the network.

## Understanding Modifiers

Modifiers are fundamental elements in the Ergo network that represent either blocks or transactions. They are crucial for maintaining the state of the blockchain and are exchanged between nodes during the network synchronization process.

In the Ergo source code, modifiers are represented in a hierarchical structure that differentiates between various types of data exchanged in the network. These include block sections, transactions, and other consensus-critical data.

Modifier serialization can be version-aware. For example, `BlockTransactions` writes a block-version marker for block versions greater than 1 and uses versioned transaction serializers from protocol version 6.0 onward. Peers exchange the serialized modifier bytes, so compatibility depends on both the modifier type ID and the versioned serializer for that modifier.

For specific implementation details, refer to the following:

- **AbstractModifier**: The base trait for all modifiers.
- **Block Sections**: Which include key parts of blocks like `Header`, `BlockTransactions`, `ADProofs`.
- **Transactions**: Represented by the `ErgoTransaction` class.

For more details, see the [Ergo Modifiers](https://github.com/ergoplatform/ergo/tree/master/ergo-core/src/main/scala/org/ergoplatform/modifiers) directory on GitHub.

## Modifier Exchange Process

The Modifier Exchange process involves several steps:

1. **Inventory Transmission (Inv)**: A node sends an Inv message to its peers to inform them about the new modifiers it has. This message contains identifiers for the modifiers, allowing peers to determine whether they need any of the new data.
        - **Code Reference**: The `InvSpec` class in the [network/message](https://github.com/ergoplatform/ergo/blob/master/ergo-core/src/main/scala/org/ergoplatform/network/message/InvSpec.scala) directory handles the construction and parsing of Inv messages.

2. **Modifier Request (RequestModifier)**: Upon receiving an Inv message, a node sends a RequestModifier message to request the new modifiers it does not yet possess. This helps nodes synchronize with the most recent state of the blockchain.
        - **Code Reference**: The `RequestModifierSpec` class in the [network/message](https://github.com/ergoplatform/ergo/blob/master/ergo-core/src/main/scala/org/ergoplatform/network/message/RequestModifierSpec.scala) directory defines how these requests are structured and transmitted.

3. **Modifier Delivery (Modifier)**: The node that initially sent the Inv message responds with a Modifier message that delivers the requested modifiers. This message contains the actual data (e.g., block sections, transactions) needed by the requesting node.
        - **Code Reference**: The `ModifiersSpec` class in the [network/message](https://github.com/ergoplatform/ergo/blob/master/ergo-core/src/main/scala/org/ergoplatform/network/message/ModifiersSpec.scala) directory is responsible for managing the delivery of modifiers.

The reference node derives its global P2P frame cap from the modifier limit: `MessageConstants.MaxMessageSize` is twice `ModifiersSpec.maxMsgSizeWithReserve`, while that reserve is four times the base modifier-message limit. Implementations should follow the current constants instead of hard-coding the former 16 MiB value.

The [reference parser](https://github.com/ergoplatform/ergo/blob/v6.0.9/ergo-core/src/main/scala/org/ergoplatform/network/message/ModifiersSpec.scala#L58-L65) accepts a legacy `Modifier` response containing zero objects. The requester treats it as a missing delivery and can retry.

## Source Code

For a deeper understanding of how modifiers are implemented and managed in the Ergo network, you can explore the following key components in the Ergo repository:

- **[src/main/scala/org/ergoplatform/modifiers](https://github.com/ergoplatform/ergo/tree/master/ergo-core/src/main/scala/org/ergoplatform/modifiers)**: This directory contains the core classes and traits defining the different types of modifiers in the Ergo blockchain.
- **[InvSpec.scala](https://github.com/ergoplatform/ergo/blob/master/ergo-core/src/main/scala/org/ergoplatform/network/message/InvSpec.scala)**: Handles the inventory message (Inv) specification.
- **[RequestModifierSpec.scala](https://github.com/ergoplatform/ergo/blob/master/ergo-core/src/main/scala/org/ergoplatform/network/message/RequestModifierSpec.scala)**: Manages the request for specific modifiers.
- **[ModifiersSpec.scala](https://github.com/ergoplatform/ergo/blob/master/ergo-core/src/main/scala/org/ergoplatform/network/message/ModifiersSpec.scala)**: Oversees the structure and delivery of modifier messages.

By exploring these files, you can gain a comprehensive understanding of how modifiers are exchanged and synchronized across nodes in the Ergo network.

## Retryable Transaction Section Mismatches

The reference node checks a transaction section's version against its header before accepting it. Wrong-version bytes can arrive under the correct section ID, so rejection must leave that ID downloadable rather than permanently invalidating the block's required data. A section received before its header is available also remains retryable. Peer penalties and retry state are separate; see [Block Header](block-header.md) for the correspondence rule.
