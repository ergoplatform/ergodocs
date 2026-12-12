---
tags:
- Reputation System
- Trust
- Decentralized
- dApp
- Celaut
owner: docs
last_reviewed: 2026-12-12
source_repos:
  - repo: reputation-systems/reputation-system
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
  - https://reputation-systems.github.io/reputation-system/
  - https://github.com/reputation-systems/reputation-system
  - https://github.com/reputation-systems/forum-application
ia_status: directory
---

# Reputation System

## Introduction

The Reputation System is a core component of [Celaut](celaut.md), providing a decentralized, user-driven mechanism for managing trust. It leverages the immutability of the Ergo blockchain and a UTXO-based model to create auditable, tamper-proof reputation proofs. This system replaces centralized reputation platforms with a transparent and verifiable trust layer for Web3 services, agents, and smart contracts.

* [Sigma Reputation System on GitHub](https://github.com/reputation-systems/reputation-system)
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

The [proof contract](https://github.com/reputation-systems/reputation-system#22-the-reputation-proof-contract) uses the first token to identify the proof. Its amount is the weight assigned to this opinion. Opinion types are identified by a digest of the formal definition, so adding a type requires no separate NFT.

| Register | How to interpret it |
| --- | --- |
| R4 | Digest of the opinion type’s formal definition. Match it to a known descriptor before interpreting the object. |
| R5 | Object described by that type. If it equals the proof’s own token ID, the box holds unassigned weight in reserve. |
| R6 | Pair of flags `(locked, id)`. The second flag selects the encoding of R9. |
| R7 | Owner’s `propositionBytes`. |
| R8 | Polarity of the opinion. `true` means positive. |
| R9 | Inline content when `id` is false, otherwise the BLAKE2b-256 digest of content stored separately. |

The [library](https://github.com/reputation-systems/reputation-system/blob/master/LIBRARY.md) recognizes a reference to another proof when the formal declares `object.kind=proof-id`. A 32-byte object on its own is ambiguous.

### Updating a proof

To assign weight from a reserve, the owner spends an input guarded by the script in R7. The proof outputs must preserve the total proof-token amount and at least the original ERG and other tokens. A locked opinion must be recreated with its subject, flags, polarity and content intact. A separate public top-up path allows an output with the same script, tokens and registers and at least the original ERG.

The [forum application](https://github.com/reputation-systems/forum-application) uses unlocked profiles so an author can edit a profile. Discussions, comments and spam flags use locked boxes. Clients build threads and apply moderation policies off-chain.

## Integration with [Celaut](celaut.md)

A Celaut client can use opinions about services and peers when choosing where to delegate work. The proof describes what its publisher recorded. Each client chooses which publishers to trust and how to weigh their opinions.

## User Interaction

* **Browser Interface**: [Sigma Reputation System](https://reputation-systems.github.io/reputation-system/) provides a user-friendly interface to browse, assign, and verify reputation records.

* **Library Integration**: Developers can use the [Reputation System library](https://github.com/reputation-systems/reputation-system) to build bots and services that interact directly with the reputation system. This supports automated evaluation, staking, and advanced analytics.

The current library also documents `fetchProfileById`, which reconstructs a complete profile from the unspent boxes for a reputation token. Its Node entry adds a signer abstraction for the browser wallet, a standard BIP-39/BIP-32 mnemonic signer compatible with Nautilus derivation, and an unsigned transaction mode for external signing. The repository also includes an MCP server with read operations plus profile and opinion publishing; configure and review signer credentials before using it with real funds.

## Security Considerations

* Verify the proof token, contract and descriptor before displaying an opinion. Check externally retrieved content against R9 in digest mode.
* **Subjective Trust**: Users independently define trust relationships without relying on centralized scoring algorithms.
* **Content availability**: A digest lets clients check a copy of external content. It cannot recover a missing copy.

---

## Conclusion

The Sigma Reputation System establishes a robust, decentralized trust infrastructure for Celaut and the broader Web3 ecosystem. By leveraging Ergo’s blockchain and a flexible, user-defined trust model, it creates a more transparent, secure, and efficient marketplace for services, agents, and smart contracts.
