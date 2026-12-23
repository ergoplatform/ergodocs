---
tags:
- Reputation System
- Trust
- Decentralized
- dApp
- Celaut
owner: docs
last_reviewed: 2026-12-23
source_repos:
  - repo: reputation-systems/sigma-reputation-system
    branch: master
    paths:
      - README.md
      - LIBRARY.md
      - src/lib
  - repo: reputation-systems/forum-application
    branch: master
    paths:
      - README.md
source_of_truth:
  - https://github.com/reputation-systems/sigma-reputation-system/blob/master/src/lib/contracts/reputation_proof.es
  - https://reputation-systems.github.io/sigma-reputation-system/
  - https://github.com/reputation-systems/sigma-reputation-system
  - https://github.com/reputation-systems/forum-application
ia_status: directory
---

# Reputation System

## Introduction

The Reputation System is a core component of [Celaut](celaut.md), providing a decentralized, user-driven mechanism for managing trust. It leverages the immutability of the Ergo blockchain and a UTXO-based model to create auditable, tamper-proof reputation proofs. This system replaces centralized reputation platforms with a transparent and verifiable trust layer for Web3 services, agents, and smart contracts.

* [Sigma Reputation System on GitHub](https://github.com/reputation-systems/sigma-reputation-system)
* [Explainer Post on ErgoForum](https://www.ergoforum.org/t/reputation-system/4782)

---

## Why Is This Necessary?

Modern decentralized ecosystems lack a native, trust-based reputation mechanism. Currently, users rely on fragmented sources like social media for trust assessments, which are prone to misinformation and manipulation.

With this system:

1. Trust signals are recorded on-chain and verifiable by anyone.
2. Reputation is subjective and non-consensual; each user can form their own trust graph.
3. Economic incentives are directly tied to reputation quality, ensuring sustainable growth of trustworthy services.

---

## Conceptual Model

The system follows a subjective, non-consensual trust model:

* Alice can trust Bob more than Chris, while Dave might trust Chris more than Bob.
* These relationships are recorded as signed transactions on Ergo, forming a directed graph of trust.

Each trust declaration is stored as a **Reputation Proof** using Ergo’s UTXO model. This ensures immutability and transparency while preserving user control.

---

## Real-World Use Case: Decentralized Marketplaces

In a decentralized version of Airbnb, a host may charge lower prices to guests with higher reputation scores. Unlike centralized platforms, this system allows each host to define their own evaluation criteria—cleanliness, punctuality, or other subjective factors.

---

## Alignment with the [Ergo Manifesto](https://old.ergoplatform.com/en/blog/2021-04-26-the-ergo-manifesto/)

* **Decentralization First**: No universal consensus or token is required.
* **Open and Auditable**: All reputation assignments are stored on-chain and verifiable.
* **Accessible to Regular People**: Simple browser-based and programmatic interfaces.
* **Platform for Contractual Money**: Efficiently reduces switching costs by improving trust discovery.
* **Long-Term Focus**: Built to scale with Celaut’s decentralized economy.

---

## System Design

### Reading a reputation box

The [proof contract](https://github.com/reputation-systems/sigma-reputation-system#22-the-reputation-proof-contract) uses the first token to identify the proof. Its amount is the weight assigned to this opinion. Opinion types are identified by a digest of the formal definition, so adding a type requires no separate NFT.

| Register | How to interpret it |
| --- | --- |
| R4 | Digest of the opinion type’s formal definition. Match it to a known descriptor before interpreting the object. |
| R5 | Object bytes in `raw` mode or their BLAKE2b-256 digest in `digest` mode. A reserve box stores the proof token ID here. |
| R6 | Nested flags `(locked, (object_digest, content_digest))`. The two inner flags select the encodings of R5 and R9 independently. |
| R7 | Owner’s `propositionBytes`. |
| R8 | Polarity of the opinion. `true` means positive. |
| R9 | Inline content when `content_digest` is false. In `id` mode it holds the BLAKE2b-256 digest of content stored separately. |

The [library](https://github.com/reputation-systems/sigma-reputation-system/blob/master/LIBRARY.md) uses the type's formal definition to interpret references. Check `isProofPointer(formal)` for an object declared as `reputation-proof-id`. A 32-byte R5 alone is ambiguous. For types that declare `opinion-id`, `hasOpinionId(formal)` is true and `opinionId(content)` identifies the opinion by the digest of its content bytes. In R9's `id` mode, `fetchByOpinionId` can match that digest directly.

Pass object bytes as a `Uint8Array` or an explicit `{ hex: "..." }`. A plain string could mean either text or hexadecimal and is rejected. An `object_pointer` search considers both R5 encodings. Use `objectKey` to group equivalent objects, and verify any retrieved bytes against the stored digest. The explorer matches R6 as one value, so the library filters individual flags on the client.

### Updating a proof

To assign weight from a reserve, the owner spends an input guarded by the script in R7. The proof outputs must preserve the total proof-token amount and at least the original ERG and other tokens. A locked opinion must be recreated with its subject, flags, polarity and content intact. A separate public top-up path allows an output with the same script, tokens and registers and at least the original ERG.

The [forum application](https://github.com/reputation-systems/forum-application) keeps profiles editable and locks discussion and moderation records. Top-level comments refer to the topic. A reply or spam flag stores the target comment's `opinionId` in R5. A client rebuilding the thread should use that ID even if the box holding the comment has been recreated.

## Integration with [Celaut](celaut.md)

A Celaut client can use opinions about services and peers when choosing where to delegate work. The proof describes what its publisher recorded. Each client chooses which publishers to trust and how to weigh their opinions.

## User Interaction

* **Browser Interface**: [Sigma Reputation System](https://reputation-systems.github.io/sigma-reputation-system/) provides a user-friendly interface to browse, assign, and verify reputation records.

* **Library Integration**: Developers can use the [Reputation System library](https://github.com/reputation-systems/sigma-reputation-system) to build bots and services that interact directly with the reputation system. This supports automated evaluation, staking, and advanced analytics.

In `sigma-reputation-system`, use `fetchProofById` to reconstruct a proof from its unspent boxes. This replaces the older `fetchProfileById` name. Use `fetchAllUserProofs` to list a user's proofs. The Node entry supports unsigned transactions for external signing.

## Security Considerations

* Verify the proof token, contract and descriptor before displaying an opinion. Check externally retrieved content against R9 in digest mode.
* **Subjective Trust**: Users independently define trust relationships without relying on centralized scoring algorithms.
* **Content availability**: A digest lets clients check a copy of external content. It cannot recover a missing copy.

---

## Conclusion

The Sigma Reputation System establishes a robust, decentralized trust infrastructure for Celaut and the broader Web3 ecosystem. By leveraging Ergo’s blockchain and a flexible, user-defined trust model, it creates a more transparent, secure, and efficient marketplace for services, agents, and smart contracts.
