---
tags:
  - Box
owner: docs
last_reviewed: 2026-12-26
source_of_truth:
  - https://github.com/ergoplatform/sigmastate-interpreter/blob/baa6103112a9d600d061497245fc04aeb2191aba/data/shared/src/main/scala/org/ergoplatform/ErgoBox.scala
  - https://github.com/ergoplatform/sigmastate-interpreter/blob/baa6103112a9d600d061497245fc04aeb2191aba/data/shared/src/main/scala/org/ergoplatform/ErgoBoxCandidate.scala
  - https://github.com/ergoplatform/sigmastate-interpreter/blob/baa6103112a9d600d061497245fc04aeb2191aba/data/shared/src/main/scala/org/ergoplatform/ErgoLikeTransaction.scala
---

# Box Format

In Ergo's protocol, a 'box' is a fundamental entity that encapsulates various types of information. It is not just an unspent transaction output (UTXO) balance, but a versatile container that can hold value, tokens, custom data, and more. This flexibility allows for complex operations, such as running scripts or smart contracts, directly on the blockchain.

## Registers in a Box

A box is composed of **registers**. Each box can have up to 10 registers, denoted as $R_0, R_1, \dots, R_9$. Out of these, four registers are mandatory and contain specific values:

- **$R_0$**: Contains the monetary value of the box, stored as a VLQ-encoded unsigned long.
- **$R_1$**: Contains the serialized guarding script (ErgoTree), which dictates the conditions under which the box can be spent.
- **$R_2$**: Contains tokens, represented as pairs of token identifiers (32 bytes) and their respective amounts (VLQ-encoded integers).
- **$R_3$**: Contains creation metadata. In ErgoScript this is exposed as `creationInfo: (Int, Coll[Byte])`, where the first element is the box's creation height value and the second element is a 34-byte collection containing the 32-byte transaction identifier followed by the 2-byte output index.

Each register is an expression in the Sigma language, meaning every register contains a value of a specific type. These types are defined in [this document](types.md). The value in a register should be a concrete constant value, not a function of a known output type.

### Additional Registers

Optional registers $R_4$ through $R_9$ must be densely packed from $R_4$. For example, a box with $R_6$ must also have $R_4$ and $R_5$. The [serializer](https://github.com/ergoplatform/sigmastate-interpreter/blob/baa6103112a9d600d061497245fc04aeb2191aba/data/shared/src/main/scala/org/ergoplatform/ErgoBoxCandidate.scala#L163-L181) writes the register count followed by each typed value in order. It omits register numbers.

## Box Serialization Format

A [standalone box](https://github.com/ergoplatform/sigmastate-interpreter/blob/baa6103112a9d600d061497245fc04aeb2191aba/data/shared/src/main/scala/org/ergoplatform/ErgoBox.scala#L203-L213) contains a [candidate body](https://github.com/ergoplatform/sigmastate-interpreter/blob/baa6103112a9d600d061497245fc04aeb2191aba/data/shared/src/main/scala/org/ergoplatform/ErgoBoxCandidate.scala#L138-L180) followed by the transaction reference. Fields appear in this order.

- **Monetary Value**: Serialized as a VLQ-encoded unsigned long value.
- **Script Bytes**: The serialized ErgoTree bytes are written directly.
- **Creation Height**: Serialized as a VLQ-encoded unsigned integer.
- **Number of Tokens**: Represented as a one-byte unsigned integer. Each token in the box is a tuple $(token\_identifier, amount)$, where the identifier is 32 bytes and the amount is a VLQ-encoded unsigned long.
- **Additional Registers**: Serialized without any delimiters. The number of non-empty registers is represented as a 1-byte unsigned integer.
- **Transaction Identifier**: A 32-byte identifier of the transaction that created the box.
- **Index of Transaction Output**: Serialized as a VLQ-encoded index of the box in the transaction outputs.

## Box Candidate

A **Box Candidate** is a preliminary version of a box used while a transaction is being built. It contains the same box fields except for the transaction reference data: the transaction ID and output index are not known until the full transaction is formed. The [candidate object's reference register](https://github.com/ergoplatform/sigmastate-interpreter/blob/baa6103112a9d600d061497245fc04aeb2191aba/data/shared/src/main/scala/org/ergoplatform/ErgoBoxCandidate.scala#L74-L81) uses the creation height and 34 zero bytes as a placeholder. Those zero bytes are omitted from the candidate serialization.

After the transaction ID and output position are known, the candidate can be converted into a full box with $R_3$ set to `(creationHeight, transactionId ++ outputIndex)`.

## Transaction Format

An Ergo transaction consists of three parts:

1. **Inputs**: Links to boxes that will be removed from the state during transaction application. Each input consists of:
    - A box ID.
    - A proof for the final Sigma proposition of this box-protecting script.
    - A context extension used during script evaluation.

2. **Data Inputs**: Links to boxes that will not be removed from the state but will be available in the context of regular input scripts. This allows transactions to reference additional data without consuming the box.

3. **Outputs**: New boxes that will be included in the state during transaction application.

### Transaction Serialization

The [transaction serializer](https://github.com/ergoplatform/sigmastate-interpreter/blob/baa6103112a9d600d061497245fc04aeb2191aba/data/shared/src/main/scala/org/ergoplatform/ErgoLikeTransaction.scala#L115-L143) writes the following fields in order. VLQ means variable-length quantity.

1. A VLQ input count, then the spending inputs. Each contains the 32-byte box ID, a VLQ proof length, the proof bytes and the context extension.
2. A VLQ data input count, then the 32-byte IDs of the referenced boxes.
3. A VLQ unsigned integer counting the distinct token IDs **in the outputs**, followed by those 32-byte IDs in order of first occurrence.
4. A VLQ output count, then the output candidates. Each candidate still has a one-byte token count. Its [token entries](https://github.com/ergoplatform/sigmastate-interpreter/blob/baa6103112a9d600d061497245fc04aeb2191aba/data/shared/src/main/scala/org/ergoplatform/ErgoBoxCandidate.scala#L141-L161) use a zero-based VLQ unsigned index into the transaction's token ID list followed by a VLQ amount.

For example, split 129 distinct token IDs across two outputs with 65 entries in the first and 64 in the second. The transaction-wide count of 129 encodes as `81 01` in hexadecimal. The last ID has index 128, encoded as `80 01`. The [box size limit](validation.md) applies to each standalone box with full token IDs.

### Signing a Transaction

The signing message preserves input order, box IDs and context extensions. It uses an empty proof for each spending input. The [transaction ID](https://github.com/ergoplatform/sigmastate-interpreter/blob/baa6103112a9d600d061497245fc04aeb2191aba/data/shared/src/main/scala/org/ergoplatform/ErgoLikeTransaction.scala) is the Blake2b256 hash of this message. Adding the proofs leaves the ID unchanged.
