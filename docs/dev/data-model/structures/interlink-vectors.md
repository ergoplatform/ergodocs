---
owner: docs
last_reviewed: 2026-12-28
source_repos:
  - repo: ergoplatform/ergo
    branch: master
    paths:
      - ergo-core/src/main/scala/org/ergoplatform/modifiers/history/header/Header.scala
      - ergo-core/src/main/scala/org/ergoplatform/modifiers/history/popow/NipopowAlgos.scala
      - ergo-core/src/main/scala/org/ergoplatform/nodeView/history/storage/modifierprocessors/ExtensionValidator.scala
  - repo: ergoplatform/sigma-rust
    branch: develop
    paths:
      - ergo-merkle-tree/src/batchmerkleproof.rs
source_of_truth:
  - https://github.com/ergoplatform/ergo/tree/master/ergo-core/src/main/scala/org/ergoplatform/modifiers/history/header/Header.scala
  - https://github.com/ergoplatform/ergo/blob/v6.0.9/ergo-core/src/main/scala/org/ergoplatform/modifiers/history/popow/NipopowAlgos.scala
  - https://github.com/ergoplatform/ergo/blob/v6.0.9/ergo-core/src/main/scala/org/ergoplatform/nodeView/history/storage/modifierprocessors/ExtensionValidator.scala
  - https://github.com/ergoplatform/sigma-rust/tree/develop/ergo-merkle-tree/src/batchmerkleproof.rs
---

# Interlink Vectors in Ergo

## Overview

An interlink vector is a list of **earlier header IDs**. The node stores it in the [block extension](extension-section.md). The [header](https://github.com/ergoplatform/ergo/blob/v6.0.9/ergo-core/src/main/scala/org/ergoplatform/modifiers/history/header/Header.scala) contains the digest of the extension, called `extensionRoot`.

## Purpose of Interlink Vectors

The ordinary parent link points back one block. Interlinks can point much further back. A [NiPoPoW](nipopows.md) can use those references to connect selected headers without sending every intervening header. The client still needs to check the proof.

## Structure of Interlink Vectors

### Key Properties

The first entry after genesis is the genesis header ID. Other entries depend on the proof-of-work levels of previous headers. A smaller proof-of-work hit relative to the required target can qualify a header for a higher [level](https://github.com/ergoplatform/ergo/blob/v6.0.9/ergo-core/src/main/scala/org/ergoplatform/modifiers/history/popow/NipopowAlgos.scala#L65-L77). One ID can occupy multiple positions.

### Example Structure

Suppose `G` is the genesis ID, the parent carries `[G, A, B, C]`, and its own ID is `P`. Each row shows a separate example starting with the same vector.

| Parent level | Child's interlink vector |
| --- | --- |
| 0 | `[G, A, B, C]` |
| 1 | `[G, A, B, P]` |
| 2 | `[G, A, P, P]` |
| 4 | `[G, P, P, P, P]` |

## Implementation in Ergo

### 1. Creating the Interlink Vector

The block immediately following genesis starts with `[G]`. The node [packs the IDs](https://github.com/ergoplatform/ergo/blob/v6.0.9/ergo-core/src/main/scala/org/ergoplatform/modifiers/history/popow/NipopowAlgos.scala#L171-L211) into extension fields whose keys start with `0x01`. A repeated ID needs just one field containing a repeat count and the ID.

### 2. Updating the Interlink Vector

For a non-genesis parent of positive level `L`, [`updateInterlinks`](https://github.com/ergoplatform/ergo/blob/v6.0.9/ergo-core/src/main/scala/org/ergoplatform/modifiers/history/popow/NipopowAlgos.scala#L42-L57) keeps the genesis entry, drops up to `L` entries from the right of the remaining vector and appends `L` copies of the parent's ID. A parent at level zero leaves the vector unchanged.

### 3. Verifying the Chain with Interlink Vectors

When it has the parent header and extension, the [extension validator](https://github.com/ergoplatform/ergo/blob/v6.0.9/ergo-core/src/main/scala/org/ergoplatform/nodeView/history/storage/modifierprocessors/ExtensionValidator.scala#L27-L46) computes the expected vector and compares it with the child's unpacked entries.

### 4. Batch Merkle Proofs and Interlink Vectors

A batch [Merkle proof](merkle-tree-structures.md) can authenticate several packed fields against the same extension root. See the [Rust batch proof implementation](https://github.com/ergoplatform/sigma-rust/blob/develop/ergo-merkle-tree/src/batchmerkleproof.rs).

## Example Usage

For the level-two example, the last two positions in `[G, A, P, P]` share a field with repeat count two. A client checks that field against the header's extension root, then uses the unpacked ID to locate the referenced header.

## Conclusion

A matching extension root confirms which fields the header commits to. Checking the interlink update and comparing candidate chains are separate parts of verification.
