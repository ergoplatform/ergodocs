---
tags:
  - Storage Rent
  - Demurrage
---
# How to Spend an Expired Ergo Box

Spending an expired Ergo box involves satisfying specific conditions that differ from spending a regular box. The following criteria must be met:

## Conditions for Spending an Expired Box

1. Check the age of the box using the spending block's height and the box's creation height.
2. For the rent path, use an empty spending proof and identify an existing output in the input's context extension.
3. Check the output against the [storage rent rules](rent-fees.md#storage-rent-fee-collection). All other transaction rules still apply.

### Code Snippet for Verifying Storage Fee Duration

The following line of code checks whether the box has been stored for the required minimum duration, comparing the height of the upcoming block (`context.preHeader.height`) with the box's creation height (`context.self.creationHeight`):

```scala
context.preHeader.height - context.self.creationHeight >= Constants.StoragePeriod
```

**Reference**: [ErgoInterpreter.scala, line 73](https://github.com/ergoplatform/ergo/blob/49b9f0fe7d0eba1a5ff81e524353acdd9a3cc6dd/ergo-wallet/src/main/scala/org/ergoplatform/wallet/interpreter/ErgoInterpreter.scala#L73)

### Spending Proof for Expired Boxes

An empty proof is one condition for the [rent-specific validation path](https://github.com/ergoplatform/ergo/blob/c1a69f65df2228ce26b7d1c2360b472ef79fc55c/ergo-wallet/src/main/scala/org/ergoplatform/wallet/interpreter/ErgoInterpreter.scala#L72-L87). An owner can continue to spend an eligible unspent box normally under its guarding script.

### Additional Details for Spending an Expired Box

Context extension variable `127` contains a `Short` index into the spending transaction's outputs. If the input's value exceeds the charge, that index must identify a valid replacement with the original tokens, script and additional registers. When the charge equals or exceeds the box value, the index must still point to an existing output.

### Storage Rent-Specific Handling

1. **Custom Block Candidate Endpoint**
   * Miningcore introduces support for querying custom block candidates that include expired boxes.
   * This is done via a configurable `SrUrl`, which must point to an external service exposing a `/blocks/query` endpoint.
   * This service is not part of the official Ergo node and must be implemented separately.

2. **Integration with Mining Pools**
   * Mining pools using [this fork of Miningcore](https://github.com/K-Singh/miningcore-SR) can use `MiningRequestSRBlockCandidateAsync()` to fetch candidate blocks that account for expired boxes.
   * This enables pools to mine transactions that reclaim storage rent from old, unspent boxes.

3. **Implementation in ErgoClient**
   * The `ErgoClient` class was updated to accept a separate `SrUrl` base address, which it uses only when calling `MiningRequestSRBlockCandidateAsync()`.
   * This method builds a request to `GET {SrUrl}/blocks/query`, expecting a response in the same format as a regular Ergo mining candidate.
   * The actual service must be custom-built to return valid `WorkMessage` objects with expired box logic included.

4. **Spending an Expired Box Affected by Storage Rent**
   * If an expired box cannot cover its calculated rent, the native validation path can consume it fully while naming an existing output index.
   * Additional inputs may be needed for the rest of the transaction, but are not a blanket rent top-up requirement.

### Summary

With these changes, expired Ergo boxes can be properly mined and spent under storage rent conditions. While the Ergo node enforces storage rent rules during validation, v6.0.8 provides native mining-time collection, while external custom-candidate services remain an alternative integration.

## Native Node Collection and Validation

[Reference-client v6.0.8](https://github.com/ergoplatform/ergo/releases/tag/v6.0.8) provides a native collection path: enable `ergo.node.mining`, `ergo.node.extraIndex`, and `ergo.node.storageRentCollection`, then wait for the index to catch up. An external custom-candidate service is an optional integration path rather than a requirement for native collection. Mainnet normally filters empty-proof rent claims from the mempool, so native claims go directly into candidate blocks.

From height `1,885,000`, transaction validation requires distinct values for context-extension variable `127` across inputs that carry it. Separate expired boxes must not share one recreation output index. The rent interpreter also checks the recreation's creation height against the spending height; preserving the old creation height is not enough.

If a box cannot cover its calculated rent, the native rent path can consume it fully while naming an existing output index. There is no general requirement to add another input solely to top up that box's rent. Ordinary transaction conservation, output, and mining-policy rules still apply.

## Proposed Rent Rule Changes

[EIP-53](https://github.com/ergoplatform/eips/pull/110) proposes a grace period for underfunded token/register boxes. [EIP-51](https://github.com/ergoplatform/eips/pull/108) proposes rent-paying refresh within that window, while [EIP-52](https://github.com/ergoplatform/eips/pull/109) includes miner-attested claims. These remain proposals, including open reference implementations; they do not establish an activated grace period or attestation rule. The shipped mempool policy and native collection settings above are separate from those proposed consensus changes.
