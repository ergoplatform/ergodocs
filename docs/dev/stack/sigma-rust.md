---
tags:
  - Rust
  - SigmaRust
  - Bindings
  - Wasm
  - JavaScript
  - TypeScript
  - Swift
  - iOS
  - Java
  - JVM
  - C
  - Go
  - Ruby
  - Python
owner: docs
last_reviewed: 2026-12-28
source_repos:
  - repo: ergoplatform/bounded-vec
    branch: develop
    paths:
      - README.md
  - repo: ergonames/sdk
    branch: master
    paths:
      - rust
  - repo: ergoplatform/sigma-rust
    branch: develop
    paths:
      - bindings/ergo-lib-c
      - bindings/ergo-lib-ios
      - bindings/ergo-lib-jni
      - bindings/ergo-lib-python
      - bindings/ergo-lib-wasm
      - bindings/ergo-lib-wasm/examples/address-generation-demo
      - bindings/ergo-lib-wasm/examples/create-transaction-demo
      - ergo-lib
      - ergoscript-compiler
      - ergotree-interpreter
      - ergotree-ir
      - sigma-ser
  - repo: Luivatra/ergoscript-compiler-lsp
    branch: main
    paths:
      - README.md
  - repo: Luivatra/ergoscript-zed-extension
    branch: main
    paths:
      - README.md
  - repo: mwaddip/santa
    branch: main
    paths:
      - README.md
source_of_truth:
  - https://github.com/ergoplatform/sigma-rust/commit/ff1b7fb5c0b33d00e2807d4723b44edb07108b89
  - https://github.com/ergoplatform/sigma-rust/commit/1e9b80b976aa063f94bc8aed1d989567b4299998
  - https://github.com/ergoplatform/sigma-rust/releases/tag/ergo-lib-v0.28.0
  - https://github.com/ergoplatform/bounded-vec
  - https://github.com/ergonames/sdk/tree/master/rust
  - https://github.com/ergoplatform/sigma-rust/tree/develop/bindings/ergo-lib-c
  - https://github.com/ergoplatform/sigma-rust/tree/develop/bindings/ergo-lib-ios
  - https://github.com/ergoplatform/sigma-rust/tree/develop/bindings/ergo-lib-jni
  - https://github.com/ergoplatform/sigma-rust/tree/develop/bindings/ergo-lib-python
  - https://github.com/ergoplatform/sigma-rust/tree/develop/bindings/ergo-lib-wasm
  - https://github.com/ergoplatform/sigma-rust/tree/develop/bindings/ergo-lib-wasm/examples/address-generation-demo
  - https://github.com/ergoplatform/sigma-rust/tree/develop/bindings/ergo-lib-wasm/examples/create-transaction-demo
  - https://github.com/ergoplatform/sigma-rust/tree/develop/ergo-lib
  - https://github.com/ergoplatform/sigma-rust/tree/develop/ergoscript-compiler
  - https://github.com/ergoplatform/sigma-rust/tree/develop/ergotree-interpreter
  - https://github.com/ergoplatform/sigma-rust/tree/develop/ergotree-ir
  - https://github.com/ergoplatform/sigma-rust/tree/develop/sigma-ser
  - https://github.com/Luivatra/ergoscript-compiler-lsp
  - https://github.com/Luivatra/ergoscript-zed-extension
  - https://github.com/mwaddip/santa
  - https://github.com/ergoplatform/sigma-rust/pull/876
  - https://github.com/ergoplatform/sigma-rust/pull/836
  - https://github.com/ergoplatform/sigma-rust/pull/895
  - https://github.com/ergoplatform/sigma-rust/pull/891
  - https://github.com/ergoplatform/sigma-rust/pull/897
  - https://github.com/ergoplatform/sigma-rust/pull/906
  - https://github.com/ergoplatform/sigma-rust/pull/909
---

# Sigma Rust

## Overview

Rust implementation of [ErgoScript (sigmastate-interpreter)](sigmastate-interpreter.md) cryptocurrency scripting language.

## Recent updates

