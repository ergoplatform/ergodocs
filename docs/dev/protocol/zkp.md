---
tags:
  - Sigma protocols
  - Zero-Knowledge Proofs
  - Privacy
owner: docs
last_reviewed: 2026-05-26
source_repos:
  - repo: a-shannon/ergo-research
    branch: main
    paths:
      - papers/curve-trees
source_of_truth:
  - https://github.com/a-shannon/ergo-research/tree/main/papers/curve-trees
  - https://github.com/ergoplatform/eips/pull/103
---

# Understanding Zero-Knowledge Proofs and Sigma protocols

Ergo provides superior access to ***discrete log-based* zero-knowledge proofs**, but what exactly is a zero-knowledge proof?

Imagine you find a phone in a bar and someone claims it's theirs. They can prove it by hiding the screen, entering the unlock code, and then showing the unlocked screen. They've proven ownership without revealing any sensitive information, such as the unlock code. This is the essence of a zero-knowledge proof.

In the realm of [cryptography](crypto.md), zero-knowledge proofs are crucial for maintaining secrets. They're widely used in [digital signatures](crypto.md#sigma-protocols), a tool used by millions daily. In essence, a digital signature says:

> *' This message proves I know the private key associated with this public key – but I'm not revealing the private key itself'.*

## Sigma protocols: Efficient and Composable Proofs

Among the myriad of zero-knowledge protocols, a sub-class known as [**Sigma protocols**](sigma.md) (Σ-protocols or *Generalized Schnorr Proofs*) stands out for its efficiency and composability.

> [**ErgoScript**](ergoscript.md) is the language used to specify the conditions under which currency can be spent. It is flexible enough to allow for [ring signatures](ring.md), [multi-signatures](threshold.md), multiple currencies, [atomic swaps](atomic.md), self-replicating scripts, and long-term computation.

Currently, the two Sigma protocols in use are [proof of discrete log](schnorr.md) and proof of [Diffie-Hellman tuple](diffie.md).

## Recent updates

- Bulletproofs range-proof verification moved from issue/example work into the [sigmastate-interpreter 6.0.4 candidate](https://github.com/ergoplatform/sigmastate-interpreter/pull/1115).
- [Curve Trees](https://github.com/a-shannon/ergo-research/tree/main/papers/curve-trees) research explored native Curve Trees verification on Ergo L1 using Sigma 6.0 `UnsignedBigInt` modular arithmetic. A [prototype](https://github.com/a-shannon/ergo-curve-trees) was deployed and verified on testnet.
- The Curve Trees research notes were reorganized in February 2026 and updated for a V6 approach that replaces an anti-griefing bond with deterministic off-chain simulation, with added empirical validation and Pippenger-optimization notes.
- Curve Trees still has implementation caveats: a sigmastate-interpreter PR would need a TypeScript-to-Scala port; the prototype uses a static tree, has depth bounded by JIT cost, and does not yet support batch verification.
- PERMAFROST work produced an interface for ML-DSA threshold signing with a relayer, encrypted ceremony blobs, custom manifests, and minimal theming.
- Open [EIP-0045](https://github.com/ergoplatform/eips/pull/103) specifies a native four-argument `verifyStark` opcode for bounded STARK receipt verification on Ergo L1. The current profile candidate targets RISC Zero receipts and fixes verifier identity and statement binding through content-addressed profiles rather than script-selected cryptographic parameters.
- The [EIP-0045 Rust reproduction companion](https://github.com/a-shannon/eip0045) provides checkpoint workflows, retained-ancestry encoding checks, and scoped negative-case validation for candidate proofs. Its [current checkpoint](https://github.com/a-shannon/eip0045/commit/7317835a5e7bf0d3027d4775f0711c8c0acf6359) is research tooling: the complete corpus, authenticated proof replay, consensus-cost measurements, activation transition, independent reproduction, and node/admission integration remain open.
- The matching [sigmastate-interpreter implementation](https://github.com/ergoplatform/sigmastate-interpreter/pull/1116) is a draft, unavailable-by-default preactivation review surface. Cost calibration, the final proof corpus, independent review and reproduction, node admission controls, activation data, and testnet evidence remain gates. No profile is active on mainnet or testnet.
- [Miden VM](https://github.com/0xMiden/miden-vm) is relevant external STARK VM research for possible ErgoTree-to-VM experiments. There is no production Ergo integration today.

Curve Trees implementation notes:

- The prototype was deployed and verified on testnet before a Scala sigmastate-interpreter implementation existed.
- Mainnet-like testing depends on testnet cost/size parameters. Testnet can have a lower genesis `maxBlockCost` than mainnet and may need miner voting to align parameters.
- The relevant mainnet block-cost value was confirmed from node data, and block cost includes signature verification as well as script reduction budget.

STARK implementation notes:

- A STARK verifier is structurally hash functions plus finite-field arithmetic: Merkle paths, FRI folding consistency, and DEEP-ALI constraint composition.
- A verifier may be possible with existing hash functions plus `UnsignedBigInt` modular arithmetic, but native verification would likely be cheaper.
- There is no accepted or activated STARK verifier EIP or production implementation.

These composable proofs, when combined with a blockchain, enable powerful use cases. The logic for proofs can include conditions based on the blockchain state. For example, 'If the deadline block height has been reached, Alice can provide knowledge of a secret key for a refund. OR a ring signature from Alice and Bob is required to spend coins.' Or 'If this account holds a minimum of 100 ERG, Alice OR Bob can remove funds above that amount.'

Ergo not only allows for trustless coin or custom token swaps across any Bitcoin-like blockchain, but it also enables partial swaps. This feature facilitates the creation of a fully-fledged [decentralised exchange (DEX)](dex.md) that enables cross-chain trading: a trustless version of existing crypto exchanges. There's no need for gateways, token wrapping or other potential bottlenecks or points of failure.

## The Importance of 'Optional' Privacy

> Privacy must remain an option to protect the individual. It does not have to be forced; let people make their own choices. Privacy is the ability to create barriers and erect boundaries to create a space for the individual. It is up to each what borders and boundaries they choose to make. - [*The Ergo Manifesto*](https://old.ergoplatform.com/en/blog/2021-04-26-the-ergo-manifesto/)

Ergo prioritizes a rich [smart-contract](ergoscript.md) language, and with non-optional privacy, efficient and powerful contracts are not possible. Formalising leakage is challenging for simple payments, and arbitrary contracts are not feasible.

There are numerous reasons why someone might want optional privacy. Transparent ledgers are a feature for many use cases, such as charities that want everyone to have full access to the flow of funds.

Optional privacy also has strong arguments for adoption and regulation. [ErgoMixer](ergomixer.md) is non-interactive, so it works with the blockchain alone; no [off-chain](off-chain-overview.md) coordination with others (and a trusted coordinator) is needed.

In the future, the community could enable privacy by default for every [transaction](transactions.md) in Ergo. Or we'll see integration mix-nets and other novel ideas on the application layer.
