---
tags:
  - Sigmastate Interpreter
  - ErgoTree
  - ErgoScript
  - Compiler
  - Interpreter
owner: docs
last_reviewed: 2026-12-28
source_repos:
  - repo: ergoplatform/sigmastate-interpreter
    branch: develop
    release_watch: true
    paths:
      - README.md
      - docs/sigma-dsl.md
      - interpreter/shared/src/main/scala/sigmastate/interpreter/Interpreter.scala
      - sc/shared/src/main/scala/sigma/compiler/SigmaCompiler.scala
      - sc/shared/src/test/scala/sigmastate/lang
  - repo: ergoplatform/ergo
    branch: master
    paths:
      - ergo-wallet
source_of_truth:
  - https://github.com/ergoplatform/sigmastate-interpreter/releases/tag/v6.0.10
  - https://github.com/ergoplatform/sigmastate-interpreter/releases/tag/v6.0.9
  - https://github.com/ergoplatform/sigmastate-interpreter/releases/tag/v6.0.8
  - https://github.com/ergoplatform/sigmastate-interpreter/releases/tag/v6.0.6
  - https://repo1.maven.org/maven2/org/scorexfoundation/sigma-state_2.12/6.0.6/sigma-state_2.12-6.0.6.pom
  - https://github.com/ergoplatform/sigmastate-interpreter/releases/tag/v6.0.2
  - https://github.com/ergoplatform/sigmastate-interpreter/pull/1076
  - https://github.com/ergoplatform/sigmastate-interpreter/tree/develop/README.md
  - https://github.com/ergoplatform/sigmastate-interpreter/tree/develop/docs/sigma-dsl.md
  - https://github.com/ergoplatform/sigmastate-interpreter/tree/develop/interpreter/shared/src/main/scala/sigmastate/interpreter/Interpreter.scala
  - https://github.com/ergoplatform/sigmastate-interpreter/tree/develop/sc/shared/src/main/scala/sigma/compiler/SigmaCompiler.scala
  - https://github.com/ergoplatform/sigmastate-interpreter/tree/develop/sc/shared/src/test/scala/sigmastate/lang
  - https://github.com/ergoplatform/ergo/tree/master/ergo-wallet
---

# Sigmastate Interpreter

## Overview

