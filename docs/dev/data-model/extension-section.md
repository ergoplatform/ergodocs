---
tags:
  - Extension Section
  - Block
  - Data Model
owner: docs
last_reviewed: 2026-12-28
source_repos:
  - repo: ergoplatform/ergo
    branch: master
    paths:
      - ergo-core/src/main/scala/org/ergoplatform/modifiers/history/extension/Extension.scala
      - ergo-core/src/main/scala/org/ergoplatform/modifiers/history/extension/ExtensionCandidate.scala
      - ergo-core/src/main/scala/org/ergoplatform/modifiers/history/extension/ExtensionSerializer.scala
      - ergo-core/src/main/scala/org/ergoplatform/nodeView/history/storage/modifierprocessors/ExtensionValidator.scala
source_of_truth:
  - https://github.com/ergoplatform/ergo/tree/master/ergo-core/src/main/scala/org/ergoplatform/modifiers/history/extension/Extension.scala
  - https://github.com/ergoplatform/ergo/tree/master/ergo-core/src/main/scala/org/ergoplatform/modifiers/history/extension/ExtensionCandidate.scala
  - https://github.com/ergoplatform/ergo/tree/master/ergo-core/src/main/scala/org/ergoplatform/modifiers/history/extension/ExtensionSerializer.scala
  - https://github.com/ergoplatform/ergo/tree/master/ergo-core/src/main/scala/org/ergoplatform/nodeView/history/storage/modifierprocessors/ExtensionValidator.scala
---

# Ergo Block Structure: The Extension Section

*(Back to: [Block Overview](block.md))*

Each Ergo [block](block.md) has a header and several sections. The **extension** contains key-value pairs. The header commits to them through `extensionRoot`, so a client can check an extension against its header.

## Why is the Extension Section Important?

* **Flexibility:** Allows incorporating data that doesn't fit into the core block structure, supporting future [protocol upgrades](governance.md) and application-specific needs.
* **Efficiency:** Enables [nodes](install.md) and clients to download only necessary block sections, optimizing storage, bandwidth, and processing resources.
* **Light Client Support:** Stores essential information like system parameters and [NiPoPoWs](nipopows.md) links, allowing light clients to efficiently validate the blockchain without downloading its full history.

## How Does It Work?

The Extension section is structured as a sequence of key-value pairs with the following characteristics:

* **Key:** exactly 2 bytes. Keys must be unique.
* **Value:** at most 64 bytes.
* **Block validation:** the serialized extension can occupy at most **32 KiB (32,768 bytes)**. Only the genesis block may have an empty extension.
* **Parsing:** the [deserializer](https://github.com/ergoplatform/ergo/blob/v6.0.9/ergo-core/src/main/scala/org/ergoplatform/modifiers/history/extension/ExtensionSerializer.scala#L20-L40) stops at **1 MiB**. A section between the two limits can parse successfully and still fail [block validation](https://github.com/ergoplatform/ergo/blob/v6.0.9/ergo-core/src/main/scala/org/ergoplatform/nodeView/state/ErgoStateContext.scala#L329-L333).

The [node constants](https://github.com/ergoplatform/ergo/blob/v6.0.9/ergo-core/src/main/scala/org/ergoplatform/settings/Constants.scala#L44-L50) name these two bounds `MaxExtensionSize` and `MaxExtensionSizeMax`. The validator checks the size consumed on the wire, including the header ID and the field count.

## Current Uses

The first byte of a key selects its purpose.

| Prefix | Data |
| --- | --- |
| `0x00` | System parameters, such as the maximum block size and minimum box value per byte |
| `0x01` | [Interlink vectors](interlink-vectors.md) for [NiPoPoWs](nipopows.md) |
| `0x02` | [Validation rule](validation.md) settings |

At a voting epoch boundary, nodes use the extension to check [parameter updates](governance.md). The default mainnet voting epoch spans 1,024 blocks.

**Example key-value pair**

The node encodes a numeric parameter with a [two-byte key and a four-byte big-endian value](https://github.com/ergoplatform/ergo/blob/v6.0.9/ergo-core/src/main/scala/org/ergoplatform/settings/Parameters.scala#L228-L236). For example, with the [default minimum of 360 nanoERG per byte](https://github.com/ergoplatform/ergo/blob/v6.0.9/ergo-core/src/main/scala/org/ergoplatform/settings/Parameters.scala#L271-L310), the field has the following encoding.

```text
Key:   0x0002
Value: 0x00000168
```

The [minimum box value](min-fee.md) and a node's minimum transaction fee are separate settings.

## Technical Details

The Extension section is implemented through these core components in the Ergo codebase:

* **[`Extension.scala`](https://github.com/ergoplatform/ergo/blob/master/ergo-core/src/main/scala/org/ergoplatform/modifiers/history/extension/Extension.scala):** Defines the structure and handles creation, serialization, and key-value management.
* **[`ExtensionCandidate.scala`](https://github.com/ergoplatform/ergo/blob/master/ergo-core/src/main/scala/org/ergoplatform/modifiers/history/extension/ExtensionCandidate.scala):** Represents a proposed Extension before block finalization.
* **[`ExtensionSerializer.scala`](https://github.com/ergoplatform/ergo/blob/master/ergo-core/src/main/scala/org/ergoplatform/modifiers/history/extension/ExtensionSerializer.scala):** Manages serialization and deserialization for network transmission and storage.
* **[`ExtensionValidator.scala`](https://github.com/ergoplatform/ergo/blob/master/ergo-core/src/main/scala/org/ergoplatform/nodeView/history/storage/modifierprocessors/ExtensionValidator.scala):** Enforces validation rules and ensures consistency with the blockchain.

## Checking a serialized extension { #potential-enhancements }

For a boundary test, see [ParsedExtensionSizeBoundarySpec](https://github.com/ergoplatform/ergo/blob/v6.0.9/src/test/scala/org/ergoplatform/nodeView/state/ParsedExtensionSizeBoundarySpec.scala). It checks that both direct and deserialized copies of an oversized extension fail when applied to the node state.
