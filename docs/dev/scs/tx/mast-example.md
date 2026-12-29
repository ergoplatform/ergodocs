---
tags:
  - ErgoScript
  - Smart Contracts
  - MAST
  - Merkleized Abstract Syntax Trees
  - Tutorial
  - Advanced
  - Multi-Stage Contracts
  - executeFromVar
  - Merkle Proof
owner: docs
last_reviewed: 2026-12-29
source_repos:
  - repo: ergoplatform/sigmastate-interpreter
    branch: develop
    paths:
      - sc/shared/src/test/scala/sigmastate/utxo/examples/MASTExampleSpecification.scala
source_of_truth:
  - https://github.com/ergoplatform/sigmastate-interpreter/blob/develop/sc/shared/src/test/scala/sigmastate/utxo/examples/MASTExampleSpecification.scala
---
# Tutorial: Merkleized Abstract Syntax Trees (MAST) in Ergo

A contract can have several ways to spend the same box. A Merkleized Abstract Syntax Tree (MAST) lets the spender reveal one branch and prove it belongs to the set the creator committed to. The other branches can stay off-chain.

## Concept

Consider four alternatives, labelled A through D. Alice can sign, Bob can sign, a height condition can be met, or a group can supply multiple signatures. Hash each serialized condition and combine the four hashes in a [Merkle tree](merkle-tree-structures.md). The box must commit to the root and enforce two checks at spending time.

1. The supplied branch belongs to the committed set.
2. That branch's spending condition is satisfied.

A proof of membership alone would allow anyone who knows a branch and its proof to spend the box.

## Visual Representation

```mermaid
graph TD
    A["Root hash"] --> B["Parent of A and B"]
    A --> C["Parent of C and D"]
    B --> D1["Hash A (Alice)"]
    B --> E1["Hash B (Bob)"]
    C --> F1["Hash C (timelock)"]
    C --> G1["Hash D (multisig)"]

    style D1 fill:#f9f,stroke:#333,stroke-width:2px
    style E1 fill:#bbf,stroke:#333,stroke-width:2px
    style F1 fill:#bfb,stroke:#333,stroke-width:2px
    style G1 fill:#fbf,stroke:#333,stroke-width:2px
```

This illustration uses four leaves. The root commits to all four branches.

When spending using Alice's condition (Hash A), only the necessary path needs to be revealed:

```mermaid
graph TD
    A["Root hash"] --> B["Parent of A and B"]
    A --> C["Parent of C and D (from proof)"]
    B --> D1["Hash A (Alice)"]
    B --> E1["Hash B (from proof)"]

    style A fill:#afa,stroke:#333,stroke-width:2px
    style B fill:#afa,stroke:#333,stroke-width:2px
    style D1 fill:#afa,stroke:#333,stroke-width:2px
    style C fill:#bbf,stroke:#333,stroke-width:2px
    style E1 fill:#bbf,stroke:#333,stroke-width:2px

    subgraph Computed ["Alice’s branch and reconstructed path"]
        A
        B
        D1
        AliceScriptBytes["Alice's branch bytes"]
    end
    subgraph Siblings ["Siblings from the proof"]
        C
        E1
    end

    AliceScriptBytes -->|blake2b256| D1
```

For Alice’s branch, the proof supplies hash B and the parent hash of C and D, along with their positions. It does not require the scripts for B, C or D.

## Benefits

The locking script can stay small as the set grows. A spend still has to carry a branch and a proof, so a small contract with just a few alternatives may be simpler and cheaper to encode directly.

## Comparison: Traditional vs. MAST Execution

| | Direct contract | MAST |
|---|---|---|
| In the box | All conditions | Commitment and verification logic |
| Required to spend | Data satisfying the contract | Selected branch, membership proof and data satisfying the branch |
| What others can inspect | All branches | The revealed branch and proof, plus public transaction data |
| Off-chain preparation | Build the contract | Also retain the branches and enough data to generate proofs |

## ErgoScript MAST Example (with Proof Verification)