The [sigmastate-interpreter](https://github.com/ergoplatform/sigmastate-interpreter) repository contains the core implementations of the ErgoScript compiler and ErgoTree Interpreter. These tools are part of a broader framework that supports a family of Sigma-protocol based authentication languages, collectively known as the [*Sigma Language*](sigma-lang.md).

This library is integral to the operation of the [Ergo Node](https://github.com/ergoplatform/ergo) and the [ergo-wallet](https://github.com/ergoplatform/ergo/tree/master/ergo-wallet). It serves as the backbone for processing and validating ErgoScript contracts, ensuring that transactions comply with the defined cryptographic conditions.

[Sigma SDK v6.0.7](https://github.com/ergoplatform/sigmastate-interpreter/releases/tag/v6.0.7) drops Scala 2.11 cross-compilation and removes dead graph IR code and test-only DSL material from production sources. Check the Scala binary version of downstream dependencies when upgrading; these build changes do not add a new ErgoScript language feature.

## Recent updates

- [Sigma SDK v6.0.10](https://github.com/ergoplatform/sigmastate-interpreter/releases/tag/v6.0.10) fixes JavaScript conversion of `UnsignedBigInt` and `hashCode` for P2S addresses with fewer than four content bytes.
- [Sigma SDK v6.0.9](https://github.com/ergoplatform/sigmastate-interpreter/releases/tag/v6.0.9) restores numeric JSON encoding for `Long` values. Check the [compatibility notes](#json-compatibility-for-long-values) before exchanging data with 6.0.8.
- [Sigma SDK v6.0.8](https://github.com/ergoplatform/sigmastate-interpreter/releases/tag/v6.0.8) checks the types inside collections, options and tuples against explicit type annotations. For example, the [compiler rejects](https://github.com/ergoplatform/sigmastate-interpreter/blob/v6.0.8/sc/shared/src/test/scala/sigmastate/lang/SigmaTyperTest.scala) `val X: Coll[Int] = Coll(1L, 2L)` because the elements are `Long` values. The [`SecretString` documentation](https://github.com/ergoplatform/sigmastate-interpreter/blob/v6.0.8/sdk/shared/src/main/scala/org/ergoplatform/sdk/SecretString.scala#L29-L72) also clarifies that `erase()` can be called again, but `getData()` throws after erasure.
- `Aug 21`: [Sigma SDK v6.0.6](https://github.com/ergoplatform/sigmastate-interpreter/releases/tag/v6.0.6) was released and published to Maven Central.
- v6.0.6 adds drift-check golden tests for specification generators, Bitcoin transaction-parsing examples including amount-bound outputs, checked compiler handling for non-OOM `VirtualMachineError` failures during typechecking, and better selector errors and source positions.
- `Jun 24`: [Sigma SDK v6.0.5](https://github.com/ergoplatform/sigmastate-interpreter/releases/tag/v6.0.5) was released.
- v6.0.5 added regression coverage for `ByIndex` upcasts with non-`Int` indexes, serializer benchmarks, cross-platform `Exponentiate` equivalence checks, subproject module names, TaggedVariable wire-format pinning with Scala-type deprecation, and rejection of negative-id variables in the `ContextExtension` deserializer.
- `May 28`: [Sigma SDK v6.0.4](https://github.com/ergoplatform/sigmastate-interpreter/releases/tag/v6.0.4) was released.
- v6.0.4 added compiler support for `None` expressions, including cases such as `val x: Option[Int] = None`, and included dependency updates and additional tests.
- `Apr 14`: [SigmaState interpreter v6.0.3](https://github.com/ergoplatform/sigmastate-interpreter/releases/tag/v6.0.3) and [sigmastate-js 0.6.1](https://registry.npmjs.org/sigmastate-js/0.6.1) were released.
- v6.0.3 included compiler support for `Global.serialize`, contract-template deserialization fixes for v6 methods, and broader language-spec coverage.
- `Aug 7` 2025: [Sigma SDK v6.0.2](https://github.com/ergoplatform/sigmastate-interpreter/releases/tag/v6.0.2) was released for Ergo mainnets `v6.x` and `v5.x`. The same development stream moved release management toward candidate PRs, starting with the `v6.0.3` candidate in [PR #1076](https://github.com/ergoplatform/sigmastate-interpreter/pull/1076).

The [interpreter README](https://github.com/ergoplatform/sigmastate-interpreter#repository-organization) maps the compiler, interpreter and SDK modules to their source directories.

### Key Components

- **ErgoScript Compiler**:
  - The [ErgoScript Compiler](https://github.com/ergoplatform/sigmastate-interpreter/blob/develop/sc/shared/src/main/scala/sigma/compiler/SigmaCompiler.scala) translates high-level ErgoScript code into low-level ErgoTree bytecode. This bytecode can then be stored in UTXO coins to define spending conditions, akin to how scripts function in Bitcoin but with enhanced flexibility and capabilities.
- **ErgoTree Interpreter**:
  - The [ErgoTree Interpreter](https://github.com/ergoplatform/sigmastate-interpreter/blob/develop/interpreter/shared/src/main/scala/sigmastate/interpreter/Interpreter.scala) executes the ErgoTree bytecode within a specific blockchain context. It evaluates the scripts against the current state of the blockchain and the spending transaction, ultimately producing a boolean outcome that determines the validity of the transaction.

### Sigma Language Background

In Bitcoin, each coin is secured by a script written in a stack-based language, which is evaluated by the Bitcoin Script interpreter. ErgoScript and the ErgoTree interpreter generalize this concept into an "authentication language" that can express complex spending conditions using Sigma protocols. These protocols allow for sophisticated cryptographic proofs, enabling the creation of contracts that can require multiple signatures, threshold signatures, or even conditions based on external data.

### Prover and Verifier Workflow

The Sigmastate Interpreter involves two primary components in transaction processing:

1. **Prover**:
    - The Prover uses the ErgoTree interpreter to reduce a high-level spending condition (ErgoTree) into a Sigma protocol proposition (SigmaBoolean). This proposition is then converted into a cryptographic proof using the [Fiat-Shamir transformation](https://github.com/ScorexFoundation/sigmastate-interpreter/blob/develop/docs/sigma-dsl.md), ensuring that the transaction can only be signed by parties possessing the necessary secrets.
2. **Verifier**:
    - The Verifier also uses the ErgoTree interpreter to independently reduce the ErgoTree into a SigmaBoolean. It then checks the provided proof against this proposition. This process ensures that the transaction is valid and the necessary conditions for spending are met.

### Integration and Usage

While the sigmastate-interpreter library provides the low-level primitives necessary for processing ErgoScript contracts, developers typically interact with these components through higher-level tools.

- **AppKit**:
  - A more accessible alternative for JVM-based development (Java/Scala/Kotlin) is [AppKit](appkit.md), a thin wrapper around the core components provided by the ErgoScript interpreter and Ergo protocol implementations.
- **SigmaJS**:
  - The library is cross-compiled to JavaScript using Scala.js, allowing developers to use these components directly in web applications via the [SigmaJS NPM package](https://www.jsdelivr.com/package/npm/sigmastate-js).

### Getting Started

To start using the sigmastate-interpreter in your Scala project, add the following dependency to your SBT configuration:

```scala
libraryDependencies += "org.scorexfoundation" %% "sigma-state" % "6.0.10"
```

For more advanced usage and direct interaction with the ErgoTree and Sigma protocols, refer to the detailed [Sigma Language documentation](sigma-lang.md).

<a id="candidate-json-compatibility"></a>

## JSON compatibility for Long values

The same `SLong` value has different JSON representations across Sigma SDK releases. For example, `DataJsonEncoder.encodeData` produces the following output.

| Sigma SDK | Encoded JSON | Accepted by `decodeData` for `SLong` |
| --- | --- | --- |
| [6.0.7](https://github.com/ergoplatform/sigmastate-interpreter/blob/v6.0.7/sdk/shared/src/main/scala/org/ergoplatform/sdk/DataJsonEncoder.scala#L174) | `9007199254740993` | Number |
| [6.0.8](https://github.com/ergoplatform/sigmastate-interpreter/blob/v6.0.8/sdk/shared/src/main/scala/org/ergoplatform/sdk/DataJsonEncoder.scala#L174-L181) | `"9007199254740993"` | Number or decimal string |
| [6.0.9](https://github.com/ergoplatform/sigmastate-interpreter/blob/v6.0.9/sdk/shared/src/main/scala/org/ergoplatform/sdk/DataJsonEncoder.scala#L174) | `9007199254740993` | Number |

The SDK's [6.0.8 JSON codecs](https://github.com/ergoplatform/sigmastate-interpreter/blob/v6.0.8/sdk/shared/src/main/scala/org/ergoplatform/sdk/JsonCodecs.scala#L71-L86) also changed the representation of box values, token amounts and timestamps. Version 6.0.9 uses the standard Circe numeric encoding again. Check the node API schema separately for REST responses.

When reading 6.0.8 data with `DataJsonEncoder` in 6.0.9, convert quoted `SLong` values to exact JSON integers before decoding. In JavaScript, use a lossless parser for numeric values outside the safe integer range. Converting an already rounded `Number` to `BigInt` cannot recover the original digits.
