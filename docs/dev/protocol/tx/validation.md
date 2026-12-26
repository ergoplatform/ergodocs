---
owner: docs
last_reviewed: 2026-12-26
source_of_truth:
  - https://github.com/ergoplatform/ergo/blob/c1a69f65df2228ce26b7d1c2360b472ef79fc55c/ergo-core/src/main/scala/org/ergoplatform/modifiers/mempool/ErgoTransaction.scala
  - https://github.com/ergoplatform/ergo/blob/c1a69f65df2228ce26b7d1c2360b472ef79fc55c/ergo-wallet/src/main/scala/org/ergoplatform/wallet/boxes/ErgoBoxAssetExtractor.scala
  - https://github.com/ergoplatform/sigmastate-interpreter/blob/baa6103112a9d600d061497245fc04aeb2191aba/core/shared/src/main/scala/sigma/data/SigmaConstants.scala
---

# Transaction Validation Rules

The Ergo v6.0.8 reference node checks a transaction on its own, then checks it against the boxes and blockchain context. The figures below are validation limits. A transaction must also fit the block's size and cost budgets, and nodes can apply additional [mempool policies](min-fee.md).

## Stateless checks

The [stateless validator](https://github.com/ergoplatform/ergo/blob/c1a69f65df2228ce26b7d1c2360b472ef79fc55c/ergo-core/src/main/scala/org/ergoplatform/modifiers/mempool/ErgoTransaction.scala#L91-L101) checks the structure of the transaction without looking up any boxes.

- There must be at least one spending input and one output. Data inputs are optional.
- Spending inputs, data inputs and outputs each have a separate maximum count of 32,767. Spending inputs must be distinct.
- Output ERG values must be non-negative and their sum must fit in a signed 64-bit integer. The minimum value of each box is checked later.

## Stateful checks

The [stateful validator](https://github.com/ergoplatform/ergo/blob/c1a69f65df2228ce26b7d1c2360b472ef79fc55c/ergo-core/src/main/scala/org/ergoplatform/modifiers/mempool/ErgoTransaction.scala#L360-L454) resolves the spending inputs and [data inputs](read-only-inputs.md) and checks them in context. Data inputs supply information without contributing ERG or tokens to the transaction.

- **ERG balance.** The sum of the spending input values must equal the output sum, including fees and change. The sum must not overflow.
- **Output boxes.** Each [serialized box](https://github.com/ergoplatform/ergo/blob/c1a69f65df2228ce26b7d1c2360b472ef79fc55c/ergo-core/src/main/scala/org/ergoplatform/modifiers/mempool/ErgoTransaction.scala#L164-L177) must meet the current minimum value per byte and fit in 4,096 bytes. The script also has a 4,096-byte limit and shares the box's space with all other fields. Under the current creation-height rules, an output cannot predate the newest spending input or be dated after the spending block.
- **Tokens.** Each token entry must have a positive amount. The [asset extractor](https://github.com/ergoplatform/ergo/blob/c1a69f65df2228ce26b7d1c2360b472ef79fc55c/ergo-wallet/src/main/scala/org/ergoplatform/wallet/boxes/ErgoBoxAssetExtractor.scala#L11-L38) allows at most 255 entries per box and checks for overflow when summing amounts by ID. A full token ID takes 32 bytes, so the [box size limit](https://github.com/ergoplatform/sigmastate-interpreter/blob/baa6103112a9d600d061497245fc04aeb2191aba/core/shared/src/main/scala/sigma/data/SigmaConstants.scala#L24-L45) is tighter in practice. The transaction can distribute tokens across several outputs.
- **Issuance and burning.** Under the [asset preservation rule](https://github.com/ergoplatform/ergo/blob/c1a69f65df2228ce26b7d1c2360b472ef79fc55c/ergo-core/src/main/scala/org/ergoplatform/modifiers/mempool/ErgoTransaction.scala#L187-L226), outputs can contain fewer units of an asset than inputs. Only the ID of the first spending input can identify a newly issued token. Scripts and protocol-specific checks can impose further conditions.
- **Spending and cost.** Each spending input must satisfy its spending conditions or an applicable [storage rent rule](rent-spending.md). The cost of processing inputs, data inputs, outputs, token entries and script execution counts towards the block's validation budget.

From height 1,885,000, the node permits at most [one repeated pair of data inputs](read-only-inputs.md). It also [checks for distinct values](https://github.com/ergoplatform/ergo/blob/c1a69f65df2228ce26b7d1c2360b472ef79fc55c/ergo-core/src/main/scala/org/ergoplatform/modifiers/mempool/ErgoTransaction.scala#L462-L476) of context extension variable `127` across the spending inputs that supply it.

## Full-Block Validation Rules

A node verifying transactions checks the block header and processes transactions in block order. A transaction can spend an output of an earlier transaction in the same block. It cannot spend an output that has already been consumed or one created later in the block.

The resulting state must match the header's state root. A [UTXO node](https://github.com/ergoplatform/ergo/blob/c1a69f65df2228ce26b7d1c2360b472ef79fc55c/src/main/scala/org/ergoplatform/nodeView/state/UtxoState.scala#L139-L202) applies the changes to its local state and checks the state and proof commitments. A [digest node](https://github.com/ergoplatform/ergo/blob/c1a69f65df2228ce26b7d1c2360b472ef79fc55c/src/main/scala/org/ergoplatform/nodeView/state/DigestState.scala#L64-L89) uses the supplied proof to verify the transition. See [emission](emission.md) for the reward schedule.
