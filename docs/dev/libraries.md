---
tags:
  - Libraries
  - Development
  - SDKs
  - Bindings
owner: docs
last_reviewed: 2026-11-26
source_repos:
  - repo: ergoplatform/sigma-rust
    branch: develop
    paths:
      - bindings/ergo-lib-jni
      - bindings/ergo-lib-python
      - bindings/ergo-lib-wasm
      - ergo-lib
source_of_truth:
  - https://github.com/ergoplatform/sigma-rust/tree/develop/bindings/ergo-lib-jni
  - https://github.com/ergoplatform/sigma-rust/tree/develop/bindings/ergo-lib-python
  - https://github.com/ergoplatform/sigma-rust/tree/develop/bindings/ergo-lib-wasm
  - https://github.com/ergoplatform/sigma-rust/tree/develop/ergo-lib
---

# Libraries & SDKs

Ergo offers a rich ecosystem of Software Development Kits (SDKs), libraries, and language bindings to help developers build applications on the blockchain. These tools provide abstractions and utilities for interacting with nodes, creating and signing transactions, working with ErgoScript, and more.

## Primary SDKs

These are the main SDKs recommended for most dApp development use cases:

- **[AppKit](https://github.com/ergoplatform/ergo-appkit)**: Java/Scala SDK for building Ergo apps, suitable for JVM environments and Android development. [`Java`, `Scala`]
- **[Fleet SDK](https://fleet-sdk.github.io/docs/)**: A pure JS/TS library designed for effortless Ergo transaction creation in web-based dApps and Node.js environments. [GitHub Org](https://github.com/fleet-sdk) [`JS/TS`]
- **[Sigma-Rust](https://github.com/ergoplatform/sigma-rust/)**: Rust implementation of ErgoTree types, core primitives, and serialization, forming the basis for many other libraries and bindings. [`Rust`]

The sigma-rust `develop` branch also contains unreleased `0.29.0` parser/validation hardening: wire-declared collection and Merkle-proof sizes are bounded before allocation, malformed `Cthreshold` values are rejected at parse time, and `TransactionContext::new` rejects duplicate input box IDs before preservation checks. These are library behaviors for the pinned revision, not a newly activated Ergo protocol rule; the latest tagged `ergo-lib` release remains `0.28.0`. See the [upstream changelog](https://github.com/ergoplatform/sigma-rust/blob/develop/ergo-lib/CHANGELOG.md) and [duplicate-input fix](https://github.com/ergoplatform/sigma-rust/commit/e8689340518030c023ab8ba0bfd831ab6682512e).

## Recovery Phrase Compatibility

The sigma-rust development branch removes an invisible byte-order mark from its first French BIP39 word. This can affect interoperability for previously generated phrases containing that word. Preserve original recovery material and check the exact dependency revision; the latest tagged `ergo-lib` release remains `0.28.0`. See [sigma-rust compatibility notes](sigma-rust.md#recovery-phrase-compatibility).

## Core Libraries

These libraries form the foundation of Ergo's core logic and cryptography:

- **[Sigmastate Interpreter](https://github.com/ScorexFoundation/sigmastate-interpreter)**: The reference implementation of the ErgoTree interpreter and ErgoScript language. [`Scala`, `ErgoScript`]
- [Scrypto](scrypto.md): Cryptographic primitives and authenticated-data-structure library used by the Sigmastate Interpreter. [`Scala`]
- [Scorex Util](https://github.com/ScorexFoundation/scorex-util): Utility classes for Scorex projects. [`Scala`]
- [Debox](https://github.com/ScorexFoundation/debox): Efficient primitive type Boxes for Scala. [`Scala`]

## Language Bindings (via Sigma-Rust)

Sigma-Rust provides bindings for various languages, allowing developers to leverage its core functionality:

- **[ErgoLib](https://github.com/ergoplatform/sigma-rust/tree/develop/ergo-lib)**: High-level Rust abstractions built on top of `sigma-rust`. [Docs](https://docs.rs/ergo-lib/) [`Rust`]
- **[ergo-lib-wasm](https://github.com/ergoplatform/sigma-rust/tree/develop/bindings/ergo-lib-wasm)**: WASM bindings for JavaScript/TypeScript (Browser & Node.js). [NPM (Browser)](https://www.jsdelivr.com/package/npm/ergo-lib-wasm-browser) | [NPM (NodeJS)](https://www.jsdelivr.com/package/npm/ergo-lib-wasm-nodejs) [`JS/TS`, `Rust`]
- [ergo-lib-jni](https://github.com/ergoplatform/sigma-rust/tree/develop/bindings/ergo-lib-jni): JNI bindings for JVM languages (Java, Scala, Kotlin). [Docs](https://docs.rs/ergo-lib-jni/) [`Java`, `Rust`]
- **[ergo-lib-python](https://github.com/ergoplatform/sigma-rust/tree/develop/bindings/ergo-lib-python)**: Python bindings. [PyPI](https://pypi.org/project/ergo-lib/) [`Python`, `Rust`]
- [ergo-lib-c](https://github.com/ergoplatform/sigma-rust/tree/develop/bindings/ergo-lib-c): C bindings, also used for Swift/iOS integration work. Recent binding updates include `UnsignedBigInt` support. [`C`, `Swift`, `Rust`]
- *Note: Go bindings also exist.*

## TypeScript Verification Tooling

- [ergots](ergots.md): browser-compatible TypeScript tooling for Ergo verification, NiPoPoWs, AVL+ proofs, and ErgoScript research.

## Specific Library Documentation

The following pages provide more detailed documentation on specific libraries within the ecosystem:

::cards::

[{
    "title": "GetBlok Plasma",
    "url": "lib/plasma.md"
  },
  {
    "title": "Scrypto",
    "url": "lib/scrypto.md"
  },
  {
    "title": "EIP12-Types",
    "url": "lib/eip12-types.md"
  },
  {
    "title": "SigmaJS",
    "url": "lib/sigmajs.md"
  },
  {
    "title": "ergots",
    "url": "lib/ergots.md"
 }]

::/cards::