- `Sep`: the development branch prepared `0.29.0` package versions and changelog entries, but the latest tagged GitHub release remains [`ergo-lib-v0.28.0`](https://github.com/ergoplatform/sigma-rust/releases/tag/ergo-lib-v0.28.0). Do not treat the version-preparation commit as a published release.
- Current `develop`/unreleased `0.29.0` work hardens wire parsing: declared collection and Merkle-proof counts are checked against the remaining input before allocation, malformed `Cthreshold` propositions (`k > n` or `k > 255`) are rejected during parsing, and an unsized ErgoTree that cannot be parsed is retained as `Unparsed`. These are parser/library behaviors; they do not activate new Ergo protocol rules. Pin and verify the exact revision before relying on them. See [`ergo-lib` changelog](https://github.com/ergoplatform/sigma-rust/blob/develop/ergo-lib/CHANGELOG.md), [`sigma-ser`](https://github.com/ergoplatform/sigma-rust/blob/develop/sigma-ser/src/scorex_serialize.rs), and [`batchmerkleproof.rs`](https://github.com/ergoplatform/sigma-rust/blob/develop/ergo-merkle-tree/src/batchmerkleproof.rs).
- `Aug`: SANTA's AuthDS review removed fixtures for three AVL operations that are unreachable from current ErgoScript and node paths. Its reachable verifier corpus then showed JVM and `ergots` agreement on 37 of 37 fixtures. This narrows one reported divergence; it does not establish full sigma-rust or node parity.
- `Jul`: merged development-branch conformance fixes added checked ERG summation during stateful transaction validation ([#891](https://github.com/ergoplatform/sigma-rust/pull/891)), rejected unsupported tuple arities during evaluation ([#897](https://github.com/ergoplatform/sigma-rust/pull/897)), and rejected self context-extension keys that the JVM cannot construct ([#906](https://github.com/ergoplatform/sigma-rust/pull/906)). These fixes are not a new tagged `ergo-lib` release; downstream users should verify their pinned revision.
- `Jun`: SANTA-backed conformance work exposed a broad sigma-rust/JVM alignment stream. Review and PR work covered JIT costing, v5/v6 evaluation behavior, AVL method semantics, context-extension handling, header-version signedness, serializer details, and other consensus-sensitive edge cases. Treat this as an active review stream unless a downstream release explicitly marks the relevant path stable.
- `May`: early SANTA runs found synthetic sigma-rust cases accepted by sigma-rust but rejected by Scala. An independent `ergots` harness hit the same under-charging class around mainnet block `1,520,813`, reinforcing that cross-implementation test failures must be treated as consensus-sensitive until fixed upstream.
- `Apr 20`: the ErgoScript Rust compiler in [sigma-rust PR #862](https://github.com/ergoplatform/sigma-rust/pull/862) reached byte-identical output for 12 of 15 production contracts, with `compile_canonical()` added as a safety fallback that verifies against a Scala node and uses node bytes if local output differs.
- `Apr 22`: 15 of 15 production contracts and 20+ contracts tested byte-identical, with 185 tests green.
- `Apr 23`: 31 test contracts matched the Scala node with 196 tests and no canonical fallbacks. Contracts tested included SigmaUSD, Rosen GuardSign, Spectrum DEX, DuckPools, Dexy, Oracle Pool v2, Off-the-grid, Crystal Pool, Phoenix HodlERG, governance, lending, AMM swaps, multisig, vesting, and BigInt arithmetic patterns.
- `Apr 26`: coverage reached 45 of 46 tested contracts, with 203 tests and only DuckPools `InterestRate` skipped because its deeply nested BigInt polynomial overflowed recursive CSE.
- Several consensus and compatibility PRs were opened while the Rust node was syncing mainnet, including fixes for context extension ordering, NiPoPoW proof serving, JIT costing parity, lazy constant resolution, and pre-JIT compatibility paths.

The compiler work keeps two modes: `compile()` is pure Rust and dependency-free, while `compile_canonical()` keeps the Scala-node fallback for untested contract patterns where byte mismatch would create a different P2S address.

Additional compiler details:

- The work moved the `ergoscript-compiler` crate beyond arithmetic-only examples toward broader ErgoScript language coverage.
- A later pass started adding remaining `SigmaPredef.scala` functions and `methods.scala` methods after testing key ecosystem dApp contracts exposed missing coverage.
- Byte-identical output matters because a byte mismatch produces a different P2S address, which can make funds unreachable if a contract was compiled by the wrong implementation.
- WASM/browser targets were mentioned as a roadmap item, not a completed feature.
- Community editor tooling includes [ergoscript-compiler-lsp](https://github.com/Luivatra/ergoscript-compiler-lsp) and a matching [Zed extension](https://github.com/Luivatra/ergoscript-zed-extension). Treat these as experimental until their repositories document stable releases.

For cross-implementation tests, [SANTA](https://github.com/mwaddip/santa) uses `ergo-core` 6.0.8 as its JVM reference. Record that dependency separately from the version of `ergo-lib` being tested.

Compatibility notes:

- The same development parser work bounds wire-declared lengths/counts before allocating and distinguishes hard wire errors from the size-flagged ErgoTree position-limit degradation path. Do not describe this as a consensus change or assume it is present in tagged `ergo-lib-v0.28.0`.
- Development-branch reduced transactions require matching unsigned/reduced input counts and byte-identical context extensions. Signing and serialization reject inconsistent pairs. For each input, deterministic signing accepts a single `ProveDlog` with its matching secret or a trivial-true reduction; compound propositions and DH tuples return errors ([implementation](https://github.com/ergoplatform/sigma-rust/commit/85e8fd797a51b543d1c94789b745445ce9bdb166)). These changes are not included in the latest tagged `ergo-lib-v0.28.0` release.
- Context extensions with five or more entries now serialize in Scala 2.12 hash-map iteration order on the development branch; smaller extensions retain insertion order. This aligns signing bytes and transaction IDs with the reference node ([#843](https://github.com/ergoplatform/sigma-rust/pull/843)). Tree reduction also takes the evaluated ErgoTree's version into account, so version-gated operations such as V3 `BigInt` downcasts do not inherit a default V0 context ([#875](https://github.com/ergoplatform/sigma-rust/pull/875)).
- Some historical mainnet trees use pre-v3 or pre-JIT behavior. Compatibility work covers cases where the JVM interpreter is more permissive than sigma-rust.
- The Rust node sync process was used as a differential test source for sigma-rust by comparing behavior against the Scala reference implementation.
- Tooling using sigma-rust should still treat the Scala node as consensus authority unless a release explicitly states parity for the relevant path.

Library and binding notes:

- [`bounded-vec`](https://github.com/ergoplatform/bounded-vec) is an Ergo Platform Rust utility crate for vectors with type-level lower and upper bound guarantees. It is low-level infrastructure rather than an application SDK, but useful context when following Rust dependency work around Sigma libraries.
- August 2025 WASM binding work changed reduced-transaction `SigmaBoolean` JSON serialization to base-16 strings, matching ErgoTree-style encoding.
- `UnsignedBigInt` support has been added to C/Swift bindings.
- On the development branch, the WASM `UnsignedBigInt` constructor accepts only nonnegative safe-integer JavaScript `Number` values. Use JavaScript `BigInt` for larger values within the unsigned 256-bit range. Invalid numbers and out-of-range integers return errors; checked division and modular arithmetic also reject zero divisors or moduli ([implementation and binding tests](https://github.com/ergoplatform/sigma-rust/commit/9fa82c07d8cfc6c9fe158d04f6541ccd8d659ed6)). Verify your pinned binding revision before relying on these checks.
- Python bindings track newer `pyo3` for Python 3.14 support.
- Python type stubs preserve the named `ErgoBoxCandidate(value=..., script=..., creation_height=...)` constructor signature for static type checkers.
- WASM serializes `SigmaBoolean` values as base-16 strings.
- `ergo-lib` and WASM bindings have moved through newer Rust toolchains and dependency updates; downstream projects should pin compatible package versions rather than assuming every binding release supports the same host toolchain.

## Crates

[ergo-lib](https://github.com/ergoplatform/sigma-rust/tree/develop/ergo-lib) [![Latest Version](https://img.shields.io/crates/v/ergo-lib.svg)](https://crates.io/crates/ergo-lib) [![Documentation](https://docs.rs/ergo-lib/badge.svg)](https://docs.rs/crate/ergo-lib)

Overarching crate exposing wallet-related features: chain types (transactions, boxes, etc.), JSON serialization, box selection for tx inputs, tx builder and signing. Exports other crates API, probably the only crate you'd need to import.

[ergotree-interpreter](https://github.com/ergoplatform/sigma-rust/tree/develop/ergotree-interpreter) [![Latest Version](https://img.shields.io/crates/v/ergotree-interpreter.svg)](https://crates.io/crates/ergotree-interpreter) [![Documentation](https://docs.rs/ergotree-interpreter/badge.svg)](https://docs.rs/crate/ergotree-interpreter)

ErgoTree interpreter

[ergotree-ir](https://github.com/ergoplatform/sigma-rust/tree/develop/ergotree-ir) [![Latest Version](https://img.shields.io/crates/v/ergotree-ir.svg)](https://crates.io/crates/ergotree-ir) [![Documentation](https://docs.rs/ergotree-ir/badge.svg)](https://docs.rs/crate/ergotree-ir)

ErgoTree IR and serialization.

[ergoscript-compiler](https://github.com/ergoplatform/sigma-rust/tree/develop/ergoscript-compiler) [![Latest Version](https://img.shields.io/crates/v/ergoscript-compiler.svg)](https://crates.io/crates/ergoscript-compiler) [![Documentation](https://docs.rs/ergoscript-compiler/badge.svg)](https://docs.rs/crate/ergoscript-compiler)

ErgoScript compiler.

[sigma-ser](https://github.com/ergoplatform/sigma-rust/tree/develop/sigma-ser) [![Latest Version](https://img.shields.io/crates/v/sigma-ser.svg)](https://crates.io/crates/sigma-ser) [![Documentation](https://docs.rs/sigma-ser/badge.svg)](https://docs.rs/crate/sigma-ser)

Ergo binary serialization primitives.

### Bindings

This section lists available language bindings for `sigma-rust`, allowing developers to interact with the Ergo blockchain using various programming languages.

* **Wasm:**
  * Crate: [`ergo-lib-wasm`](https://github.com/ergoplatform/sigma-rust/tree/develop/bindings/ergo-lib-wasm) [![Latest Version](https://img.shields.io/crates/v/ergo-lib-wasm.svg)](https://crates.io/crates/ergo-lib-wasm) [![Documentation](https://docs.rs/ergo-lib-wasm/badge.svg)](https://docs.rs/crate/ergo-lib-wasm)
* **JavaScript / TypeScript:**
  * Browser: [`ergo-lib-wasm-browser`](https://github.com/ergoplatform/sigma-rust/tree/develop/bindings/ergo-lib-wasm) [![Latest version](https://img.shields.io/npm/v/ergo-lib-wasm-browser)](https://www.jsdelivr.com/package/npm/ergo-lib-wasm-browser)
  * Node.js: [`ergo-lib-wasm-nodejs`](https://github.com/ergoplatform/sigma-rust/tree/develop/bindings/ergo-lib-wasm) [![Latest version](https://img.shields.io/npm/v/ergo-lib-wasm-nodejs)](https://www.jsdelivr.com/package/npm/ergo-lib-wasm-nodejs)
* **Swift (iOS):**
  * Repo: [`ergo-lib-ios`](https://github.com/ergoplatform/sigma-rust/tree/develop/bindings/ergo-lib-ios)
* **Java / JVM:**
  * Repo: [`ergo-lib-jni`](https://github.com/ergoplatform/sigma-rust/tree/develop/bindings/ergo-lib-jni) [![Latest Version](https://img.shields.io/crates/v/ergo-lib-jni.svg)](https://crates.io/crates/ergo-lib-jni) [![Documentation](https://docs.rs/ergo-lib-jni/badge.svg)](https://docs.rs/crate/ergo-lib-jni)
* **C:**
  * Repo: [`ergo-lib-c`](https://github.com/ergoplatform/sigma-rust/tree/develop/bindings/ergo-lib-c) [![Latest Version](https://img.shields.io/crates/v/ergo-lib-c.svg)](https://crates.io/crates/ergo-lib-c) [![Documentation](https://docs.rs/ergo-lib-c/badge.svg)](https://docs.rs/crate/ergo-lib-c)
* **Go:**
  * Repo: [`ergo-lib-go`](https://github.com/sigmaspace-io/ergo-lib-go) [![Go Reference](https://pkg.go.dev/badge/github.com/sigmaspace-io/ergo-lib-go.svg)](https://pkg.go.dev/github.com/sigmaspace-io/ergo-lib-go) *(Note: Community maintained)*
* **Ruby:**
  * Repo: [`sigma_rb`](https://github.com/thedlop/sigma_rb) [![Gem Version](https://badge.fury.io/rb/sigma_rb.svg)](https://badge.fury.io/rb/sigma_rb) *(Note: Community maintained)*
* **Python:**
  * Package: [`ergo-lib-python`](https://github.com/ergoplatform/sigma-rust/tree/develop/bindings/ergo-lib-python) [![PyPI version](https://badge.fury.io/py/ergo-lib.svg)](https://badge.fury.io/py/ergo-lib) [![Documentation](https://docs.rs/ergo-lib/badge.svg)](https://docs.rs/crate/ergo-lib) *(Note: Uses ergo-lib crate docs)*
  * See also: [ergo-lib-python docs](ergo-lib-python.md)

## Usage Examples

To get better understanding on how to use it in your project check out how its being used in the following projects:

Rust:

* [Oracle Core](https://github.com/ergoplatform/oracle-core);
* [Ergo Headless dApp Framework](https://github.com/Emurgo/ergo-headless-dapp-framework);
* [Ergo Node Interface Library](https://github.com/Emurgo/ergo-node-interface);
* [Spectrum Off-Chain Services for Ergo](https://github.com/spectrum-finance/spectrum-offchain-ergo);
* [AgeUSD Stablecoin Protocol](https://github.com/Emurgo/age-usd);
* [ErgoNames SDKs](https://github.com/ergonames/sdk/tree/master/rust)

TS/JS:

* [Ergo SDK](https://github.com/ergolabs/ergo-sdk-js) (Wasm bindings);
* [Yoroi wallet](https://github.com/Emurgo/yoroi-frontend) (Wasm bindings);
* [Ergo Desktop Wallet](https://github.com/ErgoWallet/ergowallet-desktop) (Wasm bindings);

Examples:

* [Create transaction demo](https://github.com/ergoplatform/sigma-rust/tree/develop/bindings/ergo-lib-wasm/examples/create-transaction-demo) (TS)
* [Address generation demo](https://github.com/ergoplatform/sigma-rust/tree/develop/bindings/ergo-lib-wasm/examples/address-generation-demo) (TS)

Also take a look at tests where various usage scenarios were implemented.

## Recovery Phrase Compatibility

The development branch [removes an invisible byte-order mark from the first French BIP39 word](https://github.com/ergoplatform/sigma-rust/commit/e48177bba4a2701216133a20e443ee4752b1991a). Previously generated French phrases containing that word could derive a different seed from the canonical phrase in other wallets. This is a development-branch fix, not a new `ergo-lib` release. Preserve the original recovery material for an existing wallet; changing its text can change the derived wallet.

## NiPoPoW Comparison Inputs

A merged development-branch [NiPoPoW fix](https://github.com/ergoplatform/sigma-rust/pull/951) rejects `m = 0`, which could previously make proof comparison loop indefinitely. Validate untrusted proof parameters and check the resolved library revision. The fix is not evidence that an older tagged dependency contains it, and successful proof comparison remains limited by the verifier's declared consensus scope.

## Cross-Implementation Conformance

SANTA compares raw wire bytes, evaluation values and costs, transaction validity, and block/chain behavior against scoped canonical oracles. Recent authored cases cover sized-tree parsing and reader-level leakage, context-extension values, node-construction failures, Deserialize substitution, storage-rent recreation, and accumulated validation cost. A passing runner corpus covers its declared slices and pinned implementation revision; it does not establish production readiness or full consensus completeness.

The suite distinguishes upstream `sigma-rust` development from the cost-enabled `mwaddip` fork. Its maintained fork runner is `blitzen-mwaddip`; older `blitzen-eni` results are historical. Keep the resolved implementation SHA with any reported conformance result.

Before running vectors, [SANTA checks](https://github.com/mwaddip/santa/blob/6ee9d4ea5fb4bf16d7b3fe35ff0dc4a5a1031f36/README.md#L156-L164) that a runner grades results and selects files correctly. The [selection tests](https://github.com/mwaddip/santa/blob/6ee9d4ea5fb4bf16d7b3fe35ff0dc4a5a1031f36/oracle/selection.json) include the `scripts` scope key. Compare two runners’ declared scopes before comparing pass counts.