The [interpreter's ErgoScript example](https://github.com/ergoplatform/sigmastate-interpreter/blob/v6.0.10/sc/shared/src/test/scala/sigmastate/utxo/examples/MASTExampleSpecification.scala#L193-L253) uses a read-only [AVL+ tree](avl.md) with five branches. Its authenticated lookup serves the same purpose as the path in the diagram, but the proof formats differ.

Each branch is a Boolean expression comparing a fixed byte string with the value in context variable `23`. The verifier takes the following inputs for the box being spent.

| Location | Type | Contents |
|---|---|---|
| `SELF.R4` | `AvlTree` | The committed digest and tree parameters |
| Context variable `21` | `Coll[Byte]` | Serialized Boolean expression |
| Context variable `22` | `Coll[Byte]` | AVL+ lookup proof for the hash of that expression |
| Context variable `23` | `Coll[Byte]` | The bytes the chosen expression checks |

With the test's variable IDs substituted, the spending condition is equivalent to the following.

```ergoscript
{
  val branch = getVar[Coll[Byte]](21).get
  val proof = getVar[Coll[Byte]](22).get
  val tree = SELF.R4[AvlTree].get
  val member = tree.get(blake2b256(branch), proof).isDefined
  val accepted = executeFromVar[Boolean](21)
  sigmaProp(accepted) && member
}
```

Both checks refer to the same bytes at ID `21`. The contract checks membership against the tree in the input box. Substituting a tree supplied by the spender would let them choose the set of allowed branches.

## Practical Implementation Steps (Off-Chain)

1. Build each Boolean expression and serialize it with `ValueSerializer.serialize`. Keep the exact bytes. The [interpreter reads an expression](https://github.com/ergoplatform/sigmastate-interpreter/blob/v6.0.10/interpreter/shared/src/main/scala/sigmastate/interpreter/Interpreter.scala#L94-L121), so passing a complete [ErgoTree](ergotree.md) with its header, such as `getErgoTree.bytes`, uses the wrong format.
2. Insert each serialized expression into the authenticated dictionary under its 32-byte `blake2b256` hash. Finish the insertions and use the resulting digest to construct the read-only `AvlTree` value for R4.
3. To spend, look up the selected hash on the prover side and generate the proof against the same digest. Put the branch, proof and comparison bytes into that input's context extension.
4. Prove and verify the transaction. In the [test fixture](https://github.com/ergoplatform/sigmastate-interpreter/blob/v6.0.10/sc/shared/src/test/scala/sigmastate/utxo/examples/MASTExampleSpecification.scala#L226-L253), the interpreter receives the proposition separately. A real box must be locked by the verifier itself.

## Security Considerations

- The example deliberately reveals a value. Context extensions travel with the transaction, and the selected expression contains the value it expects. Never put private keys or reusable secrets there.
- Match the serialized result type to `executeFromVar[T]`. The example uses `Boolean`. A branch returning `SigmaProp` needs a [matching expression and type](https://github.com/ergoplatform/sigmastate-interpreter/blob/v6.0.10/sc/shared/src/test/scala/sigmastate/utxo/BasicOpsSpecification.scala#L3852-L3861).
- The interpreter [substitutes deserialized expressions before evaluation](https://github.com/ergoplatform/sigmastate-interpreter/blob/v6.0.10/interpreter/shared/src/main/scala/sigmastate/interpreter/Interpreter.scala#L145-L158). Do not rely on the order of an `&&` expression to guard malformed bytes. Check validation cost and transaction size using realistic proofs.
- Test the failure cases too. Change the proof, choose a branch outside the tree or supply a value that fails the selected expression. None should authorize a spend.

## Merkleized Finite State Machines (MFSMs)

A [finite state machine](fsm-example.md) can commit to a set of allowed transitions in the same way. If R4 holds the tree, use a different register for the current state. Each transition must constrain the successor box, including its state, locking script and any commitment that should persist. Membership by itself says nothing about the successor.

## Resources & Examples

* **Specifications in `sigmastate-interpreter`:**
  * [`MASTExampleSpecification.scala`](https://github.com/ergoplatform/sigmastate-interpreter/blob/develop/sc/shared/src/test/scala/sigmastate/utxo/examples/MASTExampleSpecification.scala): Provides Scala code demonstrating MAST concepts in a testing context.
* **Related Primitives:**
  * [Context Extension (`getVar`, `executeFromVar`)](lang-spec.md#PredefinedFunctions)
  * [Register Execution (`executeFromSelfReg`)](lang-spec.md#PredefinedFunctions)
* **Conceptual Docs:**
  * [Merkle Trees](merkle-tree-structures.md)
